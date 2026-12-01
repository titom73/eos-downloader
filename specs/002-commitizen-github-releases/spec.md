# Feature Specification: Stable GitHub Releases with Commitizen

**Feature Branch**: `feat/commitizen-github-releases`  
**Created**: 2026-11-29  
**Status**: Draft  
**Input**: Adopt Commitizen for version selection and publish reviewed release notes in GitHub Releases. Preserve the project's current distribution channels.

## User Scenarios & Testing

### User Story 1 - Choose and review the next stable version (Priority: P1)

As a maintainer, I can request a release when I am ready and review the proposed version before approving publication.

**Why this priority**: The version tells users whether to expect a fix, a feature, or a compatibility change.

**Independent Test**: Prepare a release from a known stable version and representative sets of merged changes. Inspect the proposed version and verify that preparation creates no public release.

**Acceptance Scenarios**:

1. **Given** `v0.16.0` and only fixes plus maintenance changes, **When** I prepare a release, **Then** the proposal is `v0.16.1` and the package and lockfile agree on the new version.
2. **Given** `v0.16.0` and at least one feature or breaking change, **When** I prepare a release, **Then** the proposal is `v0.17.0`, even if fixes are also present.
3. **Given** only changes that do not warrant a release, **When** I request preparation, **Then** I get a clear explanation and no release PR or tag is created.
4. **Given** a release PR is open and the changes it covers are out of date, **When** I try to merge it, **Then** I must refresh and review the proposal against the current changes before it can publish.

### User Story 2 - Review notes users can act on (Priority: P1)

As a maintainer, I can edit release notes generated from merged PRs. As a user, I can see what changed and what I need to do when upgrading.

**Why this priority**: A useful release explains the impact on users and gives them a clear upgrade path.

**Independent Test**: Prepare notes for a history containing a feature, a fix, documentation, a breaking change and an excluded maintenance PR. Edit the proposed entry and inspect its preview.

**Acceptance Scenarios**:

1. **Given** merged PRs in the release range, **When** the maintainer prepares a release, **Then** the English changelog groups their user-facing summaries by the existing release categories, links back to each included PR and omits excluded changes.
2. **Given** a PR marked as breaking with no migration guidance, **When** it is checked for merge, **Then** it fails validation with a message explaining what to add.
3. **Given** a maintainer edits the changelog entry in the release PR, **When** the release is published, **Then** the GitHub Release displays the approved entry with those edits.

### User Story 3 - Find and verify the complete published release (Priority: P1)

As a user, I can find the package, container images, documentation and notes for the same stable version.

**Why this priority**: Users install eos-downloader through different channels and need each channel to identify the same release.

**Independent Test**: Use an approved sample release in a staging setup and verify the version, notes, downloadable files and their checksums across the configured destinations.

**Acceptance Scenarios**:

1. **Given** a release PR has been reviewed, passed its required checks and merged, **When** publication succeeds, **Then** PyPI, both container registries, versioned documentation and a published GitHub Release all expose the approved version.
2. **Given** a published GitHub Release, **When** I download the wheel, source distribution and SHA-256 checksums, **Then** the checksums validate the files and the Python distributions match the ones published to PyPI.

### User Story 4 - Recover from a partial publication (Priority: P2)

As a maintainer, I can see which destinations succeeded and resume publication using the original release artifacts.

**Why this priority**: Registries can fail independently. Resuming safely avoids changing what users already downloaded.

**Independent Test**: Simulate a destination failure after another destination succeeds. Resume once with matching artifacts and once with a conflicting artifact.

**Acceptance Scenarios**:

1. **Given** PyPI has accepted the approved files and a container publication fails, **When** I retry the same release, **Then** the system verifies the files already on PyPI, completes the missing destinations and publishes the GitHub Release after all destinations succeed.
2. **Given** an existing tag points at a different commit or an existing versioned artifact differs from the expected artifact, **When** I try to resume, **Then** publication stops, names the conflict and preserves the existing tag and artifact.

3. **Given** the publication fails before the tag is created, **When** I resume using the approved squash commit, **Then** the workflow reuses the retained build if available or builds that exact commit before creating the tag.

### Edge Cases

