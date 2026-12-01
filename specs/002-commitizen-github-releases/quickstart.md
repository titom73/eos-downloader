# Quickstart: Validate the release workflow

Run this guide after implementation in a staging repository or equivalent disposable setup with isolated publication destinations. Use a baseline tag and sample history corresponding to `v0.16.0`. Configure the staging Actions permissions, required checks, registry access, test PyPI publisher and Pages deployment before attempting publication.

## 1. Preview versions and notes

1. From a checkout containing the sample commits and tags, run `uv run --locked cz bump --get-next`. Check a fixes-only range for `0.16.1`, a feature range for `0.17.0`, and a breaking range in 0.x mode for `0.17.0`. In a separate fixture, turn off 0.x mode and confirm a breaking change selects `1.0.0`.
2. Dispatch `gh workflow run release-prepare.yml --ref main -f dry_run=true` in the staging repository. Inspect the Actions summary for the same version, grouped English notes and PR links. Confirm the preview creates no release PR or tag.
3. In a maintenance-only fixture, confirm the run reports no increment and creates no release PR. Add a breaking PR without migration guidance and confirm its metadata check fails.

## 2. Review and publish

1. Dispatch `gh workflow run release-prepare.yml --ref main -f dry_run=false`. Approve GitHub's check run if prompted. Verify one PR contains matching package/lockfile versions and the changelog.
2. Edit a note in the release PR. Merge a separate change into staging `main`, confirm the old proposal is blocked, then run preparation again and verify coverage of the new change and preservation of the edit.
3. Merge the release PR after its checks succeed. In the Actions run, confirm the tag resolves to the squash commit, the Python files and both OCI variants use that commit, and the versioned Pages URL is live. Confirm the GitHub Release becomes public with the edited notes and the expected assets.
4. Download the assets with `gh release download v0.16.1` (use the actual test version). In the download directory, run `sha256sum -c SHA256SUMS` or `shasum -a 256 -c SHA256SUMS` on macOS. Compare the listed hashes with the distributions on the staging Python index.

## 3. Recover safely

1. In the staging setup, arrange for one container destination to be unavailable after the Python upload. Confirm the run reports which destination needs recovery and the GitHub Release stays in draft.
2. Restore the destination and rerun failed jobs. Verify the same tag and package digests, the previously missing container image, the correct versioned docs, and the final GitHub Release.
3. In a separate fixture with a mismatched existing digest, verify the run stops and leaves the existing tag and versioned artifact intact.

4. Fail the build before a tag exists. Dispatch recovery by the approved squash
   SHA. Confirm recovery can build when the original bundle was never created and main still points at the approved SHA. Advance main and confirm that a fresh dispatch refuses to build the older SHA, directing the maintainer to the original run or a replacement.
5. Dispatch recovery with an unrelated build run ID. Confirm it stops before
   release writes. Check that a matching bundle from the original release run
   can resume the pending destinations.
6. Supersede an incomplete `v0.16.1` when the ordinary proposal is also
   `v0.16.1`. Verify the new release PR proposes `v0.16.2`, and the old run
   cannot advance the draft or discovery aliases after supersession merges.
7. Trigger development documentation after the staging release. Verify the
   historical version and `stable` still resolve to the same release. Verify
   the updated `gh-pages` tree contains both the stable and development entries.

## 4. Correct a squash message

Merge a PR whose squash changes its Conventional Commit type or breaking
marker. Confirm preparation reports the PR and SHA. Add a reviewed correction
record from the release runbook, then prepare again. Verify the corrected type
changes the version selection as intended and the existing commit is preserved.
