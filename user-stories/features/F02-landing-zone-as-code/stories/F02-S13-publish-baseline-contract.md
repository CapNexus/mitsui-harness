---
id: F02-S13
feature: F2
title: Publish the baseline contract for the Code repository
tier: build
executor: agent
owner: Venkat
repo: project-mep-AWS-Infrastructure
status: done
sow: D2
due: 2026-11-24
blocked_by: []
depends_on_stories: [F02-S03, F03-S02, F03-S04]
params: [aws_home_region]
human_gates: [Soma approves any change to the contract table in ADR 0002]
---

## Story

As Venkat (DevOps), I want the baseline to publish the values the project needs as SSM parameters under `/mep/baseline/`, so that `project-mep-AWS-Code` can deploy on top of it without knowing or changing how the baseline is built.

## Context

ADR `user-stories/docs/0002-repo-structure-and-roles.md`, "The baseline contract". The parameters are plain `String`/`StringList` SSM parameters in the POC account, home Region. They hold IDs and ARNs only, never secrets. The Identity Center values (`/mep/baseline/identity/*`) are published as `pending` by this build. The real values arrive later through F06-S03, F06-S04 and F06-S05 (see Decisions), and until then Code stacks that need them fail at deploy with a clear message.

Out of scope: consuming the parameters (F02-S12 and later Code stories).

## Decisions

Decided 2026-12-02 (planning clarification; Soma approval of any later contract change is still required):

1. **Scope.** Publish the eight existing ADR 0002 contract entries, no more. The six network and KMS values reference their existing resources (F03-S02, F03-S04, F02-S03). Both identity values are published as `pending` in this build.
2. **Identity values.** F06-S03 supplies the Identity Center instance ARN. When available, it is passed in through a deployment-time reference so synth stays offline. F06-S04 defines the trusted token issuer and supplies its resource reference. F06-S05 deploys it for Mitsui. The same two SSM parameters receive the real values later. The story dependencies and the config registry are unchanged.
3. **Extra names.** `/mep/baseline/skeleton-version` (F02-S02) is the single pre-existing non-contract marker. Its existing tests stay. The contract check fails on any other extra name, any missing name, and any duplicate.
4. **Standalone CI.** Infra CI runs without the parent repository. A committed fixture, following the Code repo pattern (`test/fixtures/adr-0002-baseline-contract.md`), holds the contract rows. Tests assert the synthesized names, types and value references against it. During F02-S13 an automated offline comparison also checks the fixture rows against the actual parent ADR 0002 table. Its result goes into the implementation PR evidence.
5. **Placement and types.** Parameters are published in existing stacks, each network or KMS parameter next to its resource. The DMS and tools subnet parameters synthesize as `StringList`, and each list references the correct subnet IDs (DMS subnets for `subnets/dms`, tool subnets for `subnets/tools`). The other six parameters are `String`. The two identity placeholders go in an existing stack.
6. **Change control.** Soma approves any change to a contract name or meaning. Such a change needs a linked parent ADR update and the affected Infra and Code PRs. This story implements the existing table only.

Open item (outside the eight entries): F04-S02 needs the Secrets Manager endpoint DNS name. It is not in the contract. Resolution needs a Soma-approved contract change, or another agreed route, before F04-S02 relies on it.

## Acceptance criteria

1. Given the baseline stacks, when synthesized, then there is one SSM parameter for every row of the ADR 0002 contract table, with exactly that name, and each value references the resource that creates it (no literals except `pending`).
   - verify: CDK assertion test compares the synthesized parameter names with the committed fixture of the ADR 0002 table and fails on any missing, duplicate or extra name, except `/mep/baseline/skeleton-version`; it also asserts each value reference (only the two identity values may be the literal `pending`).
   - verify: an offline comparison of the fixture rows against the parent ADR 0002 table passes, and its output is attached to the PR.
2. Given the parameters, when their types are checked, then subnet lists are `StringList` and all others are `String`, and none is a `SecureString`.
   - verify: the same assertion test checks the types, and that the DMS and tools lists reference the DMS and tool subnet IDs respectively.
3. Given a change to a parameter name or meaning, when the PR is opened, then the ADR 0002 table is updated in the parent repository in the same change set.
   - gate: Soma approves the contract change in the PR.

## Dependencies

None beyond the stories it depends on.

## Evidence

The PR in `project-mep-AWS-Infrastructure`, its passing assertion test, and the output of the offline fixture-versus-ADR comparison.

## Status log

- 2026-11-19: created (ADR 0002 purpose split: baseline contract)
- 2026-12-02: planning clarification added (Decisions section: eight entries, pending identity values, fixture check, placement); status stays ready
- 2026-12-02: done (approved in Studio)
