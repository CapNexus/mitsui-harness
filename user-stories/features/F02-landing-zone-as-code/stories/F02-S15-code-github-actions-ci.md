---
id: F02-S15
feature: F2
title: Add GitHub Actions validation for the Code repository
tier: build
executor: agent
owner: Venkat
repo: project-mep-AWS-Code
status: done
sow: D2
due: 2026-12-01
blocked_by: []
depends_on_stories: [F02-S12]
params: []
human_gates: []
---

## Story

As Venkat (DevOps), I want pull requests and pushes to main in
`project-mep-AWS-Code` to run the existing validation commands through GitHub
Actions, so that project changes have a repeatable CI check before the live
deployment work in F02-S09.

## Context

The November 30 delivery sequence is Infrastructure CI, then Code CI, followed
by live deployment integration. F02-S14 is merged in the Infrastructure repository
and its hosted PR and main checks passed. That is a reference implementation,
not evidence that a workflow has run in the Code repository.

The Code checkout reported on November 30 is `41c5423` from F02-S12. It has
`.nvmrc` set to Node 20, a committed lockfile, and scripts for formatting, lint,
type checking, tests with coverage, synthesis and teardown. No GitHub Actions
workflow was found in that checkout. The due field is the current CI planning
target, not a newly agreed customer deadline.

F02-S12's app uses placeholder configuration for offline synthesis. Its baseline
lookup produces deployment-time SSM references; its live baseline gate is part of
the synthesized deployment pipeline. Confirm this against the current Code source
during analysis. Do not run the live gate, change placeholders to real values or
introduce synth-time AWS lookups to make CI pass.

Read `HARNESS.md`, `.kiro/steering/project-context.md` and
`.kiro/steering/engineering-standards.md` before planning. Use the normal Harness
test-first workflow. This is not a scaffold story; scaffold unlock stays off.

Apply the F02-S14 lessons: preserve the current Code repository scripts, including teardown, use typed YAML guards that pass strict lint, and verify hosted CI with the Node version from `.nvmrc`.

CDK bootstrap in account 166390307071 / us-east-1 completed on November 30.
It is separate from this credential-free CI workflow. F02-S09 owns the live
OIDC/deployment work and any changes needed to its existing CodePipeline/
CodeConnections criteria. Do not change S09 in this story.

Out of scope: AWS authentication or deployments, OIDC and IAM changes, executing
teardown or the live baseline gate, VPC work, repository settings, branch
protection, changes to the existing CodePipeline, application/configuration
changes, Infrastructure repository changes, and protected toolchain changes.

## Implementation decisions

Use a standalone `.github/workflows/ci.yml` in the Code repository. It must not
fetch the Harness repository or require either sibling repository.

Use the action pins and runner settings already exercised by Infrastructure
F02-S14. Keep the version comments; do not replace full SHAs with moving tags.

| Action | Version comment | Full commit SHA |
|---|---|---|
| `actions/checkout` | `v7.0.1` | `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| `actions/setup-node` | `v7.1.0` | `949feb2413d6458794dcd2491c4babbbce0c15c1` |

Use `runs-on: ubuntu-24.04`, `timeout-minutes: 30`,
`node-version-file: .nvmrc`, only `contents: read` permissions and
`persist-credentials: false` for checkout. Omit optional concurrency settings.
The checkout action may use the automatically supplied repository-scoped token;
no PAT or explicit `secrets.*` reference is needed.

Run these commands as separate required validation steps in this order:

1. `npm ci --no-audit --no-fund`
2. `npm run format:check`
3. `npm run lint`
4. `npm run build`
5. `npm test`
6. Offline `npm run synth`, using the command below with `shell: bash`.

Match the canonical validator's offline synth environment:

```bash
env -u AWS_PROFILE -u AWS_DEFAULT_PROFILE \
  -u AWS_ACCESS_KEY_ID -u AWS_SECRET_ACCESS_KEY -u AWS_SESSION_TOKEN \
  AWS_EC2_METADATA_DISABLED=true AWS_CONFIG_FILE=/dev/null \
  AWS_SHARED_CREDENTIALS_FILE=/dev/null npm run synth
