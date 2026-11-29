# Tasks: Output-directory checksums

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md),
[data-model.md](data-model.md), and [contracts](contracts/download-verification.md).
**Tests**: Explicitly requested; write regressions and observe failure before the fix.

## Phase 1: Setup

- [x] T001 Create isolated branch/worktree and load local Spec Kit templates for specs/001-fix-checksum-output/spec.md.
- [x] T002 Install locked development and documentation extras from pyproject.toml using uv.

## Phase 2: Foundational

- [x] T003 Validate specs/001-fix-checksum-output/checklists/requirements.md and map all requirements to the plan and tasks below.

## Phase 3: User Story 1 - Download into selected output (P1)

**Goal**: Verify newly downloaded packages in relative, absolute, and default output.
**Independent Test**: Simulated transfer plus real hashing succeeds for both algorithms.

- [x] T004 [US1] Add failing fresh-download regressions for both algorithms and all path forms in tests/unit/logics/test_checksum_output.py (FR-001, FR-002, FR-006; SC-001).
- [x] T005 [US1] Record validated destinations in eos_downloader/logics/download.py, using data-model.md PackageChecksumPair.image_path and PackageChecksumPair.checksum_path; normalize the CVP md5 role to md5sum, retain DownloadDirectory.path and filename validation (FR-001, FR-002, FR-005, FR-008).
- [x] T006 [US1] Exercise the real manager through the EOS/CVP commands and CLI helper in tests/unit/cli/test_checksum_output.py for SHA-512 and MD5 and verify success/error behavior (FR-002, FR-006).

## Phase 4: User Story 2 - Verify output-local cache (P1)

**Goal**: Reuse cached files in the selected directory without weakening integrity.
**Independent Test**: Full/partial cache uses only necessary transfers; corrupt output is rejected.

- [x] T007 [US2] Extend tests/unit/logics/test_checksum_output.py with full/partial cache and force cases for both algorithms and path forms (FR-003, FR-005, FR-006; SC-001, SC-002).
- [x] T008 [US2] Add corrupt-cache tests with valid working-directory decoys, assert no deletion/repair, and cover dry-run in tests/unit/logics/test_checksum_output.py (FR-004, FR-005; SC-003, SC-004).
- [x] T009 [US2] Document output-local checksum verification and explicit force retry in docs/faq.md (FR-007).
- [x] T012 [US2] Use real catalogue objects and cover CVP md5/md5sum names, retained successful pairs, and genuinely missing image/checksum files in tests/unit/logics/test_checksum_output.py (FR-008, FR-009; SC-001).

## Phase 5: Polish and Cross-Cutting Verification

- [x] T010 Run targeted regressions, make check, formatting, Python 3.14 compatibility, and strict docs build per specs/001-fix-checksum-output/quickstart.md; record results there (FR-005, FR-006).
- [x] T011 Self-review implementation against specs/001-fix-checksum-output/spec.md and prepare focused PR documentation referencing #251 and the spec path. Publication and CI status are tracked in GitHub.

## Dependencies and Execution Order

Setup → foundational → failing regressions → destination fix → full verification
→ PR. T004, T007, and T008 can be prepared together before T005 because they
exercise the same defect. T006 can be written independently from the logic tests,
but run it after T005. Both stories share the correction; each has independent
acceptance tests. No deployment or merge is part of this change.

## Parallel Examples

US1: T006's CLI test file can be prepared independently of T004's logic test file.
US2: T009 documentation can be edited independently of T007/T008's test file.
T004/T007/T008 all touch one file and must be edited sequentially.

## Implementation Strategy

First reproduce the reported failure with real files and a transport stub. Make
the smallest bookkeeping correction. Then validate new/cache flows, corruption,
force, and dry-run for both products before the full quality checks and PR.
