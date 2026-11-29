# Data Model: Stable GitHub Releases with Commitizen

## Release proposal

- **Identity**: One open release PR from the reserved release branch.
- **Fields**: Last published stable tag, prepared-through main commit, proposed version, and changelog heading.
- **Relationships**: Covers commits reachable from the preparation commit and newer than the previous stable tag. Contains one ordered set of release notes.
- **Validation**: Stable SemVer, newer eligible version, synchronized metadata, preparation commit equal to the base for the merge. PR updates keep the maintainer's edits or stop with a conflict.

## Release note

- **Identity**: Merged PR number and link.
- **Fields**: Category, English summary, and migration guidance when breaking.
- **Validation**: Each included PR appears once. Breaking entries have migration guidance and take precedence over other categories. An excluded PR produces no note. The changelog section approved in the release PR is the published text.

## Release

- **Identity**: Stable tag and the exact Git commit it resolves to.
- **Fields**: Release proposal, GitHub Release ID and state, versioned artifact manifest, per-destination status.
- **States**: Proposed → merged → validated and built → tagged and draft → published. A publication failure leaves the version in draft as incomplete. A failure before a tag can be retried by approved squash SHA. A matching retry resumes delivery. A conflict can be superseded by a reviewed higher version. The previous tag and draft remain, and that release stops advancing once superseded.
- **Validation**: Only one release per tag. The tag source commit and expected artifacts are fixed for all subsequent attempts. The published state requires successful versioned delivery, discovery aliases and documentation deployment.

## Release artifact manifest

| Entry | Identity to retain | Destinations |
| --- | --- | --- |
| Wheel and source distribution | Filename, size and SHA-256 | PyPI and GitHub Release |
| Checksum file | SHA-256 and subject filenames | GitHub Release |
| Standard and dind image archives | Selected OCI index digest and expected AMD64/ARM64 manifests per variant | Docker Hub and GHCR |
| Versioned documentation | Version path, source commit and digest of the rendered version tree | GitHub Pages |

The retained build bundle is keyed by version and source commit. The draft's assets and run artifacts allow recovery. A registry entry with matching identity is already complete. If verified inputs cannot be recovered, maintainers prepare a higher version. Mutable aliases advance during finalization after the versioned outputs for that destination exist. An older or superseded release cannot move them backwards.
