---
id: F02-S14
feature: F2
title: Add GitHub Actions validation for the Infrastructure repository
tier: build
executor: agent
owner: Venkat
repo: project-mep-AWS-Infrastructure
status: done
sow: D2
due: 2026-11-30
blocked_by: []
depends_on_stories: [F02-S02]
params: []
human_gates: []
---

## Story

As Venkat (DevOps), I want pull requests and pushes to main in
`project-mep-AWS-Infrastructure` to run the existing validation commands through
GitHub Actions, so that infrastructure changes have a repeatable CI check before
the live deployment work in F02-S09.

## Context

The November 30 delivery direction is to provide CI/CD for Infrastructure first,
then the Code repository. F02-S02 supplied the Infrastructure toolchain and CDK
pipeline skeleton. This story adds the GitHub Actions CI workflow only.

Use the current Infrastructure `package.json`, `.nvmrc` and committed
`package-lock.json`. The required validation commands and offline synth behavior
come from the parent `scripts/validate.sh`; the workflow must work from a
standalone Infrastructure checkout without fetching the Harness repository.

Read `HARNESS.md`, `.kiro/steering/project-context.md` and
`.kiro/steering/engineering-standards.md` when planning. The canonical validator
protects the existing Jest, ESLint, Prettier and TypeScript configuration and the
`scripts` and `jest` sections of `package.json`. This is not a scaffold story.
Use the existing toolchain and normal test-first Harness workflow.

F02-S09 remains the live integration story, with its unresolved account, access
and budget requirements. Its CodeConnections-specific criteria require a
separate planning update for the Actions deployment approach. This story does
not resolve those requirements or change F02-S09's status or criteria.

Out of scope: deployment workflows, AWS/OIDC roles, repository or enterprise
settings, branch protection, changes to the existing CodePipeline or CDK app,
Code repository changes, and changes to protected validation configuration.

## Implementation decisions

Use these official action release commits, verified on 2026-11-30. Pin the full
SHA in each `uses:` entry and retain the version in a comment.

| Action | Release | Full commit SHA |
|---|---|---|
| `actions/checkout` | `v7.0.1` | `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| `actions/setup-node` | `v7.1.0` | `949feb2413d6458794dcd2491c4babbbce0c15c1` |

Sources: [checkout release](https://github.com/actions/checkout/releases/tag/v7.0.1)
and [setup-node release](https://github.com/actions/setup-node/releases/tag/v7.1.0).
The actions' internal JavaScript runtime is separate from the project Node
version: continue to use `node-version-file: .nvmrc` and do not upgrade the
project toolchain in this story.

The builder may add `yaml` at exact version `2.9.1` as a direct development
dependency for the workflow tests and update `package-lock.json` accordingly.
Do not rely on an undeclared transitive parser dependency. The protected
`scripts` and `jest` sections of `package.json` and the existing toolchain
configuration must remain unchanged.

Parse workflow YAML as YAML 1.2, preserve `on` as a string key, and reject syntax
errors and duplicate mapping keys. Use the parser rather than regex-only YAML
checks. Sources: [yaml release](https://github.com/eemeli/yaml/releases/tag/v2.9.1)
and [yaml 2 documentation](https://eemeli.org/yaml/).

Soma's approval of this story, recorded in its PR or linked chat confirmation,
is required before implementation. Read-only analysis may run while he reviews.
Do not record approval until it has actually been received.

### Settled decisions from the November 30 review

**Authorization record.** Venkat supplied the November 30 call record in which
Soma asked him to proceed with CI/CD setup and report the results. This meeting
note records that verbal go-ahead for this story's existing offline CI scope;
it does not claim formal GitHub PR approval, confirmation of a deployment
account, or verified AWS deployment permissions. The earlier pending-approval
status entry predates that call. Live AWS setup remains outside S14.

**Offline synthesis.** Use this command as the synth step's `run:` value, with
`shell: bash`. Unset variables rather than replacing them with empty values.
The workflow test checks each unset name and each fixed environment value.

```bash
env -u AWS_PROFILE -u AWS_DEFAULT_PROFILE \
  -u AWS_ACCESS_KEY_ID -u AWS_SECRET_ACCESS_KEY -u AWS_SESSION_TOKEN \
  AWS_EC2_METADATA_DISABLED=true AWS_CONFIG_FILE=/dev/null \
  AWS_SHARED_CREDENTIALS_FILE=/dev/null npm run synth
