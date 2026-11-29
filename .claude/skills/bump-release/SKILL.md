---
name: bump-release
description: Preview or prepare the next stable eos-downloader release with Commitizen
---

Use the GitHub Actions **Prepare release** workflow on `main`. Read
`.github/docs/release.md` for repository configuration and recovery.

1. For a preview, use `gh workflow run release-prepare.yml --ref main -f dry_run=true`.
2. When asked to prepare the release PR, use
   `gh workflow run release-prepare.yml --ref main -f dry_run=false`.
3. Show the proposed version and release PR. A maintainer reviews and merges the
   PR to authorize publication.