- A breaking change outranks all other changes in the same release. During the agreed `0.x` policy it still selects a minor increment.
- Repeated preparation and concurrent requests result in at most one open release PR. Refreshing a proposal preserves editorial changes or surfaces a conflict for the maintainer to resolve.
- Older PRs from the initial migration range may lack a release-note field. The maintainer receives a linked title for those entries and can rewrite it during review.
- A tag can exist while its GitHub Release is still a draft. A retry targets that release. An unrecoverable candidate requires a reviewed replacement version that is greater than the reserved version. Once that replacement merges, the superseded candidate cannot advance any publication destination.
- A completed release can be checked again without duplicating the GitHub Release or replacing its versioned artifacts.

## Requirements

### Functional Requirements

- **FR-001**: A maintainer MUST be able to start preparation on demand. Preparation MUST present the version and notes in a single editable release PR for human review.
- **FR-002**: Commitizen MUST select the next stable SemVer version from the Conventional Commits merged since the last published stable release, using the highest applicable increment. `fix`, `perf` and `refactor` select patch and `feat` selects minor. A breaking marker selects minor below `1.0.0` under the agreed policy and major once that policy is explicitly lifted. A range without any of those signals selects no release.
- **FR-003**: The project version and dependency lockfile MUST agree with the proposed version. The release MUST use the stable tag format `vX.Y.Z`. Releasing `1.0.0` MUST require an explicit maintainer decision.
- **FR-004**: A contributing PR MUST have a valid Conventional Commit title. Squash merge MUST preserve the title type and any breaking marker in the resulting commit. A user-facing PR MUST provide an English summary. A breaking PR MUST provide migration guidance.
- **FR-005**: The preparation workflow MUST generate an English changelog entry from merged PRs in the release range and group them under the repository's existing release categories. Each included change MUST link to its PR. Maintainers MUST be able to edit the entry before approval.
- **FR-006**: Publication MUST use the exact commit from a merged release PR that passed its required checks. The release PR MUST be current with the base that supplied the proposed version and release range at merge time.
- **FR-007**: Each published version MUST include the Python package on PyPI, standard and Docker-in-Docker images for AMD64 and ARM64 on Docker Hub and GHCR, versioned documentation, and a published GitHub Release.
- **FR-008**: The GitHub Release MUST use the approved changelog entry as its notes and attach the same wheel and source distribution published to PyPI, with a SHA-256 checksum file. It MUST remain in draft until the other release destinations succeed.
- **FR-009**: Publication MUST report progress by destination and MUST support retrying the same release from its original artifacts. Retries MUST verify identity of artifacts already published and continue with the missing ones.
- **FR-010**: The process MUST preserve existing version tags and published versioned artifacts. A mismatch MUST halt the retry and identify the conflict. A replacement MUST be approved as a new, higher version.
- **FR-011**: Migration MUST use the published `v0.16.0` release as its initial baseline and preserve the previous release history.

### Key Entities

- **Stable release** — a version, its immutable source tag, the reviewed notes and the status of each distribution destination.
- **Release PR** — the proposed version, the range of included changes and the maintainer-edited changelog entry.
- **Release note** — a categorized English summary with a link to its merged PR and, for breaking changes, migration guidance.
- **Versioned artifact** — a package, container variant or documentation build associated with the release, with an identity that can be verified on retry.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Maintainers get the expected result in all five version-selection cases — patch, minor, breaking on `0.x`, explicitly approved major transition, and no release.
- **SC-002**: Every included change in a prepared release can be traced to its PR, and all breaking changes have migration guidance before the release is published.
- **SC-003**: For each successful release, one published release page shows the approved notes and three downloadable files — the wheel, source distribution and checksum file. The approved version is available at all five destinations.
- **SC-004**: In a simulated partial publication, the same release completes after the missing destination recovers, with zero replacements of tags or previously published versioned artifacts. A conflicting artifact blocks completion and identifies the affected destination.

## Assumptions

- The initial scope covers stable releases only. Release candidates, beta versions and alpha versions are out of scope.
- Publication approval happens by merging the release PR after its required checks pass. GitHub may also require a maintainer to approve checks for the PR created by automation.
- A maintainer can opt internal changes out of public notes. For the initial release range, historical PRs can use their existing labels and titles as starting material for editorial review.
- The existing distribution destinations remain the targets. The specification treats discovery aliases such as `latest` and `stable` as pointers to a version rather than as versioned artifacts.
