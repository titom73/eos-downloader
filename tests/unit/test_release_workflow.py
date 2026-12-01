"""Regression tests for release rules that are hard to exercise in production."""

import importlib
import json
import os
import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest


@pytest.fixture
def release_modules(monkeypatch):
    """Load the release scripts from their workflow location."""
    scripts = Path(__file__).resolve().parents[2] / ".github" / "scripts"
    monkeypatch.syspath_prepend(str(scripts))
    return tuple(
        importlib.import_module(name)
        for name in ("release", "release_artifacts", "release_pages")
    )


@pytest.mark.parametrize(
    ("messages", "expected"),
    [
        (["fix: resolve", "build: update"], "v0.16.1"),
        (["feat: add", "fix: resolve"], "v0.17.0"),
        (["fix!: remove a flag"], "v0.17.0"),
        (["chore: change\n\nBREAKING CHANGE: use the new command"], "v0.17.0"),
        (["ci: update"], None),
    ],
)
def test_version_policy_uses_published_baseline(release_modules, messages, expected):
    release, _, _ = release_modules
    with patch.object(release, "package_tag", return_value="v0.16.0"):
        assert (
            release.next_tag("v0.16.0", "HEAD", [(text, {}, ()) for text in messages])
            == expected
        )


def test_replacement_cannot_reissue_reserved_version(release_modules):
    release, _, _ = release_modules
    with patch.object(release, "package_tag", return_value="v0.16.1"):
        assert (
            release.next_tag("v0.16.0", "HEAD", [("fix: repair", {}, ())], "v0.16.1")
            == "v0.16.2"
        )
        with pytest.raises(ValueError, match="earlier release is incomplete"):
            release.next_tag("v0.16.0", "HEAD", [("fix: repair", {}, ())])


def test_note_refresh_keeps_other_categories_and_edits(release_modules):
    release, _, _ = release_modules
    notes = (
        "### Fixed issues\n\n- Maintainer edit\n\n### Documentation\n\n- Existing note"
    )
    result = release.merge_notes(notes, [("Fixed issues", ["- New PR"])])
    assert result == notes.replace("- Maintainer edit", "- Maintainer edit\n- New PR")
    assert (
        release.migration_notes({"body": "BREAKING CHANGE: use the new command"})
        == "use the new command"
    )


def test_different_run_cannot_supply_recovery_bundle(release_modules, monkeypatch):
    _, artifacts, _ = release_modules
    monkeypatch.setattr(
        artifacts,
        "manifest",
        lambda: {
            "tag": "v0.16.1",
            "sha": "a" * 40,
            "run": "42",
            "files": {},
        },
    )
    monkeypatch.setattr(artifacts, "inventory", dict)
    responses = [
        {
            "workflow_id": 12,
            "head_sha": "b" * 40,
            "head_branch": "main",
            "event": "push",
        },
        {"id": 12},
    ]
    args = type("Inputs", (), {"tag": "v0.16.1", "sha": "a" * 40, "run": "42"})()
    with patch.object(artifacts, "api", side_effect=responses):
        with pytest.raises(ValueError, match="approved commit"):
            artifacts.verify(args)


def test_development_deploy_preserves_release_pages(release_modules, tmp_path):
    _, artifacts, pages = release_modules
    site = tmp_path / "history"
    site.mkdir()
    rendered = tmp_path / "rendered"
    rendered.mkdir()
    index = rendered / "index.html"
    index.write_text("release", encoding="utf-8")
    expected = artifacts.tree_digest(rendered)
    pages.install(site, rendered, "v0.16.1", "a" * 40, expected)
    index.write_text("development", encoding="utf-8")
    pages.install(site, rendered, "main", "b" * 40, "")
    assert (site / "stable/index.html").read_text(encoding="utf-8") == "release"
    assert (site / "development/index.html").read_text(
        encoding="utf-8"
    ) == "development"
    records = json.loads((site / "versions.json").read_text(encoding="utf-8"))
    assert [record["version"] for record in records] == ["main", "v0.16.1"]
    with pytest.raises(ValueError, match="Existing documentation"):
        pages.install(
            site, rendered, "v0.16.1", "a" * 40, artifacts.tree_digest(rendered)
        )


def test_release_build_uses_event_revision():
    """Recovery inputs must not choose code executed in the main cache scope."""
    import yaml

    root = Path(__file__).resolve().parents[2]
    workflow = yaml.safe_load((root / ".github/workflows/release.yml").read_text())
    checkout = workflow["jobs"]["build"]["steps"][0]
    assert checkout["with"]["ref"] == "${{ github.sha }}"
    bundle_step = next(
        step for step in workflow["jobs"]["gate"]["steps"] if step.get("id") == "bundle"
    )
    assert 'test "$SOURCE_SHA" = "$GITHUB_SHA"' in bundle_step["run"]


def test_release_tools_disable_shared_caches():
    """Building a release must not save dependency caches in the default branch."""
    import yaml

    root = Path(__file__).resolve().parents[2]
    action = yaml.safe_load(
        (root / ".github/actions/release-uv/action.yml").read_text()
    )
    setup = next(
        step
        for step in action["runs"]["steps"]
        if step.get("uses", "").startswith("astral-sh/setup-uv@")
    )
    assert setup["with"]["enable-cache"] == "false"


@pytest.mark.parametrize(
    ("same_revision", "retained", "success"),
    [(False, False, False), (True, False, True), (False, True, True)],
)
def test_bundle_resolution_enforces_event_revision(
    tmp_path, same_revision, retained, success
):
    """Run the actual gate shell for new builds and historical artifact reuse."""
    import yaml

    root = Path(__file__).resolve().parents[2]
    workflow = yaml.safe_load((root / ".github/workflows/release.yml").read_text())
    step = next(
        item for item in workflow["jobs"]["gate"]["steps"] if item.get("id") == "bundle"
    )
    gh = tmp_path / "gh"
    gh.write_text(
        '#!/bin/sh\ncase "$2" in *"/artifacts?"*) echo "$RETAINED";; '
        "*) echo 42;; esac\n",
        encoding="utf-8",
    )
    git = tmp_path / "git"
    git.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
    gh.chmod(0o755)
    git.chmod(0o755)
    output = tmp_path / "output"
    environment = {
        **os.environ,
        "PATH": str(tmp_path) + os.pathsep + os.environ["PATH"],
        "ORIGINAL_RUN": "",
        "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_RUN_ID": "99",
        "SOURCE_SHA": "a" * 40,
        "GITHUB_SHA": ("a" if same_revision else "b") * 40,
        "TAG": "v0.16.1",
        "GITHUB_OUTPUT": str(output),
        "RETAINED": str(int(retained)),
    }
    result = subprocess.run(
        ["bash", "-e", "-o", "pipefail", "-c", step["run"]],
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )
    assert (result.returncode == 0) == success, result.stdout + result.stderr
    if success:
        values = output.read_text(encoding="utf-8")
        assert ("reuse=true" if retained else "reuse=false") in values
        assert ("run=42" if retained else "run=99") in values
    else:
        assert "Historical build unavailable" in result.stdout
        assert not output.exists()