```

Use the existing commands and ordinary Actions failure handling. No
`continue-on-error`, skipped validation steps or shell constructs that mask
failure. Do not execute `teardown`, `baseline-gate`, `cdk bootstrap`,
`cdk deploy`, `cdk destroy` or credential-dependent `cdk diff`.

The builder may add the exact direct development dependency `yaml@2.9.1`
for workflow tests and update the lockfile for that dependency. Preserve other
dependency resolutions unless an actual necessary dependency change is explained.
Do not rely on a transitive parser. Parse YAML 1.2, reject malformed YAML and
duplicate keys, and narrow parsed `unknown` with typed guards. Follow the existing
strict ESLint rules without new suppressions or `any`.

Preserve the existing `scripts` and `jest` package sections, including
`teardown`, and all protected Jest/ESLint/Prettier/TypeScript configuration.
Preserve the Code repository's existing coverage collection, including
`scripts/`, and its existing 80% thresholds. Do not copy a hard-coded
Infrastructure package snapshot or change production code to accommodate tests.
Keep workflow tests and helpers under `test/`.

Reference: [GitHub workflow triggers](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow)
and [secure workflow use](https://docs.github.com/en/actions/reference/security/secure-use).

## Acceptance criteria

1. Given a standalone Code checkout, when the workflow is inspected, then it
   runs on pull requests targeting `main` and pushes to `main`, without path
   filters or `pull_request_target`.
   - verify: YAML-aware tests check both events and branch filters and reject
     incorrect triggers or filters that skip changes.

2. Given the validation job, when it runs, then it uses `.nvmrc` and the
   committed lockfile, runs all six required checks in the stated order, and
   fails normally when any required command fails.
   - verify: tests reject missing checks, changed order and failure masking;
     the Code validator runs the unchanged package scripts with coverage.

3. Given its permissions and commands, when checked, then the workflow has only
   `contents: read`, does not persist checkout credentials, contains no AWS
   authentication, OIDC, secrets or deployment/teardown execution, and uses the
   stated offline synth environment.
   - verify: tests reject expanded permissions, authentication steps, secret
     references, disallowed commands and weakened credential isolation.

4. Given checkout and Node setup, when checked, then actions use the stated full
   SHAs, the runner is `ubuntu-24.04`, and the timeout is 30 minutes.
   - verify: tests reject unpinned or different action references and missing
     runner/timeout settings.

5. Given workflow tests, when meaningful invalid fixtures are exercised, then
   each reports the relevant defect rather than passing because a different
   unrelated check failed.
   - verify: focused test output covers malformed YAML/duplicate keys and the
     trigger, command, permission, pin and offline-synth constraints. Do not
     build a custom Actions interpreter or target an arbitrary test count.

6. Given the completed change, when the canonical Harness validator runs for
   `project-mep-AWS-Code`, then all stages pass, protected configuration and
   existing application/baseline/teardown behavior remain intact, and the README
   explains triggers, commands, offline synthesis and hosted-run verification.
   - verify: full validator exits 0; review the scoped diff. Before completion,
     retain evidence of a successful Code PR run and a successful post-merge
     `main` run for the merged commit.

## Dependencies

F02-S12 supplies the Code toolchain and offline app. No real account values,
billing contact, VPC, baseline SSM parameters or AWS credentials are needed for CI.

Hosted execution still depends on Actions being enabled and the required runner
and actions being allowed for this Code repository. Infrastructure's success is
precedent, not proof of a Code hosted run.

## Evidence

Code implementation PR, test and canonical-validator output, and observed hosted
PR/main run links. Keep local validation, hosted CI, and AWS deployment evidence
distinct. Record only actual approvals and outcomes.

The Harness planning change adds this story and its F2 feature-table row.
The implementation changes only the Code repository. Update its Harness submodule
pointer and completion status only after review, merge and a successful main run.

## Status log

- 2026-11-30: prepared for Code CI following F02-S14; implementation and hosted
  verification are pending.
- 2026-12-01: done. Soma merged [Code PR #2](https://mepusa.ghe.com/MEPUSA/project-mep-AWS-Code/pull/2) as commit `5d8f8b887a8b2db64e8043aaaaa8332a209a3f57`; Harness pins the Code submodule to this commit. Venkat supplied two hosted CI run links, and screenshots show the PR #2 CI run passed in 3m15s and the post-merge `main` CI run passed in 3m5s for commit 5d8f8b8: [run 407688166](https://mepusa.ghe.com/MEPUSA/project-mep-AWS-Code/actions/runs/407688166) and [run 407647876](https://mepusa.ghe.com/MEPUSA/project-mep-AWS-Code/actions/runs/407647876). These links are user-supplied evidence; they were not retrieved or checked through the GitHub API, and the mapping of each link to its trigger has not been independently confirmed. This records hosted CI only: no AWS deployment, OIDC, live baseline gate or teardown was run or verified.
