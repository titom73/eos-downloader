"""Record release artifact identity and deliver only missing versioned outputs."""

import argparse
import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

ROOT = Path("bundle")
MANIFEST = ROOT / "manifest.json"


def run(*args):
    return subprocess.check_output(args)


def api(path, *args):
    return json.loads(run("gh", "api", path, *args))


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def tree_digest(root):
    files = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Documentation cannot contain symlinks: {path}")
        if path.is_file():
            files[path.relative_to(root).as_posix()] = digest(path)
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def image_bytes(reference):
    result = subprocess.run(
        ["skopeo", "inspect", "--raw", reference], capture_output=True, check=False
    )
    if not result.returncode:
        return result.stdout
    error = result.stderr.decode(errors="replace")
    if reference.startswith("docker://") and any(
        text in error.lower()
        for text in (
            "manifest unknown",
            "manifest_unknown",
            "name unknown",
            "status code: 404",
        )
    ):
        return None
    raise ValueError(f"Cannot inspect {reference}: {error.strip()}")


def image_digest(reference):
    raw = image_bytes(reference)
    return "sha256:" + hashlib.sha256(raw).hexdigest() if raw else None


def manifest():
    return json.loads(MANIFEST.read_text())


def inventory():
    return {
        path.relative_to(ROOT).as_posix(): {
            "size": path.stat().st_size,
            "sha256": digest(path),
        }
        for path in sorted(ROOT.rglob("*"))
        if path.is_file() and path != MANIFEST
    }


def create(args):
    packages = sorted((ROOT / "python").iterdir())
    if sorted(path.name.endswith(".whl") for path in packages) != [
        False,
        True,
    ] or not any(path.name.endswith(".tar.gz") for path in packages):
        raise ValueError("Expected one wheel and one source distribution")
    (ROOT / "SHA256SUMS").write_text(
        "".join(f"{digest(path)}  {path.name}\n" for path in packages)
    )
    images = {}
    for variant in ("standard", "dind"):
        raw = image_bytes(f"oci-archive:{ROOT}/{variant}.tar")
        index = json.loads(raw)
        platforms = {
            item["platform"]["architecture"]: item["digest"]
            for item in index["manifests"]
            if item.get("platform", {}).get("os") == "linux"
        }
        if set(platforms) != {"amd64", "arm64"}:
            raise ValueError(f"{variant} image must include AMD64 and ARM64")
        images[variant] = {
            "digest": "sha256:" + hashlib.sha256(raw).hexdigest(),
            "platforms": platforms,
        }
    MANIFEST.write_text(
        json.dumps(
            {
                "tag": args.tag,
                "sha": args.sha,
                "files": inventory(),
                "images": images,
                "docs": tree_digest(Path("site")),
                "run": os.environ["GITHUB_RUN_ID"],
                "attempt": os.environ["GITHUB_RUN_ATTEMPT"],
            },
            indent=2,
        )
        + "\n"
    )


def verify(args):
    data = manifest()
    if (data["tag"], data["sha"], data["run"]) != (args.tag, args.sha, args.run):
        raise ValueError(
            "The retained bundle belongs to another release or workflow run"
        )
    if data["files"] != inventory():
        raise ValueError("The bundle differs from its build manifest")
    original = api(f"repos/{{owner}}/{{repo}}/actions/runs/{args.run}")
    if str(original["workflow_id"]) != str(
        api("repos/{owner}/{repo}/actions/workflows/release.yml")["id"]
    ):
        raise ValueError("The bundle was not produced by release.yml")
    if original["event"] == "push":
        if original["head_sha"] != args.sha:
            raise ValueError(
                "The bundle's originating push did not build the approved commit"
            )
    elif original["event"] != "workflow_dispatch":
        raise ValueError("Unexpected event for the originating workflow")
    if (
        original["head_branch"] != "main"
        or original["head_repository"]["full_name"] != os.environ["GH_REPO"]
    ):
        raise ValueError(
            "Only the repository's main release workflow can produce a bundle"
        )


def release_for(tag):
    pages = json.loads(
        run(
            "gh",
            "api",
            "--paginate",
            "--slurp",
            "repos/{owner}/{repo}/releases?per_page=100",
        )
    )
    matches = [item for page in pages for item in page if item["tag_name"] == tag]
    if len(matches) > 1:
        raise ValueError(f"More than one GitHub Release exists for {tag}")
    return matches[0] if matches else None


def guard(tag):
    """Reject stale reruns before a job with write access changes a destination."""
    contents = api("repos/{owner}/{repo}/contents/pyproject.toml?ref=main")
    project = tomllib.loads(base64.b64decode(contents["content"]).decode())["project"]
    if "v" + project["version"].removeprefix("v") != tag:
        raise ValueError(f"{tag} was superseded or does not match current main")


