# Implementation Plan: Stable GitHub Releases with Commitizen

**Branch**: `feat/commitizen-github-releases` | **Date**: 2026-11-29 | **Spec**: [spec.md](spec.md)  
**Input**: Feature specification from `specs/002-commitizen-github-releases/spec.md`.

## Summary

Use Commitizen to propose the next stable SemVer release and generate English notes from GitHub PRs. A manual preparation workflow opens one release PR. Merging it authorizes a single publication workflow that builds from the exact merge commit, checks all destinations, and publishes the reviewed GitHub Release. The workflow retains build outputs so a partial failure can resume with the same artifacts.

## Technical Context

| Area | Choice |
| --- | --- |
| Language/version | Python 3.10–3.13 for the project. Use the repository's configured CI default Python for release automation. |
| Dependencies | uv, Commitizen, GitHub Actions, PyPI Trusted Publishing, Buildx, Skopeo, MkDocs and Mike. |
| Storage | Version in `pyproject.toml` and `uv.lock`. Notes in `CHANGELOG.md`. Retained build bundle and manifest in Actions. Historical doc versions in `gh-pages`. |
| Validation | Existing Python quality gates, workflow lint, dry-run preparation, and staging acceptance scenarios in [quickstart.md](quickstart.md). |
| Target platform | GitHub-hosted Linux runners. Container images for `linux/amd64` and `linux/arm64`. |
| Project type | Release automation for the existing Python CLI and container images. |
| Performance goals | Build each artifact once per release. Reuse retained outputs for retries. |
| Constraints | Stable versions only initially, human review in a release PR, default GitHub token, no rewrite of past releases, one stable release in progress at a time. |
| Scope | PyPI package, two images on each existing registry, versioned documentation, and one GitHub Release. |

## Constitution Check

The Spec Kit constitution contains its initial placeholders. Apply the repository's documented uv workflow, existing `make check` quality gate, and GitButler branch discipline. Planning artifacts belong on the dedicated feature branch selected for this change.

**Before research**: Pass. The proposed workflow uses the existing packaging and distribution targets and preserves maintainer review.

**After design**: Pass. Version metadata stays uv-managed, release checks reuse project CI, and permission-bearing jobs operate on the verified main commit and retained artifacts. Repository and Pages settings are explicit rollout steps.

## Project Structure

### Documentation (this feature)

```text
specs/002-commitizen-github-releases/
├── spec.md
├── checklists/requirements.md
├── plan.md
├── research.md
├── data-model.md
├── contracts/release-workflow.md
└── quickstart.md
```

### Source Code (repository root)

```text
pyproject.toml
uv.lock
.cz.toml
CHANGELOG.md
Dockerfile
Dockerfile.docker
.github/
├── docs/release.md
├── pull_request_template.md
├── release.yml
├── scripts/                        # Release range, notes and artifact checks
└── workflows/
    ├── pr-management.yml
    ├── pr-triage.yml
    ├── release-prepare.yml
    ├── release.yml
    └── documentation.yml
```

**Structure Decision**: Keep release logic in repository automation and reuse the existing build/publish workflows. Keep the job that authenticates to PyPI in `.github/workflows/release.yml` with the existing environment.

## Phase 0 — Resolve integration constraints

[Research](research.md) records the version provider, token behavior, package and image identity, and Pages deployment choices. The [data model](data-model.md) defines how a proposal and retained build map to a published release. The [workflow contract](contracts/release-workflow.md) covers preparation, publication, and recovery.

## Phase 1 — Prepare and review

