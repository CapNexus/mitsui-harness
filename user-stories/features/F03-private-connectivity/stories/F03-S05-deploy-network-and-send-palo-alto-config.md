---
id: F03-S05
feature: F3
title: Deploy the network to the POC account and send the Palo Alto configuration
tier: integrate
executor: mixed
owner: Venkat
repo: project-mep-AWS-Infrastructure
status: blocked
sow: D2
due: 2026-11-19
blocked_by: [DEP-07, DEP-05]
depends_on_stories: [F03-S01, F03-S02, F03-S03, F03-S04]
params: [vpc_cidr, onprem_cidrs, palo_alto_public_ip, palo_alto_routing_type]
human_gates: [InfoSec has the architecture summary before traffic opens, Matt Schiefelbein applies the configuration]
---

## Story

As Venkat (DevOps), I want the VPC, VPN and endpoints deployed with Mitsui's real values, once, by hand from a reviewed and merged Infrastructure commit, so that Matt can configure the Palo Alto and bring the tunnels up.

## Context

Task list Thu Nov 19 (Solution Architect creates the AWS side and sends the config file). Mitsui configures its side by Fri Nov 20. The first deployment is a one-time manual exception approved by Soma (see Decisions). F02-S09 remains the ongoing pipeline deployment path. InfoSec must have the architecture summary (DEP-05, sent Mon Nov 16) before traffic opens.

## Decisions (2026-12-02)

1. **One-time manual deployment.** On December 2, Soma approved it in Teams: "yes, one time manual deployment and testing before running as part of pipeline should be good." Venkat runs `cdk diff` and then `cdk deploy` by hand from the reviewed, merged Infrastructure commit. F02-S09 remains the ongoing pipeline deployment path.
2. **Config values.** At Infrastructure commit 8124d1a, `lib/config/poc.config.json` still contains placeholders. The real deployment values need a reviewed and merged Infrastructure PR. The scope of that PR is awaiting Soma's confirmation.
3. **Evidence Venkat collects.** The merged Infrastructure commit, POC account and region, the baseline KMS prerequisite check, the manual diff and deploy results, and the VPN resource IDs. Matt receives the Palo Alto configuration through his restricted OneDrive folder. The configuration file and pre-shared keys stay out of Git, evidence, chat, email and logs.
4. **Spend-limit SCPs.** On December 2, Soma confirmed by email that four spend-limit SCPs are attached through the project spend limit: BudgetsSpendLimitDenyBedrockUsage, BudgetsSpendLimitDenyLambdaUsage, BudgetsSpendLimitDenyNewWorkloads and BudgetsSpendLimitDenySageMakerUsage. They may block deployment or testing. Before deployment, confirm with Mitsui whether they block the planned work. The proposed $2,000 spend limit is for Mitsui to confirm and manage.
5. **Budget alerts.** Noah approved $1,000 per month for budget email alerts. Whether that value goes into the Infrastructure config PR is part of the scope question for Soma.

## Acceptance criteria

1. Given the real network values in a reviewed and merged Infrastructure commit, when Venkat runs `cdk deploy` by hand against the POC account (after a reviewed `cdk diff`), then the network, VPN and endpoint stacks deploy, and a second `cdk diff` shows no changes.
   - verify: `cdk diff` against the POC account shows no difference after the deployment.
2. Given the deployed VPN connection, when the Palo Alto configuration is generated for Mitsui's model and PAN-OS version, then it is sent to Matt through his restricted OneDrive folder.
   - verify: `npm run palo-alto-config` exits 0 and writes the file to a location outside the repository.
   - gate: Matt confirms receipt. The configuration file and pre-shared keys are not stored in Git, evidence, chat, email or logs.
3. Given InfoSec and change control, when traffic is about to open, then the architecture review status and any CAB ticket are recorded.
   - gate: Mike confirms in the RAID log that InfoSec has the architecture summary and that the CAB ticket (if needed) is approved.

## Dependencies

| ID | Type | What the story needs | Placeholder used until resolved |
|---|---|---|---|
| DEP-07 | A+D | Real network values and Mitsui's device configuration | None. Real values needed. |
| DEP-05 | C | InfoSec has reviewed the architecture | None. |

## Evidence

In `evidence/F03/deploy/`: the merged Infrastructure commit, POC account and region, the baseline KMS prerequisite check, the manual `cdk diff` and `cdk deploy` results, the second `cdk diff` showing no changes, and the VPN resource IDs. The config file and pre-shared keys are not stored.

## Status log

- 2026-11-19: created
- 2026-12-02: Soma approved a one-time manual deployment and testing before the pipeline path is used. F02-S09 was removed from depends_on_stories because the manual deployment does not need the pipeline; F02-S09 remains the ongoing deployment path. Story stays blocked on DEP-07 and DEP-05.
- 2026-12-03: Infrastructure PR #13 merged at `d3fdae8`. Venkat ran the pre-deployment diff for Poc-Kms and Poc-Network. Soma put both deployments on hold to avoid idle charges while Mitsui confirms its readiness.
