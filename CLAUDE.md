# eos-downloader — Agent Instructions

## Project context

- Repository: `/Users/tom/Projects/github/eos-downloader`
- Category: `dev`
- Detected tooling: python, make, docker

## Project lookup

- Use `harness list` to discover locally registered project aliases and paths.
- Use `harness locate <alias>` to resolve an alias to a project root; combine that path with a known relative resource path.


## Coding standards

- Read the existing code, documentation, and tests before changing behavior.
- Keep changes focused, maintainable, and covered by relevant validation.
- Never place credentials or private tokens in source, tests, or generated files.
### Development standards

- Keep modules focused and expose stable public interfaces.
- Add or update tests for behavior changes and run the project checks before reporting completion.
- Follow the dependency and formatting choices already established by the repository.
### Repository-specific rules

## Project lookup

- Use `harness list` to discover locally registered project aliases and paths.
- Use `harness locate <alias>` to resolve an alias to a project root; combine that path with a known relative resource path.

## Coding standards

- Read the existing code, documentation, and tests before changing behavior.
- Keep changes focused, maintainable, and covered by relevant validation.
- Never place credentials or private tokens in source, tests, or generated files.

### Development standards

- Keep modules focused and expose stable public interfaces.
- Add or update tests for behavior changes and run the project checks before reporting completion.
- Follow the dependency and formatting choices already established by the repository.

### Repository-specific rules

- This project plans changes with OpenSpec (`opsx:*`). Every change lives on its own branch named `<type>/<change-name>`; commit the complete `explore → propose → apply → archive` lifecycle on that branch and merge it into `main` as a single pull request. Do not commit OpenSpec artifacts or implementation directly to `main` or `master`.
- Before writing the first OpenSpec artifact (proposal, design, spec, or tasks) while on `main` or `master`, classify the intent and create the typed branch first with `git checkout -b <type>/<change-name>`. Use `feat` for adding or extending a capability, `fix` for correcting a defect, `doc` for documentation-only changes, and `refactor`, `chore`, or `ci` for other conventional types. Ask the contributor if the type is ambiguous. Pure exploration does not create a branch.
- A local pre-commit hook at `.github/scripts/opsx-branch-guard` rejects commits that stage files under `openspec/changes/**` or `openspec/specs/**` on `main` or `master`. It blocks nothing else on `main`. Activate it with `uv run pre-commit install`. If a commit is rejected, create the correct typed branch and commit again; `git commit --no-verify` is an explicit escape hatch.
- Use `uv` for package and virtual-environment management (`uv sync --all-extras`). The quality gate is `make check` (lint, type checking, and tests); see `docs/contributing.md`.
- Never write application code during `/opsx:explore`; exploration is for thinking, and implementation happens during `/opsx:apply` on the change branch.

## Coding and contribution workflow

- Read the existing code, documentation, and tests before changing behavior.
- Keep changes focused, maintainable, and covered by relevant validation.
- Never place credentials or private tokens in source, tests, or generated files.
- Keep modules focused and expose stable public interfaces.
- Add or update tests for behavior changes and run the project checks before reporting completion.
- Follow the dependency and formatting choices already established by the repository.
- Use type hints on all function signatures and NumPy-style docstrings for public functions.
- Use `loguru` for logging, `rich` for CLI output, and `pathlib.Path` for paths rather than string concatenation.
- Never log or hardcode API tokens.

## Testing guidance

- Tests are organized in `tests/unit/` (fast, isolated) and `tests/integration/`.
- Use fixtures from `tests/lib/fixtures.py`.
- Mock external API calls; never make real requests to Arista servers in tests.
- Run all tests with `uv run pytest`; a single test file can be run with `uv run pytest tests/unit/models/test_version.py`, and tests can be selected by pattern with `uv run pytest -k "test_version"`.
- Coverage can be reported with `uv run pytest --cov=eos_downloader --cov-report=term-missing`.
- Use `make lint` for flake8 and pylint, `make type` for mypy, and `make check` for lint, type checking, and tests. Use `make format` for Black.

## Version control

- Use GitButler (`but`) for version-control inspection and write operations.
- Preserve work that belongs to other agents or contributors.
- Use a focused branch and concise Conventional Commit messages.
- Do not push or open a pull request unless the user asks.

## Memory and documentation

- For questions about prior work or saved decisions, use the relevant wiki skills to search and read `brain-pro`; cite wiki page paths when answering.
- Use the configured Obsidian MCP server to access the `brain-pro` vault, and use the installed wiki skills for retrieval and capture workflows when available.
- When saving a reusable finding or syncing project knowledge, follow the applicable wiki skill workflow. Use Obsidian MCP for operations it exposes; for a skill-documented operation MCP does not expose, use that skill's documented local CLI (for example, `obsidian-wiki memory sync`) when installed.
- Use the installed Obsidian documentation and wiki skills when a task needs them.
- Use only the configured Obsidian MCP and local commands documented by the applicable wiki skill for `brain-pro` operations.
- If neither exposes a required operation, report that specific limitation and leave its tracking files untouched.
- Use available Codex skills and MCP tools when they fit the task.