```

**Workflow defaults.** Use `pull_request` targeting `main` and `push` to `main`,
without path filters. Use `runs-on: ubuntu-24.04`, `timeout-minutes: 30`, only
`contents: read` permission and `persist-credentials: false`. Omit optional
concurrency configuration. Keep the action SHAs above, `.nvmrc` and the command
order in acceptance criterion 2. No AWS authentication, OIDC, secret references
or deployment steps belong in this workflow. The runner label is listed in the
[GitHub-hosted runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners);
its availability in Mitsui's enterprise remains a rollout check.

**Tests and dependency changes.** Treat parsed YAML as `unknown` and narrow it
with typed guards before inspecting fields. Check parser errors and duplicate
keys. Include meaningful invalid fixtures for the constraints in the acceptance
criteria; do not weaken lint, use `any` or build a custom Actions interpreter.
Keep tests under `test/` and leave the existing production coverage collection
and 80% thresholds unchanged. Tests themselves need not be added to coverage.
Add the direct parser dependency with
`npm install --save-dev --save-exact yaml@2.9.1`, commit the updated lockfile and
check that existing dependency versions have not changed unnecessarily. Preserve
all protected configuration and the `scripts` and `jest` package sections.

**Planning and rollout.** The Harness planning PR adds S14 to the F2 story table;
a separate story is not needed for that documentation row. The Infrastructure
builder changes only its target repository. Leave F02-S09 unchanged in S14;
its Actions deployment criteria and unresolved account, access and budget
requirements are a separate planning update. README evidence must distinguish
local validation from hosted execution. Until a real run is observed, state that
hosted Actions execution is unverified; confirm enterprise Actions policy,
runner availability and the first run during rollout. Do not replace the existing
CodePipeline or change its permissions in this CI story.

## Acceptance criteria

1. Given a standalone Infrastructure checkout, when the workflow definition is
   inspected, then `.github/workflows/ci.yml` validates pull requests targeting
   `main` and pushes to `main`, without path filters that could skip a change.
   It does not use `pull_request_target`.
   - verify: a Jest test parses the workflow and checks both events, their branch
     filters and the absence of path filters and `pull_request_target`.

2. Given the validation job, when it runs, then it uses the Node version from
   `.nvmrc` and runs `npm ci --no-audit --no-fund`,
   `npm run format:check`, `npm run lint`, `npm run build`, `npm test` and
   `npm run synth` in that order. Each is a required step; a failure prevents
   later validation steps from running and makes the job fail. Existing coverage
   thresholds remain enforced.
   - verify: workflow tests check command order and reject missing test/synth
     steps, `continue-on-error`, masked command failures and unconditional
     downstream validation. Use normal Actions step failure handling, not a
     custom workflow runner.

3. Given the workflow's permissions and steps, when checked, then it grants only
   `contents: read`, does not persist checkout credentials, requests no OIDC
   token, references no AWS credentials or secrets, and performs no AWS
   deployment. Checkout may use its automatically supplied, repository-scoped
   read-only GitHub token with `persist-credentials: false`; no PAT or explicit
   `secrets.*` reference is needed. Synthesis disables metadata credentials and clears AWS credential
   and profile sources in the same way as the canonical validator.
   - verify: workflow tests check permissions, checkout settings and the offline
     synth environment, and reject AWS authentication/deployment steps or secret
     references.

4. Given a clean checkout with the story changes, when the Harness validator runs
   for `project-mep-AWS-Infrastructure`, then all stages pass with the existing
   placeholder configuration. Official actions use the exact release SHAs in
   Implementation decisions; the job uses a GitHub-hosted Linux runner and has
   an explicit timeout.
   - verify: workflow tests validate these constraints and reject invalid fixture
     workflows; the full `scripts/validate.sh` run with
     `HARNESS_TARGET_REPO=project-mep-AWS-Infrastructure` exits 0.

## Dependencies

F02-S02 supplies the existing toolchain. No confirmed AWS account, deployment role,
CodeConnections ARN or billing contact is needed to build and test this workflow.

Hosted execution still depends on Mitsui's Actions policy and runner availability.
Confirm those during rollout; do not infer them from repository access.

## Evidence

The Infrastructure PR, passing Harness validator output and workflow test results.
The README explains triggers, commands, offline operation and how a person checks
the first Actions run. Include a hosted run link if actually observed; otherwise
state explicitly that hosted execution is not yet verified and carry its rollout
check into F02-S09 preparation. Local validation is not evidence of deployment or
of a successful hosted Actions run.

## Status log

- 2026-11-30: created for Infrastructure CI preparation; live deployment remains in F02-S09.
- 2026-11-30: pinned official actions, allowed the test parser and recorded the pre-build story approval requirement; approval is pending.
- 2026-11-30: recorded Venkat's report of Soma's verbal CI/CD go-ahead and consolidated the analysis decisions; hosted execution remains unverified.
- 2026-11-30: done (approved in Studio)
- 2026-11-30: Soma approved and merged [Infrastructure PR #6](https://MEPUSA.ghe.com/MEPUSA/project-mep-AWS-Infrastructure/pull/6). Hosted ci #3 (push to main) passed for commit f18ade318f4709a9aa087852e447b2190f808b6a; Harness pinned to this commit.
