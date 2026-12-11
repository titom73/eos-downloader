# Implementation Plan: EVE-NG QCOW2 Provisioning

**Branch**: `fix/eve-ng-qcow2-provisioning` | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/002-eve-ng-qcow2-provisioning/spec.md`

## Summary

Update EVE-NG provisioning to select the setup action from the downloaded image extension. Copy an already-QCOW2 image to `hda.qcow2` while retaining its source; keep the current VMDK conversion path and permission-repair step. Cover the behavior and dry-run path with unit tests. Update the EOS usage guide and both landing-page examples. Categorize the pull request with `kind:fix` so GitHub-generated release notes include the correction.

## Technical Context

**Language/Version**: Python >=3.10 (project metadata)

**Primary Dependencies**: Existing Python standard library; use `shutil.copy2` for the QCOW2 file copy. No new runtime dependency.

**Storage**: Local image files under the EVE-NG QEMU VM directory.

**Testing**: pytest via `uv run`; repository quality gate is `make check` (flake8, pylint, mypy and tests). Documentation validation is `make docs-build`.

**Target Platform**: EVE-NG server running Linux; automated unit tests use mocks and temporary files.

**Project Type**: Existing Python CLI.

**Performance Goals**: Avoid the extra conversion pass for pre-converted QCOW2 images; copy time is bounded by the source file size and local storage throughput.

**Constraints**: Keep the QCOW2 source file; do not require an image conversion utility for QCOW2; retain current VMDK conversion and permission repair; dry-run must not copy or convert; no CLI or dependency changes.

**Scale/Scope**: One selected image per provisioning invocation, plus the corresponding documentation examples.

## Constitution Check

The copied SpecKit constitution file contains only the unfilled starter template; it defines no ratified project principles. Apply the repository and user constraints for this change:

- Use the dedicated typed fix branch and keep work isolated in its GitButler worktree.
- Use Speckit artifacts before implementation, as explicitly requested for this change.
- Add tests for the new QCOW2 behavior and preserve existing VMDK coverage.
- Document the behavior in the usage guide and both landing pages.
- Do not merge the resulting pull request.

**Gate**: Pass. The change adds no dependency, persistent data, or public CLI option.

## Project Structure

### Documentation (this feature)

```text
specs/002-eve-ng-qcow2-provisioning/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

No `contracts/` directory is needed because the CLI surface and programmatic interfaces do not change.

### Source Code (repository root)

```text
eos_downloader/
└── logics/
    ├── download.py                    # Select copy versus existing conversion in provision_eve
    └── download_support.py            # Existing VMDK conversion helper, unchanged

tests/
└── unit/
    └── logics/
        └── test_download.py           # QCOW2 copy, VMDK compatibility, and dry-run tests

docs/
└── usage/
    └── eos.md                         # Canonical usage guide

README.md                              # GitHub landing-page example
docs/README.md                         # MkDocs landing-page example
```

**Structure Decision**: Extend the existing `SoftManager.provision_eve` flow and its unit tests. Keep the converter helper unchanged, and make the documentation edits at the three existing usage locations.

## Phase 0: Research

Completed in [research.md](research.md). The issue and user decision settle the implementation choice: direct file copy for QCOW2, existing conversion for VMDK. No unresolved technical questions require additional research.

## Phase 1: Design

- **File selection**: Inspect the downloaded image extension after download; preserve any `--noztp` filename transformation.
- **QCOW2**: Copy source to `hda.qcow2`; skip conversion-tool lookup; leave the source in place.
- **VMDK**: Retain existing converter lookup and invocation.
- **Dry-run**: Log the selected operation without copying or converting.
- **Permissions**: Continue permission repair after successful setup.
- **Validation**: Unit-test the QCOW2 path using a temporary directory and mocked external interactions, and retain a VMDK regression assertion.
- **Documentation/release notes**: Update `docs/usage/eos.md`, `README.md`, and `docs/README.md`; apply the `kind:fix` PR label.

## Complexity Tracking

No constitution violations or additional complexity to justify.
