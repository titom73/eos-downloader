# Implementation Plan: Output-directory checksums

**Branch**: `fix/codex-251-checksum-output` | **Date**: 2026-11-28
**Spec**: [spec.md](spec.md) | **Issue**: [#251](https://github.com/titom73/eos-downloader/issues/251)

## Summary

Record the same destination paths in `SoftManager.file` that `downloads()` uses
for cache lookup and transfer. Keep checksum algorithms, transport, CLI options,
return values, dry-run, and force semantics unchanged. Add tests that call the
real download/verification sequence rather than prepopulating manager metadata.
Map the catalogue's CVP `md5` role to the manager's existing `md5sum` metadata
entry so that both accepted verification names read the selected destination.

## Technical Context

**Language/Version**: Python >=3.10; local default 3.13, plus 3.14 for the reported environment.
**Primary Dependencies**: Existing pathlib, pytest, Typer, and Rich; no dependency changes.
**Storage**: Existing local package and checksum files.
**Testing**: pytest with real temporary files/digests and simulated transport; make check.
**Target Platform**: Existing CLI-supported platforms, including Linux and macOS.
**Project Type**: Python CLI and library.
**Performance Goals**: No extra transfers or checksum passes; preserve streaming hashes.
**Constraints**: Offline tests, unchanged validation/errors, no unrelated GUI or setup changes.
**Scale/Scope**: One destination bookkeeping correction, regression tests, and user documentation.

## Constitution Check

The installed constitution is an unfilled template, with no ratified principles.
Apply repository guidance: uv, typed code, make check, dedicated branch, selected
commits. The user confirmed resuming this existing specification and branch.
Spec Kit's installation is pre-existing uncommitted work; use a
local copy in the isolated worktree and exclude installation files from this PR.

Pre-design and post-design gates pass: no added dependency or interface, and all
accepted requirements map to tests/tasks. No extension hooks are configured.

## Project Structure

```text
specs/001-fix-checksum-output/
  spec.md, plan.md, research.md, data-model.md, quickstart.md, tasks.md
  checklists/requirements.md
  contracts/download-verification.md
eos_downloader/logics/download.py
tests/unit/logics/test_checksum_output.py
tests/unit/cli/test_checksum_output.py
docs/faq.md
```

**Structure Decision**: Retain the existing repository layout. Compute destination
once after URL/filename validation; record its string form for the package or
checksum key before the cache, force, and dry-run branches.

## Validation Strategy

1. Add failing regressions for relative/absolute/default output, SHA-512/MD5,
   fresh/full/partial cache and force, then reproduce #251 before changing code.
2. Verify corrupt output files are rejected even with valid same-named working
   directory files; test dry-run and the CLI helper using the real manager.
3. Use real EOS/CVP catalogue objects with an offline XML fixture; mock transport
   only. Verify CVP's actual `md5` role, both MD5 verification names, and preserved
   missing-file errors, retaining the package/checksum pair on success.
4. Apply the correction, run targeted tests, make check, formatting, and a strict
   documentation build. Record environmental or existing failures explicitly.
5. Self-review spec-to-test coverage and publish a focused PR with `Fixes #251`.
