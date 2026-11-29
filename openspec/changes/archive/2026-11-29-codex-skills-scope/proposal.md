# Proposal

## Why

The PR title validator has no `skills` scope for changes to installable Agent
Skills. Contributors need an accepted scope and consistent naming guidance.

## What Changes

- Allow `skills` in the PR triage workflow.
- Add the scope to commit instructions and labeling documentation.

## Capabilities

### New Capabilities

None. This CI tooling change sets `skip_specs: true`.

### Modified Capabilities

None. Application requirements are unchanged.

## Impact

PR validation and contributor documentation. Existing types, scopes and generic
label creation remain in place.
