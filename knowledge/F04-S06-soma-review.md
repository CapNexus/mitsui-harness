# F04-S06 review items for Soma

Status: draft for review, 2026-12-04. Prepared for Soma (solution architect). Nothing here is decided.
The story file and its acceptance criteria are unchanged. Approver, date and decision are left blank for Soma.

Story: `user-stories/features/F04-daily-data-copy/stories/F04-S06-row-count-check.md` (repo `project-mep-AWS-Code`, owner Venkat).
Plan: `project-mep-AWS-Code/plans/F04-S06-row-count-check.md` (decision 1, decision 2, open question 1).

## Item 1. Acceptance criterion 3 deviation (`stopped` is treated as success)

**Story text.** "Given a DMS task that ended with status `failed` or `stopped`, when the check runs, then it publishes `LoadSucceeded = 0` without loading or comparing."

**Implementation.** `lib/rowcount/task-status.ts` (`classifyReplication`):

| DMS replication state | Check result |
|---|---|
| `failed` | failure, `LoadSucceeded = 0`, `task_failed` rows, no statistics read, no count run |
| `stopped` with a stop reason containing `FULL_LOAD_ONLY_FINISHED` | treated as completed, compared normally |
| `stopped` with any other reason | failure, same as `failed` |
| any other status (`running`, `starting`, ...) | failure, same as `failed` |
| `notBefore` given and the full load finished earlier or at an unknown time | failure (stale) |

**Why it deviates.** A DMS Serverless replication of type `full-load` ends in status `stopped` when it succeeds. Applying the story literally fails every good load, so `LoadSucceeded` would never be 1 and acceptance criterion 1 could not be met.

**Basis and risk.** The `stopped` plus `FULL_LOAD_ONLY_FINISHED` behaviour is an assumption taken from the DMS documentation. It has not been observed in the sandbox. If DMS reports a different status or stop reason, every load is reported as a failure. The check fails safe, never reports a bad load as good.

**Also differs from the story.** For a failed task the story says "without loading or comparing". The implementation does not load or compare, but it still writes `task_failed` rows to `wda_meta.load_runs` and publishes both metrics, so the failure is visible and counts in the streak.

**Decision needed from Soma.**
1. Approve reading criterion 3 as "`failed`, or `stopped` for any reason other than a finished full load". Yes / No: ____
2. If yes, the story wording needs a person to amend it. Not done here. Owner: ____
3. Venkat confirms the real status and stop reason in the sandbox run (plan item 12) before this is relied on. Evidence: ____

## Item 2. Source `COUNT(*)` is not built, and needs infrastructure first

**Story text (Context).** "If the DMS statistics are not enough, it also runs a `COUNT(*)` on the source through the read-only login." The harness reservoir copy states it as criterion 3. The story's four numbered criteria do not test it.

**Implementation.** The "source count" is the DMS `FullLoadRows` statistic (`SourceCountsPort` in `lib/rowcount/ports.ts`). Nothing connects to SQL Server, and plan criterion 24 forbids it. The name `SourceCountsPort` is misleading: it reads DMS statistics and is not an independent source count.

**Why it matters.** Risk 9 is DMS marking a dropped-connection load complete. The statistic comes from the DMS side, so it can be wrong in exactly that case. The source `COUNT(*)` is the only independent check. Until it exists, the control against a silently short load is the DMS statistic plus the missed-load alarm (F04-S07).

**Why it was not built inside F04-S06.**
- Only the DMS subnet has a route to the VPN (ADR 0002, ADR Data Workflow D3). The tools subnet has none. A check running anywhere else cannot reach SQL Server.
- `/mep/baseline/sg/dms` allows outbound traffic only to the SQL Server ports and the endpoints. A Code story may not add routes, subnets or security-group rules (project-context context-6).
- A function in the DMS subnet needs PrivateLink to the services it calls. F03-S04 provides Secrets Manager, CloudWatch Logs, Athena, Bedrock and an S3 gateway endpoint. It does not provide endpoints for DMS, CloudWatch metrics, Glue or S3 Tables. This list was read from the F03-S04 story, not from deployed infrastructure.
- The read-only login is the F04-S02 Secrets Manager secret, encrypted with `/mep/baseline/kms/key-arn`.
- Whether a check function may be placed in the DMS subnet at all is open. The rule says "put DMS only in the DMS subnet".

