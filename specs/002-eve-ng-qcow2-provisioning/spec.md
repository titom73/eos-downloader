# Feature Specification: EVE-NG provisioning for pre-converted QCOW2 images

**Feature Branch**: `fix/eve-ng-qcow2-provisioning`

**Created**: 2026-11-30

**Status**: Draft

**Input**: GitHub issue #252 — EVE-NG provisioning fails when the selected vEOS image is already QCOW2.

## User Scenarios & Testing

### User Story 1 - Provision a QCOW2 vEOS image in EVE-NG (Priority: P1)

As an operator using an EVE-NG server, I want to provision a vEOS image that is already in QCOW2 format so that I can install and boot it without an unnecessary image conversion.

**Why this priority**: The current flow rejects a supported vEOS QCOW2 image, preventing the requested provisioning workflow from completing.

**Independent Test**: Run the EVE-NG provisioning flow with a QCOW2 source image and verify that the EVE-NG boot disk is created with identical file contents while the downloaded source remains available.

**Acceptance Scenarios**:

1. **Given** an EVE-NG provisioning request with a downloaded QCOW2 vEOS image, **When** provisioning completes, **Then** the VM directory contains a boot disk named `hda.qcow2` whose contents match the downloaded image and the downloaded source remains present.
2. **Given** a QCOW2 image and no external image conversion utility installed, **When** EVE-NG provisioning runs, **Then** provisioning still completes and the boot disk is installed.
3. **Given** a QCOW2 EVE-NG request in dry-run mode, **When** provisioning runs, **Then** no boot disk is copied and the reported action describes a copy rather than a conversion.

### User Story 2 - Preserve VMDK provisioning (Priority: P2)

As an operator using a VMDK vEOS image, I want the existing EVE-NG conversion workflow to continue working so that this correction does not disrupt current deployments.

**Why this priority**: VMDK remains a supported input format and its established conversion behavior must remain compatible.

**Independent Test**: Run the EVE-NG provisioning flow with a VMDK source and verify that it still produces `hda.qcow2` through the existing conversion process.

**Acceptance Scenarios**:

1. **Given** an EVE-NG provisioning request with a VMDK vEOS image, **When** provisioning runs, **Then** the existing VMDK-to-QCOW2 conversion is used.
2. **Given** a VMDK EVE-NG request in dry-run mode, **When** provisioning runs, **Then** no conversion is performed and the reported action describes the existing conversion.

### Edge Cases

- A `--noztp` filename variant retains its QCOW2 extension and follows the direct-copy path.
- If copying a QCOW2 image fails, provisioning must fail and must not report successful completion or continue with permission repair.
- A missing image conversion utility does not block QCOW2 provisioning; VMDK behavior remains unchanged.

## Requirements

### Functional Requirements

- **FR-001**: The system MUST recognize an EVE-NG source image that is already in QCOW2 format.
- **FR-002**: The system MUST install a pre-converted QCOW2 image as `hda.qcow2` without re-encoding its contents.
- **FR-003**: The system MUST retain the downloaded source image after installing the EVE-NG boot disk.
- **FR-004**: QCOW2 provisioning MUST NOT require an external image conversion utility.
- **FR-005**: The system MUST continue converting VMDK source images into `hda.qcow2` using the current behavior.
- **FR-006**: Dry-run mode MUST report the format-appropriate action without copying or converting an image.
- **FR-007**: After installing either supported image format, the system MUST continue the existing EVE-NG permission-repair step.
- **FR-008**: User documentation MUST explain the QCOW2 EVE-NG command and resulting boot disk; the pull request MUST be categorized for generated fix release notes.

### Key Entities

- **Downloaded vEOS image**: The source file selected for EVE-NG provisioning; it remains available after setup.
- **EVE-NG boot disk**: The installed image named `hda.qcow2` in the VM directory.

## Success Criteria

### Measurable Outcomes

- **SC-001**: An operator can complete EVE-NG provisioning from a QCOW2 source without installing an image conversion utility, and the resulting `hda.qcow2` has the same contents as the source.
- **SC-002**: An operator can still provision a VMDK source through the existing conversion flow and receive an `hda.qcow2` boot disk.
- **SC-003**: The usage guide and both project landing pages show the combined QCOW2 and EVE-NG workflow, and the pull request is included in the generated fix release notes.

## Assumptions

- The selected image's filename extension accurately describes whether the downloaded image is QCOW2 or VMDK.
- The EVE-NG VM directory is writable during provisioning.
- The existing permission-repair step remains required after a successful image installation.
- The repository generates product release notes from pull request labels; no separate product changelog file is maintained.
