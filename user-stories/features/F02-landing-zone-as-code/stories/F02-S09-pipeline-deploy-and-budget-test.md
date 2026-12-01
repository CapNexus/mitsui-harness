---
id: F02-S09
feature: F2
title: Deploy the baseline through the pipeline and test the budget alert
tier: integrate
executor: mixed
owner: Venkat
repo: project-mep-AWS-Infrastructure
status: blocked
sow: D2
due: 2026-11-20
blocked_by: [DEP-25, DEP-26]
depends_on_stories: [F02-S02, F02-S03, F02-S04, F02-S07]
params: [repo_home_url, billing_contact_email, budget_monthly_usd]
human_gates: [Mitsui authorizes the CodeConnections app on its Git host, billing contact confirms the test alert]
---

## Story

As Venkat (DevOps), I want the pipeline connected to Mitsui's repository and deploying the baseline into the POC account, so that every POC resource comes from code and nothing is clicked in the console.

## Context

F2 criteria 3, 4 and 5. Task list Thu Nov 19 (pipeline skeleton, Budgets alert). The repository is `project-mep-AWS-Infrastructure` on `MEPUSA.ghe.com`: Noah Jackson confirmed on 2026-11-30 that both repositories stay there. Whether the pipeline source can use this GitHub Enterprise host is unverified (see below). The POC account is `166390307071`, reached through `CapNexusDeploymentRole` (RAID D-15). It is also the Identity Center delegated admin account. It is the deployment target for the baseline and the project. Blank Canvas `108953016877` is not used.

## Source integration and deployment option (planning, 2026-12-01)

