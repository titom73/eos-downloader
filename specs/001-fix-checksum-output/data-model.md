# Data Model: Download verification paths

No new persistent model or schema is introduced.

## Existing entities

- **DownloadDirectory.path**: Existing user-supplied string, relative or absolute;
  `.` remains the default. No new restrictions.
- **PackageChecksumPair.image_path**: Existing package filename joined to the
  selected directory, recorded as a string in `SoftManager.file["name"]`.
- **PackageChecksumPair.checksum_path**: Existing checksum filename joined to the
  same directory, recorded under `sha512sum` or `md5sum`. The CVP catalogue's
  `md5` role uses the existing `md5sum` metadata key; its `.md5` filename is kept.

The recorded values are paths usable directly by checksum(), not necessarily
absolute paths. Before a download the manager's entries remain None. During a
successful downloads() call each selected entry becomes the existing destination
path, whether the file is reused, transferred, or only reported in a dry run.
There are no new constrained fields or data validation rules.