**Options for Soma.**

| Option | What it takes | Trade-off |
|---|---|---|
| A. Enable DMS data validation on the replication | Task setting in Code (F04-S02 area). No new network path. | Cheapest. Validation is performed by DMS, so it is a second DMS-side signal, though it compares source and target data directly. Needs checking that it applies to full-load-only tasks writing to S3. |
| B. Source `COUNT(*)` from a function in the DMS subnet | Infrastructure story to publish any missing endpoints, plus a Code story for the function, port and secret read. Soma decides whether this placement is allowed. | Fully independent. Widest change and a new function on the only VPN-facing subnet. |
| C. Accept DMS statistics for the POC | Record the risk and rely on the F04-S07 alarm. | No new work. Leaves risk 9 only partly covered. |

**Decision needed from Soma.**
1. Choose A, B or C: ____
2. If B, name who raises the Infrastructure story for the endpoints (it is not a Code workaround). Owner: ____
3. Whether the function may run in the DMS subnet: ____

Approver: ____ Date: ____ Decision: ____

## Addendum, 2026-12-04: Venkat's approved changes (implemented, uncommitted)

**Item 1 update (verification before `ok`).**
- DMS status and stop reason are compared case-insensitively. A load is `ok` only when the replication is `stopped` with `FULL_LOAD_ONLY_FINISHED`, DMS reports `TablesErrored = 0`, the table state is `Table completed` and the counts match.
- A missing `TablesErrored` is treated as unverifiable (`not_checked`). Whether DMS always returns the field is an assumption for the sandbox run.
- The statistics of every database are read and logged (`rowcount.dms.statistics`) before the first Athena count. This reduces the window in which Serverless DMS could drop capacity. The check cannot read statistics before the task stops. Triggering it at stop time (for example from a DMS event) belongs to the schedule story F04-S08 and is not built.

**Item 2 update (`task_failed` and `not_checked`).**

| Cause | Status |
|---|---|
| DMS `failed`; stopped for a reason other than a finished full load; `TablesErrored > 0`; full load older than `notBefore` | `task_failed` |
| Still running or starting; stopped with no stop reason; `TablesErrored` or finish time unknown; DMS call or statistics read failed; Athena count failed; out of time | `not_checked` |
| Count differs, table state not `Table completed`, or no statistics row for an approved table | `mismatch` (unchanged, counts in `TablesMismatched`) |

- Both `task_failed` and `not_checked` publish `LoadSucceeded = 0`.
- A run that checks no table now also publishes `LoadSucceeded = 0`. Before, an empty run reported success.
- The stop reason is kept in the check result and in the log lines. It is not written to `wda_meta.load_runs`, because that needs a new column. That is part of the pending `database` column decision.

**Item 3 report: how `wda_meta.load_runs` is written (no change made, approval needed for any).**
- The row-count function runs `CREATE TABLE IF NOT EXISTS`, `DELETE` and `INSERT` through Athena `StartQueryExecution` with `WorkGroup` from the `ATHENA_WORKGROUP` variable. It sets no `ResultConfiguration` of its own.
- The stack passes `workgroup.workgroup.name` to the function, which is the load workgroup `mep-wda-load-wg`.
- That workgroup has `enforceWorkGroupConfiguration: true`, so its result location (`s3://<staging bucket>/athena-results/`) and `SSE_KMS` with the baseline key apply to the check's queries. The function role has `kms:Decrypt` and `kms:GenerateDataKey` on that key, and Athena and S3 access limited to the workgroup and `athena-results/`.
- The `load_runs` table itself is in the S3 Tables bucket (`wda_meta` namespace), which uses `aws:kms` with the same key. The SSE-KMS rule applies to the query result files; the table's own encryption comes from the table bucket.
- Not verified against a deployed account: that the baseline key policy and Lake Formation grants let this role write `wda_meta.load_runs` (plan open question 4).

## Still pending for Soma

- Independent source `COUNT(*)` (Item 2 above).
- Approval of the `database` column on `wda_meta.load_runs`, and of a stop-reason column.
- Sandbox run, including the confirmation of the DMS status, stop reason and `TablesErrored` behaviour, and the mismatch path.
- Verification of the clean-load streak on real daily runs.