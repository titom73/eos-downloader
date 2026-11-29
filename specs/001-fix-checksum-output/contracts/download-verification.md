# Contract: Output-directory verification

## CLI

`ardl get eos --version VERSION --format FORMAT --output DIRECTORY` verifies
SHA-512 in DIRECTORY. `ardl get cvp --version VERSION --format FORMAT --output
DIRECTORY` verifies MD5 there. DIRECTORY can be relative or absolute; omission
keeps `.`. Shared callers, including containerlab and Docker preparation, use
the same behavior. There is no new flag or output format.

A fully cached valid pair needs no transfer. A partial cache downloads only the
missing file. `--force` downloads again; `--dry-run` does not read checksums or
write downloads. A mismatch retains the existing CLI error and exit code 1,
without deleting or automatically replacing cached files.
Successful verification retains both the package and its checksum for reuse.

## Library

`SoftManager.downloads(object_arista, file_path, ...) -> tuple[str, bool]` retains
its signature and returns the original directory string and full-cache flag.
`checksum(check_type) -> bool` retains its signature and exception behavior.
After downloads(), the manager's existing file metadata contains the same
image/checksum destination paths used for transfer and cache lookup. Checksum
must read those paths, regardless of same-named files in the current directory.
The CVP catalogue's `md5` role is stored under the manager's existing `md5sum`
key and can be verified with either `checksum("md5sum")` or `checksum("md5")`.

The package object's filename and hash_filename() remain basenames. Transport
items retain `(url, destination_path, display_filename)` so display names and
Docker import path construction are unchanged.