**Source compatibility is unverified (RAID I-12).** AWS documents CodeConnections
support for GitHub Enterprise Cloud with data residency (`*.ghe.com`), but warns that
not every AWS service that uses CodeConnections supports that provider type yet
([Create a connection to GitHub Enterprise Cloud with data residency](https://docs.aws.amazon.com/dtconsole/latest/userguide/connections-create-ghec-dr.html)).
`MEPUSA.ghe.com` is such a host. Whether the existing CodePipeline CodeConnections
source (F02-S02, and F02-S12 in the Code repository) works with `MEPUSA.ghe.com` in
us-east-1 is not verified. It is neither confirmed nor ruled out. Confirmation needs
explicit AWS confirmation or an authorized source-fetch test; that test is not run in
this planning change. The existing pipeline code stays as it is.

**Proposed option: GitHub Actions OIDC deployment (RAID D-16).** Because the source
integration is unverified, a GitHub Actions deployment that assumes an AWS role through
OIDC is proposed. It is an option only. It is not approved, not mandatory and not
implemented, and the architecture decision belongs to Soma. Proposed trust constraints,
to be finalized only after verification:

| Constraint | Proposed value |
|---|---|
| Issuer | `https://token.actions.mepusa.ghe.com` (expected default for the enterprise; to be verified) |
| Audience | `sts.amazonaws.com` |
| Repository | `MEPUSA/project-mep-AWS-Infrastructure` |
| Ref | `refs/heads/main` |
| Environment | `poc`, protected: deployment restricted to `main` and the intended human approval |

Before the trust policy is finalized, verify the enterprise's actual issuer
configuration and the actual `sub` claim format, including any immutable repository or
owner IDs it contains. Do not guess IDs, and do not build `sub` by concatenating the
branch and environment.

What AWS documents (checked 2026-12-01): the
[AWS STS service authorization reference](https://docs.aws.amazon.com/service-authorization/latest/reference/list_sts.html),
and its programmatic version (`https://servicereference.us-east-1.amazonaws.com/v1/sts/sts.json`),
list the condition keys `token.actions.${Domain}.ghe.com:repository`,
`token.actions.${Domain}.ghe.com:ref` and `token.actions.${Domain}.ghe.com:environment`
as String keys for `sts:AssumeRoleWithWebIdentity`. The same list also has
`repository_id`, `repository_owner_id`, `enterprise_id`, `actor`, `actor_id`,
`job_workflow_ref` and `workflow`.

What is not verified: that Mitsui's enterprise uses the default issuer
`https://token.actions.mepusa.ghe.com` (so that `${Domain}` is `mepusa`), the actual `sub`
format, the repository and owner IDs, and whether the `poc` environment and its
protection rules exist. These come from Mitsui's GHE.com configuration and must be
checked there. See also the
[GitHub OIDC reference](https://docs.github.com/en/enterprise-cloud@latest/actions/reference/security/oidc).

**Open OIDC dependency: Mitsui RCP assessment (RAID I-13).** Mitsui must confirm whether
an applicable organization resource control policy (RCP) restricts
`sts:AssumeRoleWithWebIdentity` for this provider, and whether an exception is needed.
CapNexusDeploymentRole previously needed an RCP exception (reported by Venkat,
2026-12-01). That is not evidence about OIDC: it is not assumed that OIDC needs an
exception, or that one is granted.

**Follow-up outside this story (RAID I-14).** If the deployment architecture changes,
assess the Code repository's pipeline (F02-S12) separately. Its `BaselineReady` gate
requires the latest baseline pipeline execution to have succeeded and reads the baseline
SSM values; the replacement delivery flow must keep equivalent gate behavior. That
assessment and any rework are not part of S09.

Acceptance criterion 1 below is written for the CodeConnections source. It stays as
written until Soma's decision; if the OIDC option is chosen, the criterion is revised in
a planning change.

## Confirmed facts (recorded 2026-12-01)

- **Repository home.** Noah Jackson confirmed on 2026-11-30 that both existing
  repositories, `project-mep-AWS-Infrastructure` and `project-mep-AWS-Code`, stay on
  `MEPUSA.ghe.com`. This settles where the code lives. DEP-25 stays open for the
  pipeline source decision (D-16). If CodePipeline is selected, it also needs source
  verification (RAID I-12) and Mitsui's CodeConnections connection approval.
- **Billing contact.** `IT.Procurement@mitsui-ep.com` (`billing_contact_email`). DEP-26
  stays open: the monthly budget amount is now set (`budget_monthly_usd` = 450, Soma's
  decision on the 2026-12-01 call), but Mitsui's budget approval is not recorded. Mitsui
  has not answered which budget-deny SCPs are attached or what their thresholds are.
- **CDK bootstrap.** The `CDKToolkit` stack reached `CREATE_COMPLETE` in account
  `166390307071`, us-east-1, on 2026-11-30, as shown in CLI output supplied by Venkat.
  This confirms the bootstrap only. Baseline/project deployment and deployment-pipeline
  execution are not verified by this bootstrap evidence.
- **Project tag.** Soma confirmed `mep-wda-poc` as the project tag on the 2026-12-01 call.
  It is not a formal Mitsui accounting code. Venkat originally selected it as the
  cost-center tag value. The tag config fields are not in `config/parameters.md`, and
  `tag_cost_center` still holds `TBD` in both repositories; changing it is a separate
  config change.

## Planning clarifications (2026-12-01)

- **Schedule.** The due date 2026-11-20 has passed. S09 needs rescheduling; no
  replacement date has been agreed, so the `due` field is left as it is.
- **F02-S07.** S09 keeps its dependency on F02-S07, which is `blocked` on DEP-02
  (`in-progress`). DEP-02 is not listed in S09's `blocked_by`, but it applies through
  S07: S09 cannot be done until S07 is done or Soma changes the dependency.
- **Live `cdk diff` (criterion 2).** Agents never run it, and the credential-free GitHub
  Actions CI (F02-S14, F02-S15) is built to reject it. With the current design, Venkat
  runs it by hand with deployment credentials for account `166390307071` after the
  pipeline run, and saves the output as evidence. If Soma selects the OIDC option
  (D-16), a job in an approved deployment workflow, in the protected `poc` environment,
  may run it instead. That workflow does not exist yet.
- **KMS check helper (criterion 3).** S09 changes `project-mep-AWS-Infrastructure`, so the
  helper follows that repository's standards, not the planning repository's Bash
  checkers. It is TypeScript at `scripts/check-kms-usage.ts`, with the story header
  comment and the structured JSON logger. It makes read-only AWS calls, exits non-zero
  on any finding, and writes a dated JSON evidence file to `evidence/F02/pipeline/` in
  the Infrastructure repository. That default directory is the same pattern as
  F02-S05's `evidence/F02/teardown/`. Unit tests mirror it under `test/scripts/` with
  fake AWS responses. The rules require an npm script before the helper is used
  (commands_scripts-1), and the `scripts` section of `package.json` is protected by the
  validator. Adding it needs a human-unlocked harness change (open decision). Venkat
  runs the helper against the account; agents and CI do not.
- **`codeconnections_connection_arn`.** Needed only if Soma keeps the CodePipeline source
  (D-16). It is not added to `params`; if CodePipeline is selected, it becomes a required
  parameter of this story.
- **Baseline contract (F02-S13).** S13 publishes the `/mep/baseline/*` SSM parameters and
  depends on F02-S03, F03-S02 and F03-S04. It is `ready` in this checkout; completion
  and deployment evidence are not recorded. S09 deploys the KMS, logging and budget
  baseline and does not need the
  contract, so S13 is not added to S09's dependencies. Adding it would make S09 wait on
  the network stories, and F03-S05 already depends on S09. ADR 0002 ("Order") requires
  Infrastructure to deploy before Code. The contract is therefore published by deploying
  S13 through the baseline delivery flow after S09 has established it, and before the
  first Code deployment. The Code pipeline's `BaselineReady` gate enforces this at deploy
  time by reading the parameters (RAID I-14).

## Acceptance criteria

1. Given Mitsui's repository, when the CodeConnections connection is created and authorized, then its status is AVAILABLE and a push to the main branch starts the pipeline.
   - verify: `aws codeconnections get-connection` shows `AVAILABLE`, and the pipeline execution history shows a run for the pushed commit.
   - gate: a Mitsui Git administrator authorizes the connection app.
2. Given the bootstrapped POC account, when the pipeline runs, then the baseline stacks (KMS, logging, budget) deploy with no manual step, and a second run makes no changes.
   - verify: `cdk diff` against the POC account shows no difference after the run. Run by Venkat with deployment credentials, or by an approved deployment workflow if D-16 selects one; never by an agent or the credential-free CI.
3. Given the deployed key, when Secrets Manager and log groups in the account are listed, then each uses the customer-managed key.
   - verify: the TypeScript helper `scripts/check-kms-usage.ts` (Infrastructure repository) exits 0 and writes its dated JSON evidence to `evidence/F02/pipeline/`. Helper is created by this story.
4. Given the deployed budget, when a test notification is sent, then the billing contact receives it.
   - gate: the billing contact confirms receipt. Screenshot or reply saved as evidence.

## Dependencies

| ID | Type | What the story needs | Placeholder used until resolved |
|---|---|---|---|
| DEP-25 | A+D | Repository home and, only if CodePipeline is selected (D-16), CodeConnections connection approval. Repository home confirmed (`MEPUSA.ghe.com`, Noah Jackson, 2026-11-30); pipeline source decision still open | `repo_home_url` (set); `codeconnections_connection_arn` only if CodePipeline is selected |
| DEP-26 | C+A | Budget approval, amount and billing contact. Billing contact set; monthly amount set (450 USD, Soma, 2026-12-01 call); Mitsui budget approval and budget-deny SCP attachments and thresholds unanswered | `budget_monthly_usd` (set), `billing_contact_email` (set) |
| DEP-02 (through F02-S07) | D+B | F02-S07 done | none |

Open items not yet in the dependency register (its checker accepts only DEP-01 to
DEP-29), tracked in the RAID log:

| RAID | Type | What the story needs | Status |
|---|---|---|---|
| I-12 | C+D | Only if CodePipeline is selected (D-16): confirmation that the CodePipeline CodeConnections source works with `MEPUSA.ghe.com` in us-east-1, through explicit AWS confirmation or an authorized source-fetch test. RAID I-12 also stays open separately for the existing Code pipeline (F02-S12) | open |
| I-13 | C | Mitsui's RCP assessment for `sts:AssumeRoleWithWebIdentity` with the GitHub Actions OIDC provider, and whether an exception is needed (only if the OIDC option is chosen) | open |
| D-16 | E | Soma's decision on the deployment option: existing CodePipeline source or GitHub Actions OIDC | open |

## Evidence

Pipeline run link, `cdk diff` output, KMS check output and the budget alert confirmation, in `evidence/F02/pipeline/`.
That directory is in `project-mep-AWS-Infrastructure`, the repository this story changes, following F02-S05's `evidence/F02/teardown/`.

## Status log

- 2026-11-19: created
- 2026-11-30: POC account is `166390307071` (RAID D-15). Blank Canvas `108953016877` is not used.
- 2026-12-01: recorded that CodePipeline source compatibility with `MEPUSA.ghe.com` is unverified (RAID I-12), the proposed GitHub Actions OIDC option and its trust constraints pending Soma's decision (RAID D-16), the open Mitsui RCP assessment (RAID I-13) and the F02-S12 follow-up (RAID I-14). No OIDC, deployment or source-fetch verification has been done.
- 2026-12-01: recorded Noah Jackson's 2026-11-30 repository-home confirmation, the billing contact, the 2026-11-30 CDK bootstrap (bootstrap only) and the cost-center tag status, and verified the documented GHE.com STS condition keys. Added planning clarifications for S07, live `cdk diff`, the KMS helper, the conditional connection ARN and the S13 contract. Needs rescheduling; no new due date agreed. Still blocked.
- 2026-12-01: recorded Soma's decisions from the 2026-12-01 call: monthly budget amount 450 USD (`budget_monthly_usd` set) and `mep-wda-poc` confirmed as the project tag (not a formal Mitsui accounting code). DEP-26 stays open for Mitsui's budget approval and the budget-deny SCP answers. D-16 is still pending; S09 is still blocked.
