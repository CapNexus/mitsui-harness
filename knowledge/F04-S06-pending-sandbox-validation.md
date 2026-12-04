# F04-S06: pending sandbox validation and open decisions

Story F04-S06 is recorded as done on the basis of the merged code (project-mep-AWS-Code PR #11, merge commit `faa020f`) and the offline validator (8 stages PASS on `main`: 73 suites, 1148 tests, coverage 95.09% statements, 82.95% branches, 85.14% functions, 95.51% lines).
Nothing below has been run against AWS or the sandbox. Each item is for the named person. Approver, date and result are left blank.

## Sandbox validation (Venkat)

| # | Check | How | Expected | Result / date |
|---|---|---|---|---|
| 1 | Matching load | With the sandbox databases loaded by DMS and the F04-S05 load done, run `make test-row-count`. Then query `wda_meta.load_runs` for that run date, for example `SELECT database, source_table, status, count(*) AS n FROM "s3tablescatalog/<table bucket name>"."wda_meta"."load_runs" WHERE run_date = DATE '<run date>' GROUP BY database, source_table, status`, and confirm exactly one `ok` row per approved table and no other rows for that date | `LoadSucceeded = 1`, `TablesMismatched = 0`, one `ok` row per approved table in `wda_meta.load_runs`; evidence JSON under `evidence/F04-S06/` | ____ |
| 2 | DMS values | Read the evidence JSON and the `rowcount.dms.captured` log line | Replication status `stopped`, stop reason contains `FULL_LOAD_ONLY_FINISHED`, `TablesErrored` reported as 0, `FullLoadRows` for each approved table, table state `Table completed` | ____ |
| 3 | Mismatch path | Delete one row from one sandbox S3 table in the Athena console, run `make test-row-count`, then restore with `make test-load`. The agent never changes sandbox data | Exit 1, `LoadSucceeded = 0`, `TablesMismatched = 1`, that table `mismatch` | ____ |
| 4 | Clean-load streak | After four or more daily sandbox runs, run `make clean-load-streak` | One integer line; evidence for F04-S11 to F04-S13 is the production `load_runs` table | ____ |
| 5 | Permissions | First sandbox run | The row-count role can write `wda_meta.load_runs` and read the data namespace. Lake Formation grants and the baseline KMS key policy added only if needed; a key policy change is an Infrastructure story | ____ |
| 6 | Statistics timing | Check whether DMS Serverless still returns table statistics after deprovisioning | Statistics available when the check runs. If not, the stop-time trigger belongs to F04-S08 | ____ |

## Decisions for Soma (type E)

| # | Decision | Decision / date |
|---|---|---|
| 1 | Acceptance criterion 3 reads `stopped` as a failure; the code treats `stopped` with `FULL_LOAD_ONLY_FINISHED` as a finished load. Approve, and have a person amend the story wording | ____ |
| 2 | Independent source `COUNT(*)` (story Context) is not built. Choose A: DMS data validation; B: a function in the DMS subnet plus an Infrastructure story for the missing endpoints; C: accept DMS statistics for the POC | ____ |
| 3 | Approve the `database` column on `wda_meta.load_runs`, and whether to add a stop-reason column | ____ |

Details and options: `knowledge/F04-S06-soma-review.md`.

## Not covered by this record

Independent source `COUNT(*)`, the alarm (F04-S07), the schedule and stop-time trigger (F04-S08), and deployment through the pipeline (Venkat).
The merged PR title still reads "(DRAFT)"; it can be edited in GitHub.
