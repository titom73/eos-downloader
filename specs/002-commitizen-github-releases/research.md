# Research: Stable GitHub Releases with Commitizen

## Version calculation and migration

**Decision**: Pin Commitizen in the uv development environment. Use its Conventional Commits rules, `semver2`, `uv` version provider, `v$version` tags and `major_version_zero = true`. Start at published tag [v0.16.0](https://github.com/titom73/eos-downloader/releases/tag/v0.16.0). Normalize the version value in `pyproject.toml` to `0.16.0`, matching `uv.lock`. The Git tag keeps the `v` prefix. Use Commitizen's version selector with an explicit published baseline and its uv provider to write only the two version values. This keeps reviewed squash corrections and supersession in the same calculation as normal releases. A no-increment result creates no release. Surface other failures.

**Rationale**: One tool manages both version files, and its 0.x rule expresses the approved policy. Lock checking after the bump catches metadata drift. Only disabling 0.x mode in a reviewed change allows a breaking update to select `1.0.0`.

**Alternatives considered**: Bumpver only updates the configured project file and requires a separate bump decision. Commitizen's changelog generator can use Git commit data. The note generator needs GitHub PR summaries, links, and migration text.

[Commitizen version providers](https://commitizen-tools.github.io/commitizen/config/version_provider/) · [Bump options](https://commitizen-tools.github.io/commitizen/commands/bump/) · [Exit codes](https://commitizen-tools.github.io/commitizen/exit_codes/)

## Review boundary and Actions triggers

**Decision**: Use squash merges and configure the default squash message from PR title and description. Require a single always-reported CI result and a release metadata check. On the release PR the check also verifies that its preparation checkpoint matches the current base. After merge, gate publication using the merged PR associated with the pushed commit and revalidate that commit against its parent and the prepared range.

**Rationale**: The repository permits squash today alongside merge commits, and defaults can change the squash message. The checker must catch divergence before relying on the merged history. `GITHUB_TOKEN` can create PRs in this repository and may require maintainers to approve their initial or updated workflow runs. Its tag push cannot be the handoff to a publishing workflow.

**Alternatives considered**: A GitHub App can make approval-free PR checks possible at the cost of separate credentials. Waiting for a tag or release event from the default token is unreliable.

[GitHub squash configuration](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests) · [Token events](https://docs.github.com/en/actions/concepts/security/github_token) · [Associated PRs](https://docs.github.com/en/rest/commits/commits#list-pull-requests-associated-with-a-commit) · [Workflow concurrency](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#concurrency) · [Required checks and path filters](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onpull_requestpull_request_targetpathspaths-ignore)

## Builds, publishing, and recovery

**Decision**: Build the Python distributions and both multi-platform OCI archives once and retain a manifest of their digests. Copy each image from the same archive into Docker Hub and GHCR, preserving OCI digests. Use the existing `release.yml` filename and `pypi` environment to preserve the PyPI OIDC registration. Compare published filenames and SHA-256 values before uploading any missing distributions.

**Rationale**: Each external service can fail independently. Retaining the exact artifacts and checking their identity lets maintainers finish the same release safely. The Dockerfiles currently choose the build platform for their base stages. They need to select the target platform so a multi-platform index contains images that can actually run on each platform.

**Alternatives considered**: Rebuilding on retries can produce different content. Blanket `skip-existing` accepts duplicates without verifying their hashes. The existing build-and-push steps couple image preparation to a public write and provide fewer recovery options.

[OCI exporter](https://docs.docker.com/build/exporters/oci-docker/) · [Skopeo digest preservation](https://github.com/podman-container-tools/skopeo/blob/main/docs/skopeo-copy.1.md) · [PyPI OIDC registration](https://docs.pypi.org/trusted-publishers/adding-a-publisher/) · [PyPI release JSON](https://docs.pypi.org/api/json/#get-a-release) · [GitHub Release immutability](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases)

## Versioned documentation

**Decision**: Preserve the existing Mike version tree on `gh-pages` and deploy an assembled site with GitHub Actions Pages. Migrate the Pages source from the legacy branch to GitHub Actions and deploy both the development and stable paths through the explicit Pages deployment. Verify that the expected version is live.

**Rationale**: GitHub documents that a `GITHUB_TOKEN` branch push does not trigger a Pages build. Building the versioned site as a release job allows a deployment failure to keep the GitHub Release in draft. Assembling from the latest documentation history preserves unrelated versions and aliases.

**Alternatives considered**: The legacy workflow can push a Mike commit, but that alone cannot prove the new documentation is available. A separate token adds credentials and still needs deployment verification.

[Publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) · [Custom Pages workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) · [Mike](https://github.com/jimporter/mike)
