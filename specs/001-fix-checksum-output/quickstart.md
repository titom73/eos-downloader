# Validation: Output-directory checksums

## Prerequisites

Python >=3.10 and uv, on this feature branch. Automated checks need no Arista
credentials, network downloads, or Docker daemon.

```bash
uv sync --frozen --all-extras
uv run pytest --no-cov tests/unit/logics/test_checksum_output.py tests/unit/cli/test_checksum_output.py
make check
uv run black --check eos_downloader/logics/download.py tests/unit/logics/test_checksum_output.py tests/unit/cli/test_checksum_output.py
make docs-build
```

Expected: valid pairs verify in the selected directory, cache transfers match
what is missing, corrupt output files fail even with valid working-directory
decoys, dry runs create no downloads, and all repository quality checks pass.
See [contracts](contracts/download-verification.md) for interface guarantees.

## Optional real-account reproduction

With an entitled Arista token already configured, from outside the output:

```bash
ardl --debug get eos --version 4.36.2F --format cEOS --output eos/4.36/
ardl --debug get eos --version 4.36.2F --format cEOS --output eos/4.36/
```

Expected: first run downloads and verifies in `eos/4.36/`; second run reuses and
verifies that pair. No checksum lookup in the working directory. Automated
verification substitutes small local packages for this potentially large download.
