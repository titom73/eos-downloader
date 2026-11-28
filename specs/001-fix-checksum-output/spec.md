# Feature Specification: Verify checksums in the output directory

**Feature Branch**: `fix/codex-251-checksum-output`
**Created**: 2026-11-28
**Status**: Accepted for implementation
**Input**: Fix [issue #251](https://github.com/titom73/eos-downloader/issues/251).
The user approved the scope during the grilling interview and confirmed resuming
this existing specification and its dedicated branch.

## User Scenarios & Testing

### User Story 1 - Download and verify in a selected directory (Priority: P1)

As an EOS or CVP user, I can download and verify a package in a chosen directory
without changing my working directory.

**Why this priority**: Selecting an output directory currently makes valid downloads
fail with a missing-checksum-file error.

**Independent Test**: Download small fixture packages and checksums through simulated
transport, then perform real verification while outside the output directory.

**Acceptance Scenarios**:

1. **Given** a relative output such as `eos/4.36/`, **When** an EOS package and
   SHA-512 checksum are downloaded, **Then** verification uses that directory.
2. **Given** an absolute output containing spaces, **When** a CVP package and MD5
   checksum are downloaded, **Then** verification uses that directory.
3. **Given** the default output `.`, **When** either product is downloaded,
   **Then** download and verification continue to succeed.

### User Story 2 - Reuse and verify the selected directory's cache (Priority: P1)

As a user repeating a download, I can reuse cached files in the selected output
while still detecting a corrupt package there.

**Why this priority**: The issue's reproduction uses cached files; integrity must
remain enforced when the cache is reused.

**Independent Test**: Prepopulate the selected directory with a package/checksum
pair and observe verification without transfers. Corrupt the package and observe
the existing verification failure.

**Acceptance Scenarios**:

1. **Given** both files cached in a relative or absolute output, **When** the
   download is repeated, **Then** no file is downloaded and the pair is verified.
2. **Given** only one file cached, **When** the download runs, **Then** only the
   missing file is transferred and verification uses the pair in the output.
3. **Given** a corrupt cached package, **When** verification runs, **Then** the
   existing checksum failure occurs without deletion or automatic repair, even
   when valid same-named files exist in the working directory.

### Edge Cases

- Relative paths with trailing slash, absolute paths containing spaces, and `.`.
- Only the image or only the checksum is cached.
- `--force` replaces cached files and verifies the replacements.
- `--dry-run` requires no downloaded files and performs no transfer or verification.
- Files in the working directory must not influence another directory's verification.

## Requirements

### Functional Requirements

- **FR-001**: Verification MUST read package and checksum from the selected output
  for relative paths, absolute paths, and `.`.
- **FR-002**: This MUST apply to EOS SHA-512 and CVP MD5, including consumers of
  the shared download flow before Docker import.
- **FR-003**: New, fully cached, and partially cached downloads MUST use the same
  selected directory for verification.
- **FR-004**: Incorrect checksums MUST retain the existing failure behavior;
  this change MUST NOT add automatic repair or deletion of corrupt cached files.
- **FR-005**: Existing options, filenames, force, and dry-run behavior MUST remain
  compatible.
- **FR-006**: Regression tests MUST cover both products without real credentials
  or remote downloads and reproduce the original failure before the fix.
- **FR-007**: Documentation MUST explain where verification reads files and how
  users can deliberately retry after a checksum failure.
- **FR-008**: CVP verification MUST accept the real catalogue's `md5` checksum
  role with the existing `md5sum` and `md5` verification names.
- **FR-009**: Successful verification MUST retain the package and checksum so
  later runs can reuse both files.

### Key Entities

- **Download directory**: User-selected location for the package and checksum.
- **Package/checksum pair**: Package bytes and their expected digest, local to
  that directory; SHA-512 for EOS, MD5 for CVP.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Valid pairs pass for both products across relative, absolute, and
  default output directories for new and cached files.
- **SC-002**: Fully cached runs make zero transfers; partially cached runs
  transfer only the missing file unless force was requested.
- **SC-003**: Every tested corrupt cached pair is rejected, including when the
  working directory holds a valid independent pair with the same filenames.
- **SC-004**: Dry runs create zero downloaded files and need no checksum files.

## Assumptions

- The user's interview answers settle the scope and authorize a dedicated PR.
- This change continues the existing accepted Spec Kit artifacts.
- Existing algorithms, formats, and genuinely missing-file errors are preserved.
- The GUI work in [PR #185](https://github.com/titom73/eos-downloader/pull/185)
  is independent and will not be modified by this change.
- Real downloads require an entitled Arista account; automated acceptance uses
  small fixtures and simulated transport.
