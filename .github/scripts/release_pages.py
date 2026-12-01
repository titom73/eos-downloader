"""Install a rendered documentation tree into the persistent Mike history."""

import argparse
import json
import re
import shutil
from pathlib import Path

from release_artifacts import tree_digest


def install(site, rendered, version, sha, expected):
    """Update one version and its alias without replacing released content."""
    if not re.fullmatch(r"main|v[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError(f"Unknown documentation version {version!r}")
    versions_path = site / "versions.json"
    versions = json.loads(versions_path.read_text()) if versions_path.exists() else []
    current = next(
        (record for record in versions if record["version"] == version), None
    )
    target = site / version
    actual = tree_digest(rendered)
    if expected and actual != expected:
        raise ValueError("The documentation tree does not match the retained artifact")
    stable = version != "main"
    alias = "stable" if stable else "development"
    if target.exists() and stable:
        if (
            not current
            or current.get("properties", {}).get("source_sha") != sha
            or tree_digest(target) != actual
        ):
            raise ValueError(
                f"Existing documentation {version} conflicts with this build"
            )
    else:
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(rendered, target)
    if not current:
        current = {"version": version, "title": version, "aliases": []}
        if stable:
            versions.insert(
                next(
                    (i for i, v in enumerate(versions) if v["version"] != "main"),
                    len(versions),
                ),
                current,
            )
        else:
            versions.insert(0, current)
    current.setdefault("properties", {})["source_sha"] = sha
    for record in versions:
        record["aliases"] = [value for value in record["aliases"] if value != alias]
    current["aliases"].append(alias)
    versions_path.write_text(json.dumps(versions, indent=2) + "\n")
    alias_path = site / alias
    if alias_path.is_symlink() or alias_path.is_file():
        alias_path.unlink()
    elif alias_path.exists():
        shutil.rmtree(alias_path)
    # Keep the existing Mike alias URLs. The Pages upload materializes symlinks.
    alias_path.symlink_to(version, target_is_directory=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("rendered", type=Path)
    parser.add_argument("version")
    parser.add_argument("sha")
    parser.add_argument("--digest", default="")
    args = parser.parse_args()
    install(args.site, args.rendered, args.version, args.sha, args.digest)


if __name__ == "__main__":
    main()