def stage(args):
    tag, sha = args.tag, args.sha
    guard(tag)
    listing = json.loads(
        run("gh", "api", f"repos/{{owner}}/{{repo}}/git/matching-refs/tags/{tag}")
    )
    matching = [ref for ref in listing if ref["ref"] == f"refs/tags/{tag}"]
    if matching:
        target = matching[0]["object"]
        while target["type"] == "tag":
            target = api(f"repos/{{owner}}/{{repo}}/git/tags/{target['sha']}")["object"]
        if target["sha"] != sha:
            raise ValueError(
                f"Existing tag {tag} points to {target['sha']}, expected {sha}"
            )
    elif not args.finalize:
        api(
            "repos/{owner}/{repo}/git/refs",
            "-f",
            f"ref=refs/tags/{tag}",
            "-f",
            f"sha={sha}",
        )
    else:
        raise ValueError(f"Expected tag {tag} to exist before finalization")
    release = release_for(tag)
    notes = Path("release-notes.md").read_text()
    if release is None and not args.finalize:
        run(
            "gh",
            "release",
            "create",
            tag,
            "--draft",
            "--verify-tag",
            "--title",
            tag,
            "--notes-file",
            "release-notes.md",
        )
        release = release_for(tag)
    if (
        not release
        or release["body"].rstrip() != notes.rstrip()
        or release["name"] != tag
    ):
        raise ValueError(
            f"The draft for {tag} does not have the approved notes and title"
        )
    expected = {
        path.name: path
        for path in [(ROOT / "SHA256SUMS"), *(ROOT / "python").iterdir()]
    }
    assets = {asset["name"]: asset for asset in release["assets"]}
    for name, asset in assets.items():
        if name not in expected or asset["digest"] != "sha256:" + digest(
            expected[name]
        ):
            raise ValueError(
                f"Existing GitHub asset {name} conflicts with the retained artifact"
            )
    missing = expected.keys() - assets.keys()
    if args.finalize:
        if missing:
            raise ValueError("GitHub Release assets are incomplete")
        if release["draft"]:
            api(
                f"repos/{{owner}}/{{repo}}/releases/{release['id']}",
                "--method",
                "PATCH",
                "-F",
                "draft=false",
                "-f",
                "make_latest=true",
            )
    elif release["draft"] and missing:
        run(
            "gh",
            "release",
            "upload",
            tag,
            *(str(expected[name]) for name in sorted(missing)),
        )
    elif missing:
        raise ValueError("A published GitHub Release is missing assets")


def pypi(args):
    data = manifest()
    guard(data["tag"])
    expected = {path.name: path for path in (ROOT / "python").iterdir()}
    index = os.getenv("RELEASE_PYPI_INDEX") or "https://pypi.org"
    try:
        with urlopen(
            f"{index.rstrip('/')}/pypi/eos-downloader/{data['tag'][1:]}/json",
            timeout=30,
        ) as response:
            files = json.load(response)["urls"]
    except HTTPError as error:
        if error.code != 404:
            raise
        files = []
    present = set()
    for file in files:
        name = file["filename"]
        if name not in expected or file["digests"]["sha256"] != digest(expected[name]):
            raise ValueError(
                f"Existing PyPI file {name} conflicts with the retained artifact"
            )
        present.add(name)
    missing = expected.keys() - present
    if args.verify and missing:
        raise ValueError(f"Missing PyPI files: {', '.join(sorted(missing))}")
    if not args.verify:
        output = Path("pypi-upload")
        output.mkdir(exist_ok=False)
        for name in missing:
            shutil.copyfile(expected[name], output / name)
        with Path(os.environ["GITHUB_OUTPUT"]).open("a") as stream:
            stream.write(f"upload={str(bool(missing)).lower()}\n")


def images(args):
    data = manifest()
    guard(data["tag"])
    destinations = [
        (
            variant,
            f"docker://{registry}:{data['tag']}{suffix}",
            f"docker://{registry}:{alias}",
        )
        for registry in (
            os.environ["DOCKER_IMAGE"],
            "ghcr.io/" + os.environ["DOCKER_IMAGE"],
        )
        for variant, suffix, alias in (
            ("standard", "", "latest"),
            ("dind", "-dind", "latest-dind"),
        )
    ]
    checks = []
    for variant, destination, alias in destinations:
        want = data["images"][variant]["digest"]
        current = image_digest(destination)
        if current is not None and current != want:
            raise ValueError(
                f"Existing image {destination} has {current}, expected {want}"
            )
        checks.append((variant, destination, alias, want, current))
    for variant, destination, alias, want, current in checks:
        if args.promote:
            if current != want:
                raise ValueError(f"Missing versioned image {destination}")
            source, target = destination, alias
        else:
            source, target = f"oci-archive:{ROOT}/{variant}.tar", destination
            if current == want:
                continue
        if not args.promote or image_digest(target) != want:
            run("skopeo", "copy", "--all", "--preserve-digests", source, target)
        if image_digest(target) != want:
            raise ValueError(
                f"Published image {target} did not preserve the OCI index digest"
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    for name, handler in (("create", create), ("verify", verify), ("stage", stage)):
        sub = commands.add_parser(name)
        sub.add_argument("tag")
        sub.add_argument("sha")
        if name == "verify":
            sub.add_argument("run")
        if name == "stage":
            sub.add_argument("--finalize", action="store_true")
        sub.set_defaults(handler=handler)
    sub = commands.add_parser("guard")
    sub.add_argument("tag")
    sub.set_defaults(handler=lambda args: guard(args.tag))
    sub = commands.add_parser("pypi")
    sub.add_argument("--verify", action="store_true")
    sub.set_defaults(handler=pypi)
    sub = commands.add_parser("images")
    sub.add_argument("--promote", action="store_true")
    sub.set_defaults(handler=images)
    args = parser.parse_args()
    try:
        args.handler(args)
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Release artifact error: {error}")


if __name__ == "__main__":
    main()
