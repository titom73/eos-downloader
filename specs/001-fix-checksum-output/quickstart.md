# Validation: Output-directory checksums

## Prerequisites

Python >=3.10 and uv, on this feature branch. Automated checks need no Arista
credentials, network downloads, or Docker daemon.

```bash
uv sync --frozen --all-extras
uv run pytest -o addopts= --no-cov -q tests/unit/logics/test_checksum_output.py tests/unit/cli/test_checksum_output.py
make check
uv run black --check eos_downloader/logics/download.py tests/unit/logics/test_checksum_output.py tests/unit/cli/test_checksum_output.py
make docs-build
```

Expected: valid pairs verify in the selected directory, cache transfers match
what is missing, corrupt output files fail even with valid working-directory
decoys, dry runs create no downloads, and all repository quality checks pass.
See [contracts](contracts/download-verification.md) for interface guarantees.

## Recorded results (2026-11-28)

| Check | Result |
| --- | --- |
| New regressions against the original `download.py` at `110063f` | 63 failed, 16 passed |
| New regressions with the correction, Python 3.13.14 | 79 passed |
| New regressions with the correction, Python 3.14.7 | 79 passed |
| `make check` | flake8, pylint, mypy and all 585 tests passed; coverage 96.11% (required 95%) |
| Black check on the three changed Python files | Passed |
| `make docs-build` | Passed in strict mode |
| Read-only review against the accepted requirements | Passed |

The regressions use real EOS/CVP XML catalogue objects, real local files and
SHA-512/MD5 digests. Only authentication, catalogue retrieval, signed URLs and
file transfers are simulated. Both MD5 verification names are exercised.
No Arista credentials or production package downloads were used.

For the before/after comparison, the original module was executed in memory
before pytest collected the tests; the working files were not reverted. Its
source matches the `download.py` blob at `110063f`
(`a7159a86d51708e42e353e34f18f3745c2070cac`). A portable reproduction is:

```bash
gh api 'repos/titom73/eos-downloader/contents/eos_downloader/logics/download.py?ref=110063f' --jq .content \
  | uv run python -c 'import base64, sys; sys.stdout.buffer.write(base64.b64decode(sys.stdin.read()))' \
  > /tmp/eos-251-baseline-download.py
uv run python - <<'PY'
from pathlib import Path
import pytest
import eos_downloader.logics.download as download
source = Path('/tmp/eos-251-baseline-download.py')
exec(compile(source.read_text(), str(source), 'exec'), download.__dict__)
raise SystemExit(pytest.main([
    '-o', 'addopts=', '--no-cov', '-q', '--tb=short',
    'tests/unit/logics/test_checksum_output.py',
    'tests/unit/cli/test_checksum_output.py',
]))
PY
```

Expected exit code: 1, demonstrating the original path and CVP metadata failures.
To test the corrected source, run the ordinary pytest command above in a fresh
process. Python 3.14 was checked in a separate uv environment using the same
frozen lockfile, without changing the project's Python version or dependencies.

## Optional real-account reproduction

With an entitled Arista token already configured, from outside the output:

```bash
ardl --debug get eos --version 4.36.2F --format cEOS --output eos/4.36/
ardl --debug get eos --version 4.36.2F --format cEOS --output eos/4.36/
```

Expected: first run downloads and verifies in `eos/4.36/`; second run reuses and
verifies that pair. No checksum lookup in the working directory. Automated
verification substitutes small local packages for this potentially large download.
