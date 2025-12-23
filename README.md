# Branching and Commit Rules

## Quick Start Cheat Sheet

### ✅ Correct Branch Examples

- `feat/JIRA-123-add-new-business-logic`
- `fix/JIRA-456-fix-null-pointer`
- `chore/JIRA-789-update-dependencies`
- `refactor/JIRA-101-update-readme`
- `test/JIRA-102-add-unit-tests`

### ✅ Correct Commit Message Examples

- `feat: add new API endpoints`
- `fix: correct null pointer issue`
- `docs: update setup instructions`
- `test: add unit tests for validation module`
- `chore: update third-party libraries`

### ❌ Incorrect Branch Examples

```txt
feat/add-new-business-logic # Missing Jira key
fix/fix-null-pointer        # Missing Jira key
docs/update-readme          # Missing Jira key
randombranchname            # Not following branching policy 
```

### ❌ Incorrect Commit Message Examples

```txt
randomcommitname            # Not following conventional commits specification
```

---

## Branch Name Enforcement Behavior

Branches must follow a structured pattern to ensure traceability and consistency.

| Branch Type | Jira Key Required? |
| ----------- | ------------------ |
| feat        | Yes                |
| fix         | Yes                |
| chore       | Yes                |
| refactor    | Yes                |
| test        | Yes                |

### Examples

- ✅ `feat/JIRA-123-add-new-feature`
- ✅ `chore/JIRA-456-update-dependencies`
- ❌ `feat/add-new-feature` (missing Jira key)

### Enforced by Pre-Commit Hooks for Branches

- Branch names must include the type prefix (`feat`, `fix`, etc.).
- Jira keys are mandatory for all branch types.
- Branch names must follow the pattern: `<type>/JIRA-KEY-description`.

> ⚠️ Important: Pre-commit hooks for branch naming enforce rules when making commits, not when creating a new branch.

Branches can be created with any name (`git checkout -b some-branch`) even if they don’t follow the convention.

**The branch name hooks will only run when you attempt to commit**:

```bash
git commit -m "feat: JIRA-123-add-feature"
```

If the branch name is invalid, the commit will ❌ fail:

```log
ERROR: Branch name '...' does not follow the pattern: ...
```

### Why?

Git does not provide hooks for branch creation. Enforcement at commit time ensures invalid branches are caught before changes are saved.

---

## Commit Rules Enforcement Behavior

Commit messages should follow the Conventional Commits standard with Jira keys optional in commits but mandatory in PR titles for traceability.

| Type     | Jira Key Required? | Description                                                   |
| -------- | ------------------ | ------------------------------------------------------------- |
| feat     | Optional           | A new feature                                                 |
| fix      | Optional           | A bug fix                                                     |
| chore    | Optional           | Routine tasks and maintenance                                 |
| docs     | Optional           | Documentation only changes                                    |
| test     | Optional           | Adding or modifying tests                                     |
| refactor | Optional           | A code change that neither fixes a bug nor adds a feature     |

### Enforced by Pre-Commit Hooks for Commits

- Commit messages must follow the pattern:

---

## Commit Message Structure

A conventional commit message consists of:

```text
<type>[optional scope][optional `!`]: [optional Jira key] <description>

[optional body]

[optional footer(s)]
```

- **Type**: Required, e.g., `feat`, `fix`, `chore`.
- **Scope**: Optional, e.g., `(api)`.
- **exclamation mark (!)**: Optional indicating a breaking change.
- **Jira Key**: Optional in commits, required in PR titles.
- **Description**: Required short summary.
- **Body**: Optional detailed explanation.
- **Footer**: Optional metadata such as `BREAKING CHANGE`.

### Scope

- Optional value specifying the affected area of the code (e.g., `api`, `core`).
- Included in parentheses after the type, e.g., `feat(api)`.

### Breaking Changes

Breaking changes must be clearly indicated to alert users and maintainers.

#### Commit message with `!` to draw attention to breaking change

```txt
feat!: send an email to the customer when a product is shipped
```

#### Commit message with both `!` and BREAKING CHANGE footer

```txt
feat(api)!: JIRA-123-add-endpoints
BREAKING CHANGE: features not available anymore.
```

#### Commit message with description and breaking change footer

```txt
feat: JIRA-123-add-endpoints
BREAKING CHANGE: features not available anymore.
```

> ⚠️ Note: In the current project we recommend that you use the exclamation mark `!` and optionally add footer to it.

