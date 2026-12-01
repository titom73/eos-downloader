# Release workflow contract

## Prepare release

- **Entry point**: Manual `Prepare release` action on `main`.
- **Inputs**: `dry_run` defaults to false. Optional `supersedes` identifies the unpublished version on main. Preview and preparation use the same version policy. Exit with an explanation if no eligible changes exist.
- **Outputs**: Preview of version, comparison range, and notes. Write mode creates or refreshes one release PR for the latest eligible range and reports its link. Preview creates no PR, tag or release. A refresh that cannot reconcile edited notes reports the conflict and preserves the PR.
- **PR contract**: PR title identifies the proposed version as `chore(release): prepare vX.Y.Z`. The reviewed diff contains synchronized metadata and the proposed changelog section. The release PR check validates the recorded source range against the merge base. Conventional PRs use a title, an English release summary or an explicit no-note declaration, and migration guidance for breaking changes. The generated bookkeeping PR includes the no-note declaration. Breaking changes remain eligible for notes despite exclusion labels. Migration guidance and the breaking marker are mandatory for breaking PRs.

## Publish release

- **Entry point**: Merge the reviewed release PR after required checks. The release run verifies the exact merged source commit and its PR identity.
- **Outputs**: Stable tag, versioned distributions and documentation, and a GitHub Release containing the approved changelog entry. Assets are the wheel, source distribution and `SHA256SUMS`. The same Python files reach PyPI. The two container registries expose both variants for AMD64 and ARM64. The usual discovery aliases advance to the new version after its versioned outputs are complete.
- **Failure**: The job summary reports pending, successful and conflicting destinations. Incomplete publication keeps the GitHub Release in draft.

## Resume release

- **Entry point**: Rerun the failed jobs in the original release run. If a separate recovery run is needed, dispatch the release workflow on `main` with the approved squash `source_sha`, plus `tag` and `original_run_id` when available. Before tagging, recovery can build when there is no completed bundle and the approved source is the dispatch event's SHA. Otherwise rerun the original release run or prepare a replacement.
- **Validation**: Resolve the existing tag, check that the build run was produced by this repository's main release workflow, verify the approved source and its artifact manifest, compare existing outputs, and resume only missing work. If an immutable versioned output differs or its expected input cannot be recovered, halt and report the next maintainer action.
- **Outputs**: Same tag, release and artifact bytes on success. Rechecking a release that is already complete produces no duplicate public outputs.
