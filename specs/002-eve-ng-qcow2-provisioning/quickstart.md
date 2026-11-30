# Quickstart: Validate EVE-NG QCOW2 Provisioning

## Local automated validation

Run the EVE-NG provisioning unit tests:

```bash
uv run pytest tests/unit/logics/test_download.py -k provision_eve
```

Expected result: QCOW2 input is copied to `hda.qcow2` without invoking an image converter; VMDK input retains the existing conversion path; dry-run performs neither operation.

Run the complete test suite and project quality gate:

```bash
uv run pytest
make check
make docs-build
```

## Optional live smoke test

Prerequisites: an EVE-NG server, valid Arista credentials, and an available vEOS QCOW2 image.

```bash
ardl get eos --version 4.37.0F --format vEOS64-lab-qcow2 --eve-ng
```

Expected result: the EVE-NG VM directory contains `hda.qcow2` with the downloaded image contents, and the original downloaded image remains available. This live command changes an EVE-NG server and is not part of local automated validation.