For more about Conventional Commits check out the [official documentation](https://www.conventionalcommits.org/en/v1.0.0/).

## Pull Request (PR) Rules

Pull Requests (PRs) are the primary mechanism for integrating changes into the main branch and must follow specific rules to ensure traceability and quality.

- **Jira Key Enforcement:** PR titles must include the Jira key corresponding to the work being done (e.g., `JIRA-123`), ensuring traceability between code changes and project management.

- **PR Title Format:** The PR title should start with the Jira key followed by a concise description, for example: `feat/JIRA-123-add-new-feature`.

- **Workflow:**
  - Branches are created following the branch naming conventions with Jira keys.
  - Commits can optionally include Jira keys but must follow the commit message format.
  - When opening a PR, ensure the title includes the Jira key.
  - PR checks and branch protection rules enforce that PR titles include Jira keys and that the branch and commit message conventions are followed.

Adhering to these PR rules complements the branch and commit rules, providing a comprehensive framework for managing code changes effectively.

## Pre-Commit Hooks and Recommendations

This current setup guarantee the following for your repository:

- Branch naming conventions (type prefix, Jira key presence).
- Commit message format based on conventional commits.
  
### Recommendations

- Use breaking change indicators `!` when applicable.
- Maintain clear, descriptive commit messages. Use bodies and footers as needed.
- Use descriptive branch names according to the convention to avoid commit failures.
- Include Jira keys in branch creation and in PR titles for traceability.

## Setup in Your Repository

To further automate setup, you can run the `bootstrap.py` script. This script sets up `.devtools` and pre-commit hooks for all repositories listed in `repos.json`.

```bash
.venv/bin/python scripts/bootstrap.py --version 1.2.3
```

The `--version` argument must be provided with the tag of the release to be installed. Running `bootstrap.py` with the `--version` option will raise a PR in the target repositories to set up or update `.devtools` and pre-commit hooks to the specified version.

These pre-commit hooks are powered by the [pre-commit](https://pre-commit.com/) library, ensuring consistent checks across environments. In addition, PR checks are enforced through a GitHub Actions workflow named `pr-quality`, which validates PR titles and other quality rules before merging.

## Pre-Commit Monitoring

The monitoring script provides a quick overview of the pre-commit installation status and PR progress across all target repositories.

### Purpose

- Track which repositories have pre-commit installed.
- Determine the installed version in each repository.
- Check for open or merged PRs related to pre-commit setup or updates.
- Identify repositories that require action, such as installation or update.

### Usage

Run the monitoring script from the central repository:

```bash
.venv/bin/python scripts/monitoring.py
```

By default, it will use the cache directory:

```bash
~/.precommit-cache/repos
```

to store cloned target repositories temporarily.

### Output

The script outputs a table (using Rich) with the following columns:

- **Repo**: Repository name.
- **PR Status**: Open PR, Merged, or None.
- **Installed Version**: Version of pre-commit installed, or Not installed.
- **Hooks Installed**: Hooks currently installed in the target repo.
- **Notes**: Status messages such as ✅ Up-to-date, ⚠️ New version available, or ❌ Not installed.

A summary line is displayed below the table:

```text
Total repos checked: X | Missing pre-commit: Y | Open PRs: Z`
```

## Poetry

Poetry is used to manage dependencies and virtual environments for this project. Follow the instructions below depending on your OS.

---

### Mac / Linux

Install Poetry globally:

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

Add Poetry to your PATH (if not automatically added):

For zsh

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

For bash

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

Verify installation

```bash
poetry --version
```

You should see something like:

Poetry (version 2.1.4)

---

### Windows (PowerShell)

Install Poetry using the official installer:

```bash
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
```

Add Poetry to PATH (if needed):  

Poetry is installed under:

```bash
%USERPROFILE%\AppData\Roaming\Python\Scripts
```

Add to PATH temporarily for current session

```bash
$env:Path += ";$env:USERPROFILE\AppData\Roaming\Python\Scripts"
```

Add permanently to user environment variables

```bash
setx PATH "$env:Path;$env:USERPROFILE\AppData\Roaming\Python\Scripts"
```

2.3 Verify installation:

```bash
poetry --version
```

---

### Using Poetry in this Project

Install dependencies:

```bash
poetry install
```

> This will create a virtual environment automatically if one does not exist.

Activate the virtual environment (optional):

```bash
poetry env activate
```

Add new dependencies:

```bash
poetry add <package-name>
```

## Using Commitizen for Versioning

Commitizen is a tool that helps manage versioning and changelogs based on your commit history.

### Dry-Run Version Bump

To preview the version bump without making any changes, run:

```bash
cz bump --dry-run
```

This command shows what the next version would be based on your commit messages, without updating any files.

### Performing an Actual Version Bump

To perform the version bump, run:

```bash
cz bump --changelog
```

This command will:

- Update the version number in pyproject.toml.
- Create a commit with the version bump.
- Tag the commit with the new version.
- Update the changelog accordingly

### Notes

- [Commitizen](https://commitizen-tools.github.io/commitizen/) relies on Conventional Commits in your git history to determine the type of version bump (patch, minor, major).
- Developers can choose to run cz commit for guided commit messages, but this is optional if pre-commit hooks are already enforcing commit message formats.