## Available skills

- Apply repository and task-specific skills when their instructions fit the work.
- Prefer the project's documented workflows and tests.

## Version control

- Use GitButler (`but`) for version-control inspection and write operations.
- Preserve work that belongs to other agents or contributors.
- Use a focused branch and concise Conventional Commit messages.
- Do not push or open a pull request unless the user asks.

## Memory and documentation

- For questions about prior work or saved decisions, use the relevant wiki skills to search and read `brain-pro`; cite wiki page paths when answering.
- Use the configured Obsidian MCP server to access the `brain-pro` vault, and use the installed wiki skills for retrieval and capture workflows when available.
- When saving a reusable finding or syncing project knowledge, follow the applicable wiki skill workflow. Use Obsidian MCP for operations it exposes; for a skill-documented operation MCP does not expose, use that skill's documented local CLI (for example, `obsidian-wiki memory sync`) when installed.
- Use the installed Obsidian documentation and wiki skills when a task needs them.
- Use only the configured Obsidian MCP and local commands documented by the applicable wiki skill for `brain-pro` operations.
- If neither exposes a required operation, report that specific limitation and leave its tracking files untouched.

## Available skills

- Apply repository and task-specific skills when their instructions fit the work.
- Prefer the project's documented workflows and tests.
## Repository-specific context

## eos-downloader — Agent Instructions

Guidance for AI coding assistants (Codex, Cursor, Copilot, Claude, and others) working in this repository. The full human contribution guide is in `docs/contributing.md`.

### Project context

- Repository: `/Users/tom/Projects/github/eos-downloader`
- Category: `dev`
- Detected tooling: python, make, docker

### Project overview

**eos-downloader** is a Python CLI tool and library for downloading Arista Networks software packages (EOS and CloudVision Portal). It provides the `ardl` command-line interface and a programmatic API for automation workflows.

### Development commands

```bash
# Install all dependencies (creates .venv automatically)
uv sync --all-extras

# Install pre-commit hooks
uv run pre-commit install

# Run tests
uv run pytest                                    # All tests
uv run pytest tests/unit/models/test_version.py # Single file
uv run pytest -k "test_version"                  # Pattern match

# Run with coverage
uv run pytest --cov=eos_downloader --cov-report=term-missing

# Linting and type checking
make lint      # flake8 + pylint
make type      # mypy
make check     # lint + type + test

# Format code
make format    # black

# Serve documentation locally
make docs-serve

# Run CLI
uv run ardl --help
```

### Architecture

#### Core components

- **`eos_downloader/cli/`** - Typer-based CLI command groups: `get` for downloads (`eos`, `cvp`, `path`), `info` for version information (`versions`, `latest`, `mapping`), and `debug` for debugging commands (`xml`).
- **`eos_downloader/logics/`** - Business logic: `arista_xml_server.py` queries Arista's XML API for available versions (`AristaXmlQuerier`); `arista_server.py` handles authentication and server communication; `download.py` manages file downloads (`SoftManager`).
- **`eos_downloader/models/`** - Pydantic data models: `version.py` parses and compares versions (`SemVer`, `EosVersion`, `CvpVersion`); `types.py` defines types (`AristaPackage`, `AristaVersions`); `data.py` contains EOS/CVP data mappings.

#### Key patterns

**Version handling** - Always use version models; never parse versions manually:

```python
from eos_downloader.models.version import EosVersion

version = EosVersion.from_str("4.29.3M")
print(version.branch)  # "4.29"
print(version.rtype)   # "M"
```

**CLI commands** - Commands are Typer sub-apps; they read shared state from the context object populated by the root callback:

```python
import typer

app = typer.Typer()

@app.command()
def command(ctx: typer.Context) -> None:
    token = ctx.obj["token"]
    log_level = ctx.obj["log_level"]
```

**API queries** - Use `AristaXmlQuerier` for version discovery:

```python
from eos_downloader.logics.arista_xml_server import AristaXmlQuerier

querier = AristaXmlQuerier(token="your-token")
versions = querier.available_public_versions(package="eos", branch="4.29")
```

### Domain knowledge

#### EOS versions

- Format: `MAJOR.MINOR.PATCH[TYPE]` (for example, `4.29.3M` or `4.30.1F`).
- Release types: **M** (Maintenance/stable), **F** (Feature), **INT** (Internal).
- Image formats: `64` (physical), `vEOS`/`vEOS-lab` (virtual), `cEOS`/`cEOS64` (container).

#### CVP versions

- Format: `YEAR.MINOR.PATCH` (for example, `2024.3.0`).
- Formats: `ova`, `rpm`, `kvm`, `upgrade`.

#### Environment variables

- `ARISTA_TOKEN` - API authentication token.
- `ARDL_LOG_LEVEL` - Logging level (`debug`, `info`, `warning`, `error`, `critical`).

### Repository-specific context

This Python repository uses OpenSpec (`opsx:*`) for change planning and `uv` for package and virtual-environment management. Contribution guidance is in `docs/contributing.md`.
