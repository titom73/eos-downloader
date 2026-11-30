---
description: "Tasks for direct QCOW2 provisioning in EVE-NG"
---

# Tasks: EVE-NG QCOW2 Provisioning

**Input**: Design documents from `specs/002-eve-ng-qcow2-provisioning/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`

**Tests**: Tests are included because the user explicitly requested coverage for issue #252.

**Organization**: Tasks are grouped by user story to keep the new QCOW2 behavior and VMDK compatibility independently verifiable.

## Phase 1: Setup

No project initialization or dependency changes are required.

## Phase 2: Foundational

No shared infrastructure changes are required; the existing downloader, tests, and documentation structure are sufficient.

## Phase 3: User Story 1 - Provision a QCOW2 vEOS image in EVE-NG (Priority: P1) 🎯 MVP

**Goal**: Install a pre-converted QCOW2 image as `hda.qcow2` without requiring an image conversion utility, while retaining its source and respecting dry-run behavior.

**Independent Test**: Unit tests demonstrate byte-for-byte copying, source retention, permission repair, no converter lookup, no file operation in dry-run mode, and safe handling of copy errors and `--noztp`.

### Tests for User Story 1

- [x] T001 [US1] Add a provisioning test in `tests/unit/logics/test_download.py` verifying a QCOW2 source is copied to `hda.qcow2` with identical bytes, remains present, does not look up or invoke an image converter, and reaches permission repair after the copy.
- [x] T002 [US1] Add dry-run and copy-failure tests in `tests/unit/logics/test_download.py` verifying QCOW2 provisioning neither copies nor converts in dry-run mode and a failed copy prevents permission repair.
- [x] T003 [US1] Add a `--noztp` QCOW2 test in `tests/unit/logics/test_download.py` verifying the transformed filename retains the direct-copy behavior.

### Implementation for User Story 1

- [x] T004 [US1] Update `eos_downloader/logics/download.py` to copy pre-converted QCOW2 sources to `hda.qcow2`, preserve the source, and report the copy action in dry-run mode.

**Checkpoint**: User Story 1 is independently testable with a QCOW2 source and no image conversion utility.

## Phase 4: User Story 2 - Preserve VMDK provisioning (Priority: P2)

**Goal**: Keep the established VMDK conversion workflow unchanged.

**Independent Test**: The provisioning test confirms VMDK input still uses the existing conversion arguments and destination, including in dry-run mode.

### Tests for User Story 2

- [x] T005 [US2] Strengthen VMDK provisioning tests in `tests/unit/logics/test_download.py` to verify the existing VMDK-to-QCOW2 command and `hda.qcow2` destination, plus no conversion during dry-run.

**Checkpoint**: User Stories 1 and 2 are independently covered.

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Document the behavior, validate the repository, review the change, and prepare the requested pull request.

- [x] T006 [P] Update `docs/usage/eos.md` with the combined QCOW2 and EVE-NG command and the resulting boot-disk behavior.
- [x] T007 [P] Update the matching EVE-NG/QCOW2 example in `README.md`.
- [x] T008 [P] Update the matching EVE-NG/QCOW2 example in `docs/README.md`.
- [x] T009 Run the targeted and repository checks listed in `specs/002-eve-ng-qcow2-provisioning/quickstart.md`.
- [x] T010 Review the pinned change using `review-code` and save its report to `review-reports/issue-252-eve-ng-qcow2-provisioning.md`.
- [ ] T011 Commit the change with GitButler and open a ready-for-review PR to `main`, referencing `#252` and applying `kind:fix` according to `.github/docs/PR_LABELING.md`.

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No tasks; project setup is unchanged.
- **Foundational (Phase 2)**: No tasks; no shared prerequisite is needed.
- **User Stories (Phases 3-4)**: Start directly; implement and verify the P1 story before completing the P2 compatibility assertion.
- **Polish (Phase 5)**: Documentation, validation, and review follow the implementation; PR creation is last.

### User Story Dependencies

- **User Story 1 (P1)**: No dependency on another user story.
- **User Story 2 (P2)**: Compatibility verification for the same provisioning entry point follows the P1 changes.

### Within Each User Story

- Write T001-T003 first and confirm they fail for the current QCOW2 behavior before changing `eos_downloader/logics/download.py`.
- Keep the VMDK assertion in the shared test file and verify it after the implementation.
- Run automated checks after the implementation and documentation are complete.

### Parallel Opportunities

- T006, T007, and T008 can be worked on in parallel because they update separate documentation files.
- The tests and implementation share one code path and should be completed in the listed test-first order.

## Implementation Strategy

### MVP First

1. Add and run T001-T003 to demonstrate the QCOW2 failure and edge cases.
2. Complete T004 and verify User Story 1 independently.
3. Complete T005 to confirm VMDK compatibility.
4. Finish documentation, validation, review, and the PR.

### Incremental Delivery

1. Complete the P1 QCOW2 copy behavior and its tests.
2. Verify the P2 VMDK conversion path remains intact.
3. Update documentation and run the repository quality checks.
4. Review the pinned branch and open the PR without merging.

## Notes

- [P] marks tasks in separate files that can run independently.
- [US1] and [US2] map directly to the user stories in `spec.md`.
- Tests are scheduled before implementation as requested.
