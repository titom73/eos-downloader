# Design

## Context

PR triage reads the allowed scopes from a YAML block. Label creation already
accepts arbitrary scopes, and release tooling reads this block dynamically.

## Goals / Non-Goals

Add one accepted scope and document `doc(skills)` as its documentation example.
Keep the existing type policy and labeling logic.

## Decisions

Add `skills` to the existing scope block and to the matching contributor guidance.
Validate positive and negative titles, the existing label parser and release
tooling locally. No application changes or new test infrastructure are needed.

## Risks / Trade-offs

`pull_request_target` uses the workflow on `main`. Submit this as an independent
CI PR so the scope can become available before merging a skill PR. Revert the
CI commit to remove the allowance if necessary.