1. **Migrate from bumpver.** Start at the published `v0.16.0` release, ignoring drafts of that existing version when finding in-progress candidates. Normalize the project version to `0.16.0` and check its lockfile entry. Remove bumpver from dependencies, release instructions and its local release skill. Configure Commitizen's `uv` provider, stable SemVer and tag format. Preserve accepted legacy commit types such as `doc` and `bump`, and allow `perf` and the `release` scope in PR checks. Parse the highest increment from merged commit subjects and breaking footers. Treat release bookkeeping and routine maintenance as non-incrementing.
2. **Align PR checks with the squash commit.** Add an English release summary, a no-note choice, and migration guidance to the PR template. Reuse the categories and exclusions in `.github/release.yml`, with breaking classification checked against the PR's conventional marker. On `main`, require PRs and up-to-date branches, use squash only, default the squash title/body to the PR title/body, and disable force pushes. Make the metadata check and one aggregate CI status always report, including on documentation, lockfile, and workflow changes. Preserve the existing triage automation where it still supplies labels. Run approval-gated bot PR checks when GitHub prompts. Detect a changed squash type or breaking marker. Halt preparation with the PR and commit identified. A separate reviewed PR can add the approved message for that exact SHA and PR number to `.github/release-corrections.json` without rewriting main.
3. **Generate the proposal.** Dispatch `release-prepare.yml` on `main`, with a read-only preview option. Fetch tags and the full main history. Resolve the last published stable tag and compare its commit to the current main SHA. Check that Commitizen uses that baseline. If main already contains a newer version with incomplete publication, direct the maintainer to recovery or explicit supersession. Map merged commits in that range to PRs, deduplicate by PR number, and group qualifying summaries and migration text. Use the existing PR summary or title for historical entries such as [#258](https://github.com/titom73/eos-downloader/pull/258). An empty version increment ends preparation without writing a PR.
4. **Maintain one review.** Use `release/next` and record the previous published tag and prepared-through main SHA in machine-readable changelog metadata outside the published notes body. Run one prepare operation at a time. Refreshes add newly covered entries and preserve edited prose. Report conflicts instead of force-pushing over a maintainer's commit. Detect stale checkpoints on the PR, even if someone has used GitHub's Update branch action. Recheck that the base matches before publication.

## Phase 2 — Publish and recover

1. **Verify the merge.** Trigger `release.yml` from a push to `main`. Resolve the merged same-repository release PR associated with the event SHA, verify it came from `release/next` and matches its reviewed diff, then verify the preparation checkpoint against the squash commit's parent. Recompute the expected bump from the exact range and the Commitizen policy at the checked base, verify metadata and required checks, and pin all builds to that SHA. Skip ordinary main pushes at the initial gate. Serialize complete publication and recovery runs with workflow-level concurrency and queueing enabled. Reconcile in-progress state on entry so two runs cannot reserve the same version.
2. **Build before publishing.** Run the relevant checks and stage the wheel, sdist, checksums, rendered versioned documentation, and both multi-platform OCI archives. Correct the Dockerfile stages to target the requested platform and validate that each OCI index contains working AMD64 and ARM64 images. Persist a manifest with source SHA, file hashes, OCI digests, and a versioned documentation tree hash. Keep jobs with write permissions separate from the builds.
3. **Reserve the version and stage the GitHub Release.** Create the exact `vX.Y.Z` tag after builds pass. Reuse an existing tag only if it resolves to the same source commit. Create or reconcile one draft with the approved notes and the three downloadable assets. Protect `v*` tags against updates and deletions and enable immutable published GitHub releases. Keep the tag creation and downstream jobs in the same run because the default token's tag push will not launch another release workflow.
4. **Deliver the artifacts.** Verify already-published PyPI files by SHA-256 and upload only missing distributions using Trusted Publishing. Copy each OCI index to both registries while preserving digests, verify the existing or new version tags, and retain `vX.Y.Z` and `vX.Y.Z-dind` naming. Assemble the rendered version into the latest Mike history, verify that an existing version matches the original tree, and deploy the site explicitly with GitHub Pages Actions. Use one docs writer at a time for both stable and development deployments. Persist the assembled Mike tree as a fast-forward update to `gh-pages` before every deployment, preserving historical pages and both aliases. Refresh `latest`, `latest-dind`, and `stable` at finalization without moving a pointer backwards on retry. Include the new `stable` target in the explicit Pages deployment and confirm the deploy result. Publish the draft once the destinations and aliases have been verified.
5. **Resume or supersede.** Report success, pending targets, and conflicts independently in the Actions summary. Rerun failed jobs using the same retained build. Support a recovery dispatch keyed to the exact approved squash SHA, with the existing tag and original build run when available. Before any public write, revalidate the same-repository workflow and source, validate retained bundle hashes and reject superseded releases. A pre-tag failure may rebuild from the dispatch event's SHA if the original build did not complete. For an older source, rerun the original workflow so its event still identifies that source, or prepare a replacement. Build jobs check out the event SHA and disable shared caches. Retain the bundle for up to 90 days, within the repository limit. If the exact input is unavailable or an immutable output conflicts, leave that release incomplete. Allow an explicit supersession recorded in a new reviewed release PR. Both preparation and the merge gate select the greater of Commitizen's normal proposal and the next patch after the reserved version. The release PR records the unpublished version on main being replaced, and the earlier release cannot resume after the replacement merges. Keep the previous tag, draft and published artifacts.

## Phase 3 — Stage and roll out

1. Exercise the approved version policy, note review and recovery cases in [quickstart.md](quickstart.md) using isolated destinations.
2. Coordinate the repository settings with the workflow cutover. Set required checks after their status names exist, confirm bot PR creation and PyPI Trusted Publishing configuration, and migrate the Pages source to GitHub Actions. Preserve `gh-pages` and verify historical, stable, and development URLs during the switch.
3. Replace the old tag-only publishers and release notes commands alongside the new workflow. Keep the existing main documentation path working with explicit Pages deployment. Update the contributor and release instructions to cover preview, review, partial failure, and supersession.
4. Preview the initial range after `v0.16.0` and verify the published baseline and dependency-only exclusions. The first production publication starts when a maintainer merges its prepared release PR.
