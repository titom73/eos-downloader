# GitHub Actions workflows

- [PR and main CI](pr-management.yml) runs the Python checks. **Project CI** and
  **Release metadata** provide stable required status names.
- [PR triage](pr-triage.yml) labels changes for review and release notes. The
  categories and exclusions are configured in [release.yml](../release.yml).
- [Prepare release](release-prepare.yml) previews a SemVer bump and the proposed
  notes, or opens a PR for the version and changelog.
- [Publish stable release](release.yml) handles a merged release PR and resumes
  incomplete releases with retained artifacts.
- [Documentation](documentation.yml) checks PR builds, publishes development
  docs from `main`, and deploys versioned docs during publication.

See the [release runbook](../docs/release.md) for repository settings,
credentials, staging, and recovery.

### 🧪 Testing Workflows

#### [`pr-management.yml`](pr-management.yml)
**Purpose:** Run tests, linting, and code quality checks on pull requests

**Triggers:**
- Pull requests to `main` branch
- Manual dispatch

**What it does:**
- Runs pytest with coverage
- Runs linting (flake8, pylint)
- Runs type checking (mypy)
- Reports coverage results
- Validates code quality

**Use case:** Ensure code quality before merging PRs

---

#### [`coverage-badge.yml`](coverage-badge.yml)
**Purpose:** Update coverage badge in repository

**Triggers:**
- Push to `main` branch
- Manual dispatch

**What it does:**
- Runs tests with coverage
- Generates coverage badge
- Commits badge to repository

**Use case:** Keep coverage badge up to date

---

### 🔧 Utility Workflows

#### [`on_demand.yml`](on_demand.yml)
**Purpose:** Manual workflow for testing or specific operations

**Triggers:**
- Manual dispatch only

**What it does:**
- Customizable workflow for ad-hoc operations

**Use case:** Manual testing or specific maintenance tasks

---

#### [`pr-rebase.yml`](pr-rebase.yml)
**Purpose:** Allow rebasing a PR via a `/rebase` comment command

**Triggers:**
- Issue comment created (on PRs only)

**What it does:**
- Listens for `/rebase` comments on PRs
- Validates user permissions (PR author or collaborators with write access)
- Rebases the PR branch on the target branch (usually `main`)
- Force pushes the rebased branch
- Reports success or failure via reactions and comments

**Usage:**
```
/rebase
```
Post this comment in any open PR to rebase it on the target branch.

**Permissions required:**
- PR author can always rebase their own PR
- Repository collaborators with write access can rebase any PR

**Limitations:**
- Cannot rebase PRs from forks (must be done locally)
- Will fail if there are merge conflicts (manual resolution required)

**Use case:** Keep PRs up to date with the target branch without leaving GitHub

---

