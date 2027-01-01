# Contact OS — organization profile and GitHub defaults

Organization profile for Contact OS, with default issue templates and pull request template for every [contact-os](https://github.com/contact-os) repository without its own.

## Overview

The special `.github` repository of the [contact-os](https://github.com/contact-os) organization. GitHub reads it in two ways:

- `profile/README.md` is shown on the organization's page at https://github.com/contact-os. Edit it to change that page.
- Files under `.github/` and `SECURITY.md` are the **defaults** for every repository in the organization that has no files of its own: issue templates, the pull request template, the security policy and the support page.

## Features

- Organization profile (`profile/README.md`).
- Default issue templates, each setting an organization issue type (Initiative > Epic > Feature / Task / Bug):
  - **Bug** (type Bug), **Work item** and **Decision needed** (type Task): Markdown templates.
  - **Feature request** (type Feature), **Epic** and **Initiative**: issue forms (YAML).
- Issue chooser links (`config.yml`): Caldrion Ventures website (https://ventures.caldrion.com). Blank issues are allowed.
- Default pull request template (`.github/pull_request_template.md`).
- Organization security policy (`SECURITY.md`), the default for every repository without its own.
- Organization support page (`SUPPORT.md`): where to get help (the Caldrion contact form) and where security reports go. GitHub links it as "Get help" in every repository without its own.

## Tech stack

Markdown, Markdown issue templates and GitHub issue-form YAML. The checks are Python 3 with PyYAML; nothing is built or deployed.

## Repository structure

```
profile/README.md                           the organization profile shown on github.com/contact-os
.github/ISSUE_TEMPLATE/bug.md               Bug template (type Bug)
.github/ISSUE_TEMPLATE/config.yml           issue chooser: blank issues allowed; contact links
.github/ISSUE_TEMPLATE/decision-needed.md   Decision needed template (type Task)
.github/ISSUE_TEMPLATE/epic.yml             Epic form (type Epic)
.github/ISSUE_TEMPLATE/feature.yml          Feature request form (type Feature)
.github/ISSUE_TEMPLATE/initiative.yml       Initiative form (type Initiative)
.github/ISSUE_TEMPLATE/work-item.md         Work item template (type Task)
.github/pull_request_template.md            default pull request template
.github/workflows/check.yml                 runs the tests and both checks on every pull request
scripts/check_templates.py                  checks the issue forms, templates and config.yml GitHub reads
scripts/check_links.py                      checks relative and web links in the Markdown files and templates
tests/test_check_templates.py               tests for both checks: each rule fires on a bad fixture, none on the good set
tests/fixtures/                             one folder of bad files per rule, and a good set
README.md                                   this file
SECURITY.md                                 organization security policy (the default for every repository)
SUPPORT.md                                  organization support page: where to get help (the default for every repository)
```

### Who owns which file

Four files are copies, written here by `scripts/org-templates.mjs` in `moraph-com/factory`. Change them in `moraph-com/factory`: a direct edit here is overwritten at the next sync.

- `.github/ISSUE_TEMPLATE/bug.md`
- `.github/ISSUE_TEMPLATE/decision-needed.md`
- `.github/ISSUE_TEMPLATE/work-item.md`
- `.github/pull_request_template.md`

Every other file is edited here.

## Getting started

Prerequisites: write access to `contact-os/.github` and the GitHub CLI (`gh`) or a browser.

```sh
gh repo clone contact-os/.github
cd .github
# edit a file this repository owns (see "Who owns which file"), then open a pull request
```

There is nothing to build. No environment variables or secrets.

### Running the checks locally

Needs Python 3 and PyYAML (`pip install pyyaml`, or `apt install python3-yaml`). From the repository root:

```sh
python3 -m unittest tests/test_check_templates.py   # the checks' own tests
python3 scripts/check_templates.py                  # check .github/ISSUE_TEMPLATE
python3 scripts/check_links.py                      # check the links (needs the network)
```

Changing a rule in `scripts/check_templates.py`? Add a folder under `tests/fixtures/` holding one file that breaks it, and a test that expects its error.

## Deployment

Changes take effect as soon as they reach `main`: the profile on https://github.com/contact-os updates at once, and the default templates apply to every repository without its own. This repository must stay **public** for GitHub to use it and show the profile. A repository with its own `.github/ISSUE_TEMPLATE/` folder or pull request template uses those instead.

## Related repositories

- [All contact-os repositories](https://github.com/orgs/contact-os/repositories) (the profile describes them).
- `contact-os/.github-private` (private): the members-only organization profile.

## Security

To report a vulnerability, follow [SECURITY.md](SECURITY.md); never use a public issue.

## License / ownership

Proprietary — © Caldrion LLC. All rights reserved.

<!-- factory:current-work -->

## Current work

What Moraph Factory's agents are working on in this repository, refreshed automatically (2027-01-01). Each issue holds the detail.

**In progress**

- [Find the next work in contact-os/.github](https://github.com/contact-os/.github/issues/25) (in progress)

<!-- /factory:current-work -->
