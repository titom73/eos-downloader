# Research: Output-directory checksum failure

## Preserve the destination in manager metadata

**Decision**: Store `str(full_path)` in `SoftManager.file` after validating the URL
and filename, using the existing destination calculation.

**Rationale**: `downloads()` currently records basenames but transfers/checks cache
at `Path(file_path) / filename`; `checksum()` opens the recorded values directly
([download.py](../../eos_downloader/logics/download.py), `SoftManager.downloads`
and `SoftManager.checksum`, baseline lines 242–275 and 447–478).

**Alternatives considered**: Adding an output argument to checksum would change
its public interface and every caller. Changing the working directory would add
global side effects. Resolving absolute paths is unnecessary for the existing
synchronous flow and would change relative-path representation.

## Cover the shared flow

**Decision**: Exercise downloads followed by actual SHA-512/MD5 verification and
the CLI `download_files` helper using local fixtures, mocking only transport.

**Rationale**: The helper performs downloads then checksum and CVP selects MD5
([utils.py](../../eos_downloader/cli/get/utils.py), `download_files`, baseline
lines 199–202; [commands.py](../../eos_downloader/cli/get/commands.py), `cvp`,
baseline lines 345–353). Existing checksum tests set full paths manually and miss
this sequence ([test_download.py](../../tests/unit/logics/test_download.py),
`TestChecksumSha512`, baseline line 687).

**Alternatives considered**: A real Arista download needs credentials and large
files; mocking checksum would hide the defect. Neither is required.

## Match the CVP catalogue contract

**Decision**: Normalize the CVP `md5` download role to the existing `md5sum`
manager key, retaining `.md5` filenames and both verification names.

**Rationale**: `CvpXmlObject.supported_role_types` contains `md5`, whereas
`SoftManager.checksum()` reads `self.file["md5sum"]` for either MD5 name. A mock
catalogue using `md5sum` hides that mismatch. Regression fixtures must construct
real EOS/CVP catalogue objects from a tiny local XML catalogue and stub only
signed-URL retrieval and file transfers.

## Keep cache policy unchanged

**Decision**: Preserve force, dry-run, incorrect-checksum errors, and missing-file
errors. No automatic deletion or retries.

**Rationale**: These boundaries were accepted during the interview. Existing
checksum mismatch raises ValueError; the CLI helper turns it into exit code 1
([download.py](../../eos_downloader/logics/download.py), `checksum`;
[utils.py](../../eos_downloader/cli/get/utils.py), `download_files`).

## Independent targeted PR

**Decision**: Implement on a dedicated branch, without changing GUI work.

**Rationale**: [#251](https://github.com/titom73/eos-downloader/issues/251) is open
and independent. [PR #185](https://github.com/titom73/eos-downloader/pull/185)
contains a similar path correction within a larger unmerged GUI change. Both
were inspected with gh; the user approved a separate focused fix.
