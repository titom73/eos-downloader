---
name: eos-downloader
description: Use the ardl CLI to discover and download Arista EOS, vEOS and cEOS images, import cEOS into local Docker, and prepare images for a containerlab topology. Use for Arista image downloads and cEOS lab image preparation.
license: Apache-2.0
---

# eos-downloader

Prepare the requested software images with the installed `ardl` CLI. This skill
covers image preparation; device upgrades and lab deployment are separate tasks.
It requires Arista download access and network connectivity, plus Docker for
local image imports.

## Choose the image

Check `ardl --version`. These recipes were checked against CLI 0.16.0; use the
installed command's `--help` to resolve version differences.

Reuse the user's configured `ARISTA_TOKEN` or TOML configuration. Option priority
is CLI flags, environment variables, TOML, then defaults. Keep token values out
of commands and reports. Use explicit CLI options for agent execution; the
interactive wizard requires a TTY.

Clarify the target environment and version policy when missing. Always select
an explicit format from the installed mapping:

```bash
ardl info mapping --package eos --format json
```

| Target | Format |
| --- | --- |
| EOS 64-bit SWI | `64` |
| vEOS 64-bit lab, VMware VMDK | `vEOS64-lab` |
| vEOS 64-bit lab, KVM QCOW2 | `vEOS64-lab-qcow2` |
| cEOS lab, x86 | `cEOS` or `cEOS64`, according to the requested flavor |
| cEOS lab, ARM64 | `cEOSarm` |

Availability depends on the release. Format names are case-sensitive.

## Select and download a version

Replace uppercase placeholders in these recipes with the user's values or
catalogue results. Use an explicitly requested version directly. To list or
resolve available releases, choose the appropriate discovery command:

```bash
ardl info versions --package eos --branch BRANCH --release-type M --format json
ardl info latest --package eos --branch BRANCH --release-type M --format json
```

`M` selects maintenance releases; `F` selects feature releases. Validate the
result before using it: an empty catalogue or a missing version is unresolved.
The highest available version is not a hardware compatibility recommendation.

Download the selected version and format:

```bash
ardl get eos --format FORMAT --version VERSION --output OUTPUT
```

Use one version-selection mode. When using `--version`, account for inherited
`--branch` or `--latest` configuration, which can trigger a different selection.
For a cEOS import, add `--import-docker --docker-name IMAGE_NAME`; the image tag
defaults to the version. Use `--docker-tag TAG` when a different tag is requested.

## Prepare containerlab images

Read the supplied topology to identify its cEOS versions, image names and target
architecture. The CLI handles nodes explicitly marked `kind: ceos`, reading
their image from the node or `topology.kinds.ceos.image`.

```bash
ardl get eos --clab TOPOLOGY --format CEOS_FORMAT \
  --docker-name IMAGE_NAME --output OUTPUT
```

Choose `CEOS_FORMAT` from the cEOS formats above. This command deduplicates
versions and imports them automatically. Match `IMAGE_NAME` to the topology's
image references: the CLI applies one image name and format to the whole batch.
Use separate per-version imports if different image names are needed. Keep the
default version tags for a multi-version batch.

`--clab` is exclusive with `--version`, `--latest` and `--branch`. A Docker import
creates a local image; pushing to a registry or deploying the topology requires
a separate user request.

## Check and report the result

- Inspect download, checksum and import messages, then check that expected files
  exist and are non-empty. A zero exit status alone is insufficient when the
  command reports failures or no matching versions.
- Inspect each requested Docker reference and its architecture, for example:

  ```bash
  docker image inspect IMAGE_NAME:VERSION \
    --format '{{.RepoTags}} {{.Os}}/{{.Architecture}}'
  ```

- Cache reuse checks existence. If integrity of a reused file matters, compare
  it with the published checksum or replace it with a fresh download. `--force`
  bypasses both file and Docker image caches.
- `--dry-run` previews operations but still requires Arista access and catalogue
  queries. `--no-progress` suppresses the download progress display in CI.
- Report the resolved version, format, file paths or local image references,
  cache reuse, and any failures or unavailable images.

For other workflows, consult the [project documentation](https://titom73.github.io/eos-downloader/)
and the installed CLI help.
