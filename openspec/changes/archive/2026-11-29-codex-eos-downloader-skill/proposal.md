# Proposal

## Why

Users who want basic agent guidance for eos-downloader need an optional,
installable skill. The initial skill should offer concise, verified CLI recipes
without claiming a measured improvement over using the documentation directly.

## What Changes

- Add a portable `skills/eos-downloader/SKILL.md` for EOS/vEOS/cEOS downloads,
  local Docker imports and containerlab image preparation.
- Document voluntary installation from the repository URL or a local checkout
  in the project README and make the skill discoverable from the documentation
  homepage, including Codex, Claude Code and other Agent Skills-compatible
  assistants.
- Validate the skill format and recipes without downloading images.

## Capabilities

### New Capabilities

None. This documentation-only change sets `skip_specs: true`.

### Modified Capabilities

None. The CLI contract and application behavior remain unchanged.

## Impact

Adds documentation and a standalone Agent Skill. No application dependencies,
automatic installation, evaluation framework or release changes are required.
