---
description: "Implementation tasks for stable GitHub releases with Commitizen"
---

# Tasks: Stable GitHub Releases with Commitizen

**Input**: [Spec](spec.md), [plan](plan.md), [research](research.md), [data model](data-model.md), [workflow contract](contracts/release-workflow.md), and [quickstart](quickstart.md).

**Prerequisites**: Work in the `feat/commitizen-github-releases` worktree with the current uv and CI configuration. Use a staging repository and isolated destinations for publication rehearsals.

## Format: `[ID] [P?] [Story] Description`

- **[P]** marks tasks with disjoint write paths that can run together once their listed prerequisites are complete.
- **[Story]** maps each task in a story phase to its story in [spec.md](spec.md). All file paths are relative to the feature worktree.

## Phase 1: Setup

**Purpose**: Capture the rollout dependencies before changing the release flow.

- [X] T001 Record the published `v0.16.0` baseline, repository settings, current required-check names, PyPI Trusted Publisher identity, registry destinations, and Pages source in `.github/docs/release.md`. Identify staging equivalents and confirm that rollout can preserve current tags and documentation URLs.

## Phase 2: Foundational

**Purpose**: Establish the shared version, CI, and changelog conventions used by all stories.

- [X] T002 [P] Replace bumpver with a pinned Commitizen development dependency in `pyproject.toml` and `uv.lock`. Normalize the package version to `0.16.0` and add `.cz.toml` with the uv provider, SemVer, `v$version`, and the agreed 0.x policy. Verify that uv resolves the lockfile and the published baseline still agrees.
- [X] T003 [P] Make the project CI emit a stable aggregate required status for every PR into `main` in `.github/workflows/pr-management.yml`, including documentation, lockfile, and workflow changes. Keep the existing checks and Python matrix behind it.
- [X] T004 [P] Create `CHANGELOG.md` and document the record format in `.github/scripts/README.md`, including a marked version section and a separate preparation record. Use [data-model.md](data-model.md#release-proposal) for `Release proposal.Changelog heading`.

**Checkpoint**: Commitizen reads the existing version, CI can supply a required status, and both release workflows can identify a changelog entry.

## Phase 3: User Story 1 - Choose and review the next stable version (Priority: P1) 🎯 MVP

**Goal**: Give a maintainer one editable release PR for the calculated version and the exact range it covers.

**Independent Test**: Use the version and stale-proposal cases in [quickstart.md](quickstart.md). Check patch, minor, breaking in 0.x, the deliberate 1.0 transition, and no release. Confirm that preview writes no refs or PRs and that write mode proposes matching metadata without publishing.

### Implementation for User Story 1

- [X] T005 [US1] Resolve the last published stable tag and exact main commit range in `.github/scripts/release.py`. Ignore a draft of the already published baseline. Detect when main carries a newer unreleased version or a previous release is incomplete and report the recovery path. Use [data-model.md](data-model.md#release-proposal) for `Release proposal.Last published stable tag` and `Release proposal.Prepared-through main commit`.
- [X] T006 [US1] Implement version calculation and synchronized version-file updates for a supplied range in `.github/scripts/release.py`. Use Commitizen's version selector and uv provider, check that Commitizen used the expected baseline, distinguish no increment from errors, and verify the resulting `pyproject.toml` and `uv.lock`. Use [data-model.md](data-model.md#release-proposal) for `Release proposal.Proposed version`.
- [X] T007 [US1] Implement the preparation record reader and writer in `.github/scripts/release.py` for `CHANGELOG.md`. Apply [data-model.md](data-model.md#release-proposal) to `Release proposal.Last published stable tag`, `Release proposal.Prepared-through main commit`, `Release proposal.Proposed version`, and `Release proposal.Changelog heading`.
- [X] T008 [US1] Add the release proposal check to `.github/workflows/pr-management.yml` using `.github/scripts/release.py`. Validate the recorded preparation commit against the current base and the version against the reviewed diff, including after a branch update or manual edit. Enforce `Release proposal.Prepared-through main commit` from [data-model.md](data-model.md#release-proposal).
- [X] T009 [US1] Add the manual `main` dispatch and preview in `.github/workflows/release-prepare.yml`. Wire T005–T007 to report the version and range, exit cleanly on no increment, and use read-only permissions for preview.
- [X] T010 [US1] Add serialized write mode to `.github/workflows/release-prepare.yml` to open or update the `release/next` PR with synchronized versions, its changelog section and a no-note declaration, using `GITHUB_TOKEN` and the title in the workflow contract. Check the current branch tip before updating and abort on concurrent edits. Enforce `Release proposal.Identity` from [data-model.md](data-model.md#release-proposal).

**Checkpoint**: The prepare flow can demonstrate a version and reviewable proposal in staging. The next story fills the notes from the merged PRs.

## Phase 4: User Story 2 - Review notes users can act on (Priority: P1)

**Goal**: Group English notes by the existing release categories, retain the maintainer's changes, and supply the exact reviewed text to publication.

**Independent Test**: Use a sample range with a feature, a fix, documentation, a breaking change, and an excluded PR. Compare the categories and links, reject a breaking PR without migration guidance, and refresh the proposal after editing a note.

### Implementation for User Story 2

- [X] T011 [P] [US2] Add `Release note`, `No release note`, and `Migration guidance` fields to `.github/pull_request_template.md` and document when each applies. Use [data-model.md](data-model.md#release-note) for `Release note.English summary` and `Release note.Migration guidance`.
- [X] T012 [US2] Implement merged PR lookup and categorized note rendering in `.github/scripts/release.py` using exclusions and category order from `.github/release.yml`. Deduplicate by PR number and fall back to the older summary or title for the migration range. Apply [data-model.md](data-model.md#release-note) to `Release note.Identity` (merged PR number and link), `Release note.Category`, `Release note.English summary`, and `Release note.Migration guidance`.
- [X] T013 [US2] Validate PR titles, breaking markers, and note fields with a read-only required job in `.github/workflows/pr-management.yml` backed by `.github/scripts/release.py`. Align `.github/workflows/pr-triage.yml` and `.github/release.yml` for legacy types plus `perf`, the `release` scope, and breaking-label precedence. Use [data-model.md](data-model.md#release-note) for `Release note.Category`, `Release note.English summary`, and `Release note.Migration guidance`.
- [X] T014 [US2] Compare merged squash commit subjects and breaking markers with the corresponding PR records in `.github/scripts/release.py` before bumping. Report the PR and SHA for a mismatch and allow a reviewed correction in `.github/release-corrections.json`. Accommodate the historical baseline records described in `specs/002-commitizen-github-releases/research.md`.
- [X] T015 [US2] Connect the renderer to preview and write mode in `.github/workflows/release-prepare.yml`. Update only the newly covered entries in `CHANGELOG.md` through `.github/scripts/release.py`, preserve editorial changes, handle a changed proposed version, and report a conflict without force-pushing. Apply [data-model.md](data-model.md#release-proposal) to `Release proposal.Prepared-through main commit`, `Release proposal.Changelog heading`, and `Release proposal.Relationships`.
- [X] T016 [US2] Extract only the approved version section in `.github/scripts/release.py` for the publisher. Verify that heading selection is unambiguous and the result retains editorial text while skipping preparation metadata. Use [data-model.md](data-model.md#release-proposal) for `Release proposal.Changelog heading` and [data-model.md](data-model.md#release-note) for `Release note.English summary` and `Release note.Migration guidance` in the approved text.

**Checkpoint**: A dry run shows the proposed notes and PR links, and a refresh keeps a maintainer's edits or reports a conflict.

## Phase 5: User Story 3 - Find and verify the complete published release (Priority: P1)

**Goal**: Publish a reviewed release and all versioned artifacts from the same merged commit.

**Independent Test**: Merge one sample release PR in staging. Verify the commit behind the tag, published notes and checksums, PyPI files, both architectures for both variants in both registries, and the live documentation URL.

### Implementation for User Story 3

- [X] T017 [P] [US3] Correct `Dockerfile` and `Dockerfile.docker` to build for the target platform. Use the existing build contexts and verify Python, uv, and the dind tooling run in the resulting AMD64 and ARM64 images.
- [X] T018 [P] [US3] Implement an artifact manifest and integrity checks in `.github/scripts/release_artifacts.py`. Use [data-model.md](data-model.md#release-artifact-manifest) for `Release artifact manifest.Wheel and source distribution`, `Release artifact manifest.Checksum file`, `Release artifact manifest.Standard and dind image archives`, and `Release artifact manifest.Versioned documentation`. Use [data-model.md](data-model.md#release) for `Release.Versioned artifact manifest`.
- [X] T019 [US3] Gate publication in `.github/scripts/release.py` on the exact main push SHA and its merged same-repository `release/next` PR. Limit the approved release diff to the designated version files and changelog. Verify the reviewed diff, successful required checks, expected increment, synchronized metadata, and preparation checkpoint against the merge parent. Apply [data-model.md](data-model.md#release) to `Release.Identity` and `Release.Release proposal`.
- [X] T020 [P] [US3] Prepare an explicit Actions Pages deployment path in `.github/workflows/documentation.yml` that can accept a pinned release source and retained rendered docs. Serialize site writers, assemble from the current Mike version tree, persist the tree to `gh-pages` with `.github/scripts/release_pages.py`, preserve history and development publishing, and verify the live version after deployment. Store or verify the released tree identity using [data-model.md](data-model.md#release-artifact-manifest) for `Release artifact manifest.Versioned documentation`.
- [X] T021 [US3] Replace the tag-triggered entry in `.github/workflows/release.yml` with a queued main-push run using T019. Skip ordinary pushes, pin builds to the validated commit, run the quality gate, and retain the wheel, sdist, checksums, two multi-platform OCI archives and rendered docs with the manifest from T018 before permitting publication. Use [data-model.md](data-model.md#release) for `Release.Identity` and `Release.Versioned artifact manifest`.
- [X] T022 [US3] Add tag reservation and draft creation in `.github/workflows/release.yml` with `.github/scripts/release_artifacts.py`. Reuse only the matching tag and draft, take the approved notes from T016, and attach the wheel, sdist, and `SHA256SUMS` from the retained build. Apply [data-model.md](data-model.md#release) to `Release.Identity` and `Release.GitHub Release ID and state`.
- [X] T023 [US3] Implement PyPI artifact comparison in `.github/scripts/release_artifacts.py`. Compare the expected filenames and hashes, stage only missing files for upload, and report a mismatch without replacing a file. Use [data-model.md](data-model.md#release-artifact-manifest) for `Release artifact manifest.Wheel and source distribution`.
- [X] T024 [US3] Implement OCI publishing and comparison in `.github/scripts/release_artifacts.py`. Copy the retained multi-platform indexes to Docker Hub and GHCR with digest preservation, verify each versioned ref, and promote `latest` and `latest-dind` without regressing them on retry. Use [data-model.md](data-model.md#release-artifact-manifest) for `Release artifact manifest.Standard and dind image archives`.
- [X] T025 [US3] Wire T020 and T023–T024 into `.github/workflows/release.yml`. Publish the retained Python files using the existing `pypi` environment and job-scoped OIDC, send versioned images before promoting aliases, and deploy the versioned site and stable alias after confirming its rendered tree and destination dependencies.
- [X] T026 [US3] Finalize the GitHub Release in `.github/workflows/release.yml` via `.github/scripts/release_artifacts.py` only after each destination and discovery alias is verified. Require the exact reviewed body and asset checksums. Apply [data-model.md](data-model.md#release) to `Release.GitHub Release ID and state` and `Release.Per-destination status`.

**Checkpoint**: A staging release exposes one approved tag, notes, downloadable files with checksums, and confirmed publication at all five destinations.

## Phase 6: User Story 4 - Recover from a partial publication (Priority: P2)

**Goal**: Resume a release from retained artifacts or stop with the specific conflict and a documented path to a higher release.

**Independent Test**: Use the recovery scenarios in [quickstart.md](quickstart.md). Let PyPI succeed, fail a container destination, and resume the same version. Repeat with a conflicting digest and confirm the existing outputs remain intact.

### Implementation for User Story 4

- [X] T027 [US4] Add manual recovery inputs to `.github/workflows/release.yml` for the approved squash SHA and optional tag and original build run, supporting failure before tagging and ordinary failed-job reruns. Use `.github/scripts/release.py` and `.github/scripts/release_artifacts.py` to validate tag, merge commit, release identity, the original trusted workflow run and retained artifact hashes before entering the same serialized publication jobs. Apply [data-model.md](data-model.md#release) to `Release.Identity` and `Release.Versioned artifact manifest`.
- [X] T028 [US4] Report success, pending work, and conflicts by destination in `.github/workflows/release.yml` for both initial and recovery runs. Describe the required maintainer action for missing build artifacts or digest conflicts. Use [data-model.md](data-model.md#release) for `Release.Per-destination status` and `Release.GitHub Release ID and state`.
- [X] T029 [US4] Implement explicit supersession in `.github/scripts/release.py`. Record the abandoned release in the new reviewed proposal, enforce the automatic bump floor and the higher-than-reserved floor, using the same rule for preparation and the merge gate, and preserve the existing tag, draft, and artifacts. Use [data-model.md](data-model.md#release-proposal) for `Release proposal.Proposed version` and [data-model.md](data-model.md#release) for `Release.Identity` and `Release.GitHub Release ID and state`.
- [X] T030 [US4] Wire T028 into `.github/workflows/release.yml` and T029 into `.github/workflows/release-prepare.yml` and `.github/scripts/release.py`. Reconcile matching outputs, stop the affected destination before replacing a conflicting identity, reject superseded runs before publication writes, and make reruns of completed releases report completion without creating duplicate outputs.

**Checkpoint**: Retrying the same retained build completes the missing destination, and a conflicting version can be superseded only through a reviewed PR.

## Phase 7: Polish & Cross-Cutting Concerns

- [X] T031 [P] Update `.github/docs/release.md`, `docs/contributing.md`, and `.agents/skills/bump-release/SKILL.md` for preparation, review, preview, and recovery. Record the repository setting changes and their rollout order.
- [X] T032 [P] Retire the obsolete release-note path in `.github/changelog.sh` and remove the obsolete generator `.github/generate_release.py` and post-merge workflow `.github/workflows/pull-request-rn-labeler.yml`. Keep categories in `.github/release.yml` and triage as the label writer. Remove obsolete tag-driven release entry points from `.github/workflows/release.yml` and `.github/workflows/documentation.yml` if any remain after T020–T026.
- [ ] T033 Rehearse the release in staging using `specs/002-commitizen-github-releases/quickstart.md`, the existing `Makefile` quality gate, and workflow lint. Confirm that required checks, squash settings, tag protection, immutable releases, and explicit Pages deployment work together.
- [ ] T034 Execute the repository settings cutover once the new workflows and check names are available, following `.github/docs/release.md`. Confirm bot PR creation, squash title/body and strict required checks, immutable tags and releases, PyPI Trusted Publishing, the Pages source, and historical and development docs URLs. Preview the initial range after `v0.16.0`. Production publication starts with the maintainer's release PR merge.

## Dependencies & Execution Order

### Phase and story dependencies

```mermaid
flowchart LR
    Setup --> Foundation
    Foundation --> US1["US1 · Version proposal"]
    Foundation --> US2["US2 · Notes"]
    US1 --> US2
    US2 --> US3["US3 · Publication"]
    US3 --> US4["US4 · Recovery"]
    US4 --> Rollout
```

- **US1** uses the version, CI, and changelog conventions defined in T002–T004.
- **US2** can begin drafting its fields and renderer after the foundation. Its workflow integration uses the PR and checkpoint created by US1.
- **US3** consumes the version and extracted notes from US1–US2. Dockerfile, manifest, and Pages changes can start after the foundation. The merge gate uses the completed version and proposal rules and the source checks. The first publication uses both completed stories.
- **US4** shares the US3 publication jobs and artifact comparisons. Complete the recovery integration before a production cutover.
- **Rollout** follows T033. Enable required checks after their status names are available, and coordinate the Pages source change with the explicit deploy workflow.

### Parallel execution examples

| Story | Parallel work | Join point |
| --- | --- | --- |
| US1 | Shared CI and workflow setup can proceed independently from the release helper. T005–T007 are serialized in that helper. | T009 combines their outputs after T008. |
| US2 | T011 edits the contributor-facing template while T012 implements the renderer against the same fields. | Complete the field checks in T013 and integrate rendering in T015. |
| US3 | T017, T018, and T020 touch Dockerfiles, the manifest, and Pages respectively. T019 follows the version and note work. T023–T024 share one helper and are serialized. | T021 assembles the retained build. T025 connects publication. |
| US4 | T028 implements reporting while T029 implements supersession in the release helper after recovery wiring. | T030 verifies both paths after T027. |

## Implementation Strategy

1. **MVP**: Demonstrate US1 in staging. From `v0.16.0`, show a preview and a single editable release PR with matching metadata. Validate the no-increment and stale-proposal cases.
2. **Review complete**: Add US2 and validate the full changelog and refresh behavior using the sample range.
3. **Publication and recovery**: Add US3 and US4, then run the staging quickstart. This is the first increment ready for production cutover.

## Validation status

Local verification covers the application suite, release rules and recovery
provenance tests, the existing published history in read-only preview, MkDocs
strict build, and local OCI builds for both architectures. T033 remains open
for the complete rehearsal across isolated GitHub Actions, registry, and Pages
destinations. T034 remains open for the repository settings cutover.
