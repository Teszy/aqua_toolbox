## v1.5.0 (2025-10-22)

### Feat

- Adding commitizen to devtools
- Adding commitizen

## v1.3.0 (2025-09-17)

### Feat

- adding release script to simplify version commands
- add dynamic config support

### Fix

- updating commit hooks to be in sync with commitizen default types
- adding more informative messages for bootstrapping
- trying to force semantic-release to use GHE
- semantic-release using GHE instead of github.com

## v1.2.6 (2025-09-16)

### Refactor

- small changes on PR text

## v1.2.4 (2025-09-16)

### Refactor

- small changes for maintainability

## v1.2.3 (2025-09-15)

### Fix

- remove install from init stage

## v1.2.2 (2025-09-15)

### Refactor

- small fixes

## v1.2.1 (2025-09-15)

### Refactor

- adding init as start point for installation

## v1.2.0 (2025-09-15)

### Refactor

- change bash to py for cross platform compatible installs

## v1.1.1 (2025-09-10)

### Feat

- removal of hooks install detection

### Refactor

- rename validators to hooks

## v1.1.0 (2025-09-10)

### Feat

- new monitoring script for tracking installations

### Refactor

- bootstrap should work from new repos.json file and adding VERSION file to target repos

## v1.0.0 (2025-09-09)

### Fix

- remove also hooks with uninstall

### Refactor

- add version to commits
- reduce cognitive complexity

## v0.3.3 (2025-09-09)

### Feat

- update devtools with uninstall and life quality changes

## v0.3.2 (2025-09-08)

### Feat

- adding more info to PRs
- add new command update

## v0.3.1 (2025-09-08)

### Fix

- Helper files can run properly on target repos
- Moving Makefile into .devtool not to override existing Makefile in repo

## v0.3.0 (2025-09-08)

### Feat

- adding new files to target repos. Minimize dependencies
- Installation are supported with helper scripts

### Fix

- PR creation is working with the py bootstrap script

## v0.2.4 (2025-09-06)

### Fix

- adding chmod +x

## v0.2.3 (2025-09-06)

### Fix

- incorrect file name

## v0.2.2 (2025-09-06)

### Fix

- reference to validator scripts was incorrect

## v0.2.1 (2025-09-06)

### Fix

- pre-commit installation correction

## v0.2.0 (2025-09-05)

### Refactor

- bash to python for maintainability

## v0.1.15 (2025-09-05)

### Fix

- add script to workflow and reduce redundant configurations

## v0.1.14 (2025-09-05)

### Fix

- additional checkout to run central scripts on target repo

## v0.1.13 (2025-09-05)

### Fix

- try to make workflow run on target repo

### Refactor

- remove redundancy and quality of life changes

## v0.1.12 (2025-09-04)

### Fix

- reading from settings.yaml

## v0.1.11 (2025-09-04)

### Fix

- settings.yaml with static value usage only

## v0.1.10 (2025-09-04)

### Fix

- settings.yaml read issues fix

## v0.1.9 (2025-09-04)

### Fix

- settings.yaml reading fix
- attempt to fix branch bypass error

## v0.1.8 (2025-09-04)

### Fix

- branch pattern was incorrect for bypass branches

## v0.1.7 (2025-09-04)

### Fix

- cleanup before install so workflow runs only once.

## v0.1.6 (2025-09-04)

### Refactor

- complete structural changes and a settings.yaml addition

## v0.1.5 (2025-09-02)

### Fix

- add exception for bootstrap PR not to fail on branch policy

## v0.1.3 (2025-09-02)

### Feat

- adding bootstrap script and template files for installation

## v0.1.2 (2025-09-01)

### Fix

- allow multiple special chars and upper/lower case letters in description

## v0.1.0 (2025-09-01)
