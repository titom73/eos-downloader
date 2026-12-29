# Release eos-downloader

Commitizen selects a stable SemVer version from changes merged since the highest
published stable release. The migration starts at `v0.16.0`. Fixes, performance
changes, and refactors select patch. Features select minor. A breaking change
with `!` or a `BREAKING CHANGE:` footer also selects minor while
`major_version_zero = true`. Review a configuration change before the first
major release. A range with no release-worthy changes creates no PR.

## Prepare and review

1. Run **Prepare release** on `main`. Set `dry_run` for a read-only overview.
   The CLI equivalent is `gh workflow run release-prepare.yml --ref main -f dry_run=true`.
2. Run it with `dry_run=false` to open or refresh the `release/next` PR. If GitHub
   prompts, approve the workflow run. Review the versions in `pyproject.toml`
   and `uv.lock`, and edit the English entry in `CHANGELOG.md` as needed. The
   notes are the text between the version heading and the end marker.
3. If `main` moved, run preparation again and review the added entries. If that
   creates a conflict, resolve it on the proposal branch. Delete an obsolete
   `release/next` ref after closing or merging its PR before preparing again.
4. Squash merge with **Project CI** and **Release metadata** green. Preserve the
   default squash message from the PR title and body. The merge is approval to
   publish.

The publication workflow builds from the exact squash commit. It reserves the
tag, creates a draft with the reviewed notes, wheel, sdist, and `SHA256SUMS`.
It publishes to PyPI, Docker Hub and GHCR, deploys versioned Pages, updates
discovery aliases, then publishes the GitHub Release. The workflow summary lists
each destination and the retained build run ID.

## Correct a squash message

If preparation detects that a squash changed the approved type or breaking
marker, use a separate reviewed PR to add a record to
`.github/release-corrections.json`. The key is the full squash SHA. Set `pr` to
the exact merged PR number and `message` to the approved Conventional Commit
message including its breaking footer if applicable. Review this record against
the merged PR. The release calculator applies it to that commit only.

## Recover a release

- Rerun failed jobs in the original release run. A complete build is retained
  for up to 90 days, subject to the repository artifact policy. GitHub allows
  rerunning jobs for 30 days. Reuse the same bundle while it is available.
- To start a separate recovery run, dispatch **Publish stable release** on
  `main` with `source_sha` set to the exact release squash SHA. If the tag exists,
  pass the tag and the original build's `original_run_id`. Before the tag, this dispatch can build only while `source_sha` equals the
  dispatch event's main SHA. If main has advanced, rerun the original release
  run to build its original revision, or prepare a replacement. Pass the original
  run ID when one was retained. Recovery verifies the source run, tag, release,
  and artifact identity before writing.
- Existing versioned outputs are compared by hash or OCI digest. A mismatch
  halts the relevant stage. The GitHub Release stays in draft on failure.
- If the exact bundle is lost after tagging or a versioned artifact conflicts,
  dispatch **Prepare release** with `supersedes` set to the unpublished version
  on `main`. Review the higher replacement version in its own PR. The older
  tag, draft, and already published artifacts are retained. The old run cannot
  publish after the replacement PR merges.

## Rollout checklist

First rehearse [the staging scenarios](../../specs/002-commitizen-github-releases/quickstart.md).
Configure equivalent resources instead of production PyPI, registries, and
Pages. For TestPyPI, set `RELEASE_PYPI_INDEX` to `https://test.pypi.org` and
`RELEASE_PYPI_UPLOAD_URL` to `https://test.pypi.org/legacy/`. Register its own
Trusted Publisher. Seed a baseline stable GitHub Release and documentation
history in staging.

For production, coordinate these repository changes after the workflows are
available on `main`:

- Allow Actions to create PRs. The preparation workflow uses the repository
  token. Publishers use narrowly scoped job tokens.
- Configure squash-only merges with PR title and body as the default squash
  message. Require PRs, up-to-date branches, **Project CI** and **Release metadata**
  on `main`, and disable force pushes. Enable automatic head-branch deletion.
- Protect stable tag refs from updates and deletions and allow the publisher to
  create new refs. Enable immutable GitHub Releases.
- Keep the PyPI Trusted Publisher for this repository, `release.yml`, and
  environment `pypi`. Confirm that environment permits `main`.
  Docker Hub uses the existing `DOCKER_IMAGE`, `DOCKERHUB_USERNAME`, and
  `DOCKER_PASSWORD` secret references. GHCR uses the repository token.
- Switch Pages source to **GitHub Actions** and allow the `github-pages`
  environment to deploy from `main`. Keep `gh-pages` as the version store.
  Run the development docs deployment and check historical URLs, `stable`,
  and `development`. Both writers persist the new tree before deployment.
- Preview the initial release and review the outcome. The first actual
  publication starts with the maintainer's release PR merge.

Before the rollout, this repository already allowed the Actions token to
create PRs and used `release.yml` for the `pypi` environment. Pages used the
legacy `gh-pages` branch source, and `main` had no required status checks.
