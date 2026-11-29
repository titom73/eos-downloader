"""Prepare and validate a stable release from protected main history."""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from commitizen import config, factory
from commitizen.providers import get_provider
from commitizen.version_increment import VersionIncrement
from commitizen.version_schemes import get_version_scheme

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

BRANCH = "release/next"
FILES = {"pyproject.toml", "uv.lock", "CHANGELOG.md"}
KINDS = set(
    "feat fix perf refactor cut doc docs ci bump test revert make chore build".split()
)
TITLE = re.compile(r"(?P<kind>[a-z]+)(?:\([^)]+\))?(?P<breaking>!)?: \S")
FOOTER = re.compile(r"^BREAKING[ -]CHANGE:[ \t]*(?P<message>\S[^\r\n]*)", re.MULTILINE)
TAG = re.compile(r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")
RECORD = re.compile(
    r"^<!-- release: (\{[^\n]+\}) -->\n(## v[0-9.]+)\n\n(.*?)\n<!-- end-release -->$",
    re.M | re.S,
)
CHECKS = {"Project CI", "Release metadata"}


def cmd(*args):
    result = subprocess.run(args, capture_output=True, text=True, check=False)
    if result.returncode:
        raise ValueError(f"{args[0]} {args[1]} failed: {result.stderr.strip()}")
    return result.stdout.rstrip("\n")


def git(*args):
    return cmd("git", *args)


def api(path):
    return json.loads(cmd("gh", "api", path))


def pages(path):
    return [
        item
        for page in json.loads(cmd("gh", "api", "--paginate", "--slurp", path))
        for item in page
    ]


def version_key(tag):
    if not TAG.fullmatch(tag):
        raise ValueError(f"Invalid stable tag: {tag!r}")
    return tuple(int(part) for part in tag[1:].split("."))


def show(ref, file):
    return git("show", f"{ref}:{file}")


def ancestor(older, newer):
    result = subprocess.run(
        ["git", "merge-base", "--is-ancestor", older, newer], check=False
    )
    if result.returncode > 1:
        raise ValueError(f"Cannot compare {older} with {newer}")
    return result.returncode == 0


def published_tag():
    releases = pages("repos/{owner}/{repo}/releases?per_page=100")
    tags = [
        r["tag_name"]
        for r in releases
        if not r["draft"] and not r["prerelease"] and TAG.fullmatch(r["tag_name"])
    ]
    if not tags:
        raise ValueError(
            "No published stable baseline. Seed the staging repository with its baseline release."
        )
    return max(tags, key=version_key)


def sections(changelog):
    return [(json.loads(m[1]), m[2], m[3]) for m in RECORD.finditer(changelog)]


def entry(ref, tag):
    matches = [
        (m, body)
        for m, title, body in sections(show(ref, "CHANGELOG.md"))
        if title == f"## {tag}"
    ]
    if len(matches) != 1 or matches[0][0]["tag"] != tag:
        raise ValueError(f"Expected one changelog record for {tag} at {ref}")
    return matches[0]


def version_metadata(ref):
    project = tomllib.loads(show(ref, "pyproject.toml"))
    lock = tomllib.loads(show(ref, "uv.lock"))
    name = re.sub(r"[-_.]+", "-", project["project"]["name"]).lower()
    editable = [
        package
        for package in lock["package"]
        if package["name"] == name and package["source"].get("editable") == "."
    ]
    version = project["project"].pop("version").removeprefix("v")
    if len(editable) != 1 or editable[0].pop("version") != version:
        raise ValueError(f"Version metadata and lockfile disagree at {ref}")
    tag = "v" + version
    version_key(tag)
    return tag, project, lock


def package_tag(ref):
    return version_metadata(ref)[0]


def commit_pr(sha):
    prs = pages(f"repos/{{owner}}/{{repo}}/commits/{sha}/pulls?per_page=100")
    matches = [
        p
        for p in prs
        if p["merged_at"]
        and p["merge_commit_sha"] == sha
        and p["base"]["ref"] == "main"
        and p["base"]["repo"]["full_name"] == os.environ["GH_REPO"]
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected one merged main PR for {sha}")
    return matches[0]


def semantics(subject, body):
    match = TITLE.match(subject)
    return (
        match["kind"] if match else "",
        bool((match and match["breaking"]) or FOOTER.search(body)),
    )


def is_release_pr(pr):
    return (
        pr["head"]["ref"] == BRANCH
        and (pr["head"]["repo"] or {}).get("full_name") == os.environ["GH_REPO"]
        and pr["user"]["login"] == "github-actions[bot]"
    )


def range_changes(baseline, head):
    if not ancestor(baseline, head):
        raise ValueError(f"Published baseline {baseline} is not in main history")
    policy = ".github/release-corrections.json"
    corrections = (
        json.loads(show(head, policy)) if git("ls-tree", head, "--", policy) else {}
    )
    changes = []
    for sha in git(
        "rev-list", "--first-parent", "--reverse", f"{baseline}..{head}"
    ).splitlines():
        pr = commit_pr(sha)
        subject, _, body = git("show", "-s", "--format=%s%n%b", sha).partition("\n")
        if is_release_pr(pr):
            if semantics(subject, body) != ("chore", False):
                raise ValueError(
                    f"Release bookkeeping PR #{pr['number']} has an unexpected squash message"
                )
            continue
        pr_body = pr["body"] or ""
        expected = semantics(pr["title"], pr_body)
        if sha in corrections:
            fix = corrections[sha]
            if fix["pr"] != pr["number"]:
                raise ValueError(f"Correction for {sha} refers to a different PR")
            subject, _, body = fix["message"].partition("\n")
        actual = semantics(subject, body)
        if actual[0] not in KINDS or (sha not in corrections and actual != expected):
            raise ValueError(
                f"Squash message for #{pr['number']} ({sha}) changed its type or breaking marker. See the release runbook."
            )
        changes.append((subject + "\n\n" + body, pr, actual))
    return changes


def next_tag(baseline, head, changes, supersedes=None):
    # Recovery must reproduce the policy reviewed with the release.
    if git("ls-tree", head, "--", ".cz.toml"):
        with TemporaryDirectory() as directory:
            policy = Path(directory) / ".cz.toml"
            policy.write_text(show(head, ".cz.toml"))
            release_config = config.read_cfg(str(policy))
    else:
        release_config = config.read_cfg()
    settings = release_config.settings
    cz = factory.committer_factory(release_config)
    version = get_version_scheme(settings)(baseline[1:])
    zero_mode = bool(settings["major_version_zero"]) and version_key(baseline)[0] == 0
    bump_map = cz.bump_map_major_version_zero if zero_mode else cz.bump_map
    if not bump_map or not cz.bump_pattern:
        raise ValueError("The configured Commitizen rules cannot select a version")
    increment = VersionIncrement.get_highest_by_messages(
        (message for message, _, _ in changes), cz.bump_pattern, bump_map
    )
    automatic = (
        None
        if increment == VersionIncrement.NONE
        else "v" + str(version.bump(str(increment)))
    )
    if not supersedes:
        if package_tag(head) != baseline:
            raise ValueError(
                "An earlier release is incomplete. Resume it or explicitly supersede its version."
            )
        return automatic
    if package_tag(head) != supersedes or version_key(supersedes) <= version_key(
        baseline
    ):
        raise ValueError(
            "The superseded version must be the unpublished version on main"
        )
    major, minor, patch = version_key(supersedes)
    replacement = max(
        (f"v{major}.{minor}.{patch + 1}", automatic or baseline), key=version_key
    )
    if zero_mode and version_key(replacement)[0]:
        raise ValueError("An explicit 1.0 decision is required")
    return replacement


def section(body, heading):
    pattern = re.compile(
        rf"^## {re.escape(heading)}[ \t]*\n(.*?)(?=^## |\Z)", re.M | re.S
    )
    match = pattern.search(body)
    return re.sub(r"<!--.*?-->", "", match[1], flags=re.S).strip() if match else ""


def migration_notes(pr):
    body = pr["body"] or ""
    footer = FOOTER.search(body)
    return section(body, "Migration guidance") or (
        footer["message"].strip() if footer else ""
    )


def classification(pr):
    kind, breaking = semantics(pr["title"], pr["body"] or "")
    return kind, breaking or any(
        label["name"] == "compat:breaking" for label in pr["labels"]
    )


def validate_pr():
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    pr = event["pull_request"]
    kind, breaking = classification(pr)
    body = pr["body"] or ""
    if kind not in KINDS:
        raise ValueError(
            "Use a Conventional Commit title such as fix: describe the change"
        )
    if breaking and (not semantics(pr["title"], body)[1] or not migration_notes(pr)):
        raise ValueError(
            "Breaking PRs require a Conventional Commit breaking marker and migration guidance"
        )
    no_note = bool(section(body, "No release note")) and not breaking
    if (
        not no_note
        and not section(body, "Release note")
        and pr["user"]["login"] != "dependabot[bot]"
    ):
        raise ValueError(
            "Provide an English release note or a reason in No release note"
        )
    if is_release_pr(pr):
        title = re.fullmatch(r"chore\(release\): prepare (v[0-9.]+)", pr["title"])
        if not title:
            raise ValueError("Unexpected release proposal title")
        metadata, _ = entry("HEAD", title[1])
        if metadata["through"] != pr["base"]["sha"]:
            raise ValueError("Release proposal is stale. Run Prepare release again.")
        validate_diff(pr["base"]["sha"], "HEAD", title[1])


def render_notes(changes):
    rules = yaml.safe_load(Path(".github/release.yml").read_text())["changelog"]
    groups = {}
    for _, pr, (kind, breaking) in changes:
        body = pr["body"] or ""
        labels = {label["name"] for label in pr["labels"]}
        labels = {label for label in labels if not label.startswith("kind:")}
        labels.add("kind:" + ("doc" if kind == "docs" else kind))
        if breaking:
            labels.add("compat:breaking")
        if not breaking and (
            section(body, "No release note") or labels & set(rules["exclude"]["labels"])
        ):
            continue
        summary = section(body, "Release note")
        if not summary:
            if not breaking and (
                pr["user"]["login"] == "dependabot[bot]"
                or kind in {"chore", "build", "bump", "make"}
            ):
                continue
            legacy = section(body, "Summary")
            summary = re.split(r"\n[ \t]*\n", legacy, maxsplit=1)[0] or pr["title"]
        migration = migration_notes(pr)
        if breaking and not migration:
            raise ValueError(f"Breaking PR #{pr['number']} needs migration guidance")
        for category in rules["categories"]:
            match = category["labels"]
            excluded = set(category.get("exclude", {}).get("labels", []))
            if ("*" in match or labels.intersection(match)) and not labels.intersection(
                excluded
            ):
                text = " ".join(summary.split())
                if breaking:
                    text += " **Migration:** " + " ".join(migration.split())
                groups.setdefault(category["title"], []).append(
                    f"- {text} ([#{pr['number']}]({pr['html_url']}))"
                )
                break
    return [
        (category["title"], groups[category["title"]])
        for category in rules["categories"]
        if category["title"] in groups
    ]


def merge_notes(original, groups):
    body = original if original != "No user-facing changes." else ""
    for heading, lines in groups:
        pattern = re.compile(
            rf"(^### {re.escape(heading)}\n)(.*?)(?=^### |\Z)", re.M | re.S
        )
        matches = list(pattern.finditer(body))
        if len(matches) > 1:
            raise ValueError(
                f"Resolve duplicate changelog heading {heading!r} before refreshing"
            )
        block = "\n".join(lines)
        if matches:
            match = matches[0]
            body = body[: match.start()] + match[1] + match[2].rstrip() + "\n" + block
            # Use the original slice for this heading, including later categories.
            end = match.end()
            body += "\n\n" + match.string[end:]
        else:
            body = body.rstrip() + f"\n\n### {heading}\n\n{block}"
    return body.strip() or "No user-facing changes."


def validate_diff(base, head, tag):
    paths = set(git("diff", "--name-only", base, head).splitlines())
    found, project, lock = version_metadata(head)
    _, previous_project, previous_lock = version_metadata(base)
    if (
        paths != FILES
        or found != tag
        or (project, lock) != (previous_project, previous_lock)
    ):
        raise ValueError(
            "A release PR can change only the version values and its changelog entry"
        )
    metadata, notes = entry(head, tag)
    if metadata["through"] != base or not notes.strip():
        raise ValueError("The reviewed range or release notes are invalid")

    def normalize(text):
        heading, _, rest = text.partition("\n")
        return heading + "\n" + rest.strip()

    old = show(base, "CHANGELOG.md")
    proposed = show(head, "CHANGELOG.md")
    record = next(
        match for match in RECORD.finditer(proposed) if match[2] == f"## {tag}"
    )
    start, end = record.span()
    if normalize(proposed[:start] + proposed[end:]) != normalize(old):
        raise ValueError("Preserve earlier changelog entries in a release PR")


def prepare(args):
    head = git("rev-parse", "HEAD")
    if head != git("rev-parse", "origin/main"):
        raise ValueError("Checkout the current main commit before preparing a release")
    baseline = published_tag()
    changes = range_changes(baseline, head)
    tag = next_tag(baseline, head, changes, args.supersedes)
    if not tag:
        print("No commits warrant a stable release.")
        return
    version_key(tag)
    old = None
    original = ""
    previous_head = ""
    prs = json.loads(
        cmd(
            "gh",
            "pr",
            "list",
            "--base",
            "main",
            "--head",
            BRANCH,
            "--json",
            "number,headRefOid,author",
        )
    )
    if prs:
        if len(prs) != 1 or prs[0]["author"]["login"] not in {
            "github-actions[bot]",
            "app/github-actions",
        }:
            raise ValueError("The reserved release branch has an unexpected PR")
        previous_head = prs[0]["headRefOid"]
        old_changelog = show(previous_head, "CHANGELOG.md")
        old, _, original = sections(old_changelog)[0]
        if (
            old["baseline"] != baseline
            or old.get("supersedes") != args.supersedes
            or not ancestor(old["through"], head)
        ):
            raise ValueError(
                "The existing release PR has a conflicting range. Resolve it before refreshing."
            )
    new_shas = (
        None
        if not old
        else set(git("rev-list", f'{old["through"]}..{head}').splitlines())
    )
    additions = [
        item
        for item in changes
        if new_shas is None or item[1]["merge_commit_sha"] in new_shas
    ]
    notes = merge_notes(original, render_notes(additions))
    metadata = {
        "baseline": baseline,
        "through": head,
        "tag": tag,
        "supersedes": args.supersedes,
    }
    summary = f"# {tag}\n\nRange: `{baseline}..{head}`\n\n{notes}\n"
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a") as stream:
            stream.write(summary)
    else:
        print(summary)
    if args.preview:
        return
    if old and old == metadata:
        print(
            cmd(
                "gh",
                "pr",
                "view",
                str(prs[0]["number"]),
                "--json",
                "url",
                "--jq",
                ".url",
            )
        )
        return
    git("config", "user.name", "github-actions[bot]")
    git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    git("switch", "--detach", previous_head or head)
    if previous_head:
        git("merge", "--no-edit", head)
    changelog = Path("CHANGELOG.md")
    current = changelog.read_text()
    if previous_head:
        current = RECORD.sub("", current, count=1)
    heading, separator, rest = current.partition("\n")
    record = f"<!-- release: {json.dumps(metadata, sort_keys=True)} -->\n## {tag}\n\n{notes}\n<!-- end-release -->"
    changelog.write_text(f"{heading}{separator}\n{record}\n\n{rest.lstrip()}")
    get_provider(config.read_cfg()).set_version(tag[1:])
    cmd("uv", "lock", "--locked")
    git("add", *sorted(FILES))
    title = f"chore(release): prepare {tag}"
    git("commit", "-m", title)
    validate_diff(head, "HEAD", tag)
    body = "## No release note\n\nRelease bookkeeping. Review the version and the changelog entry before merging."
    if prs:
        cmd("gh", "pr", "edit", str(prs[0]["number"]), "--title", title, "--body", body)
    git("push", "origin", f"HEAD:refs/heads/{BRANCH}")
    if not prs:
        print(
            cmd(
                "gh",
                "pr",
                "create",
                "--base",
                "main",
                "--head",
                BRANCH,
                "--title",
                title,
                "--body",
                body,
            )
        )


def gate(args):
    if not re.fullmatch(r"[a-f0-9]{40}", args.sha):
        raise ValueError("Expected a full commit SHA")
    if not ancestor(args.sha, "origin/main"):
        raise ValueError("The source commit is not in main")
    pr = commit_pr(args.sha) if args.recovery else None
    if not pr:
        try:
            pr = commit_pr(args.sha)
        except ValueError:
            # An ordinary push without a version change is not a release.
            if not git(
                "diff",
                "--name-only",
                f"{args.sha}^",
                args.sha,
                "--",
                "pyproject.toml",
                "uv.lock",
            ):
                return
            raise
    if not is_release_pr(pr):
        if args.recovery:
            raise ValueError("The requested source is not an approved release commit")
        return
    detail = api(f"repos/{{owner}}/{{repo}}/pulls/{pr['number']}")
    if detail["merged_by"]["type"] != "User":
        raise ValueError("A maintainer must merge the release PR")
    tag = package_tag(args.sha)
    parent = git("rev-parse", f"{args.sha}^")
    validate_diff(parent, args.sha, tag)
    metadata, notes = entry(args.sha, tag)
    if args.tag and args.tag != tag:
        raise ValueError("The requested tag and approved version differ")
    ref = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}"],
        capture_output=True,
        text=True,
    )
    if ref.returncode == 0 and ref.stdout.strip() != args.sha:
        raise ValueError(f"Existing tag {tag} points to another source commit")
    baseline = published_tag()
    if version_key(baseline) >= version_key(tag):
        if baseline == tag and ref.returncode == 0:
            print(f"{tag} is already published; no outputs will be changed")
            return
        raise ValueError(f"{tag} is older than the published release {baseline}")
    if metadata["baseline"] != baseline or package_tag("origin/main") != tag:
        raise ValueError(
            "This release's baseline changed or the proposal was superseded"
        )
    expected = next_tag(
        baseline, parent, range_changes(baseline, parent), metadata.get("supersedes")
    )
    if expected != tag:
        raise ValueError(f"Reviewed version {tag} is inconsistent with {expected}")
    checks = json.loads(
        cmd("gh", "pr", "checks", str(pr["number"]), "--json", "name,bucket")
    )
    if not CHECKS <= {check["name"] for check in checks if check["bucket"] == "pass"}:
        raise ValueError("Both release PR checks must be green")
    Path("release-notes.md").write_text(notes + "\n")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a") as stream:
        stream.write(f"tag={tag}\nsha={args.sha}\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    prep = commands.add_parser("prepare")
    prep.add_argument("--preview", action="store_true")
    prep.add_argument("--supersedes")
    prep.set_defaults(handler=prepare)
    publish = commands.add_parser("gate")
    publish.add_argument("sha")
    publish.add_argument("--tag", default="")
    publish.add_argument("--recovery", action="store_true")
    publish.set_defaults(handler=gate)
    commands.add_parser("check-pr").set_defaults(handler=lambda _: validate_pr())
    args = parser.parse_args()
    try:
        args.handler(args)
    except (KeyError, ValueError, OSError) as error:
        sys.exit(f"Release error: {error}")


if __name__ == "__main__":
    main()
