# Design

## Context

The existing CLI exposes the workflows described in the proposal. Contributor
skills live in hidden agent directories; end users need a separately installable
resource that works outside a source checkout.

## Goals / Non-Goals

Keep the skill self-contained and readable in one file. Installation is voluntary.
The initial version covers image preparation, with EVE-NG, CVP and the Python API
left to the existing documentation.

## Decisions

- Store one English-language skill at `skills/eos-downloader/SKILL.md`, following
  the repository's documentation language and the open Agent Skills format for
  Codex, Claude Code and other compatible assistants. Keep it outside hidden
  agent configuration so installation in this checkout remains voluntary.
- Include common recipes, format selection, configuration precedence and result
  checks. Refer to installed help for version-specific options and to public
  documentation for further detail; require no repository-relative resources.
- Document installation from the repository URL with `--skill eos-downloader`
  to select the user skill. Remote installation requires the skill on the
  default branch; retain local-folder installation for unpublished changes and
  manual copying as an alternative. Show explicit Codex and Claude Code targets
  while keeping other assistants selectable. Add a short documentation-home
  link rather than duplicating the skill.

## Risks / Trade-offs

- CLI recipes can drift: record the reference CLI version and validate options
  against the installed CLI.
- Benefits over the documentation are unmeasured: present this as optional basic
  guidance without performance claims or a new evaluation framework.
