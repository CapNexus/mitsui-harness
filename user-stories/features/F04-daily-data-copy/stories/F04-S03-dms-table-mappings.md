---
id: F04-S03
feature: F4
title: Generate DMS table mappings from the approved list
tier: build
executor: agent
owner: Venkat
repo: project-mep-AWS-Code
status: done
sow: D3
due: 2026-11-24
blocked_by: []
depends_on_stories: [F04-S02]
params: [approved_table_list, sdedbprod_mode]
human_gates: []
---

## Story

As Venkat (DevOps), I want the DMS table mappings generated from the approved table list, so that DMS copies only approved tables, names them in lowercase, and reads SDEDBPROD the way Mitsui decides.

## Context

Feature criteria 2, 4 and 10. The generator reads `config/approved-tables.yaml` and writes the DMS table-mapping JSON for each database's task. Only rows with decision `Approved` or `Approved with masking` are included. Selection rules use explicit schema and table names, never wildcards. A column lowercase rule may use `column-name: "%"` because its schema and table are exact.

S3 Tables, Glue and Lake Formation need lowercase names, so the mappings add DMS transformation rules that lowercase schema, table and column names. For a selected `_evw` view, the table name comes from one rename rule instead (see Naming).

SDEDBPROD is undecided (DEP-11, type E). The switch `sdedbprod_mode` selects the source. Venkat confirmed these rules on 2026-12-02.

Versioning. SDEDBPROD rows may carry one optional field, `versioning: versioned | unversioned | unknown`. A missing field means `unknown`. The GIS admin gives the value through Appendix A5, and it is recorded in the approved list. View names come only from approved `_evw` rows in the list; the generator never derives a view name from a base table name (inventory scripts A3 and A4 omit views). The `_evw` suffix is detected case-insensitively.

Selection per mode:
- `compress_state0`: select only the approved SDEDBPROD base tables. Skip every `_evw` view row.
- `evw_views` (DMS reads views in full-load-only tasks):
  - A base table with an approved `_evw` row counts as confirmed versioned: select the view with `table-type: view` and skip the base table.
  - A base table with `versioning: unversioned` and no approved `_evw` row: select the base table directly.
  - A base table with no approved `_evw` row and versioning `unknown`, or `versioned` with its view missing: exclude it and flag it for GIS confirmation.
- `undecided`: the generator writes no SDEDBPROD selection rules and no SDEDBPROD mapping or task-settings files. The F04-S02 stack keeps its SDEDBPROD replication config with the inert rule, and `lib/dms/replication.ts` does not change in this story. The orchestration raises the SDEDBPROD-skipped alarm (F04-S08).
- MEPWELL and MEPS_ARIES keep their existing behavior in every mode.

Naming:
- Selection rules and transformation rules write schema and object names exactly as they are in the approved list.
- Lowercase transformation rules are scoped to the selected objects: one schema rule per selected schema, and for each selected base table one table rule and one column rule.
- A selected `_evw` view gets exactly one table-level `rename` transformation whose value is the final lowercase target name without `_evw` (`GIS.WellSurfaceFC_evw` lands as `gis.wellsurfacefc`). There is no `remove-suffix` rule and no separate table-level `convert-lowercase` rule for that view.
- If two selected objects resolve to the same target name, the generator fails and names both.

Flagged objects. Each flagged object produces one warn log event, and appears in a flagged list (object and reason) in the generator output. The generator exits 0. Two cases are flagged:
- an SDEDBPROD object excluded in `evw_views` mode, as above. The object is left out.
- a selected name containing `_` that would also match, under the DMS wildcard rules, a row in the list that is not selected, in the same database and schema. The warning reports both names. The approved object stays selected, and the unselected object gets no rule of its own.

DMS treats `_` in a selection rule as a single-character wildcard, and offers an escape character only for Oracle endpoints (AWS DMS User Guide, "Wildcards in table mapping"). An exact name with `_` can therefore also match other source objects at runtime: `Lease_Boundary` also matches `Lease1Boundary`. The generator's warning covers only rows in the list. F04-S10 criterion 4 stays the runtime control.

Example list (SDEDBPROD rows; MEPWELL and MEPS_ARIES rows are unchanged in every mode):

| Approved list row | `versioning` | `compress_state0` | `evw_views` | `undecided` |
|---|---|---|---|---|
| `GIS.WellSurfaceFC` (Approved) | `versioned` | selected, target `gis.wellsurfacefc` | skipped (its view is selected) | no rule |
| `GIS.WellSurfaceFC_evw` (Approved) | (view row) | skipped | selected as a view, renamed to `gis.wellsurfacefc` | no rule |
| `GIS.Lease_Boundary` (Approved) | `unversioned` | selected, target `gis.lease_boundary`; flagged with `GIS.Lease1Boundary` | selected, target `gis.lease_boundary`; flagged with `GIS.Lease1Boundary` | no rule |
| `GIS.PipelineFC` (Approved) | missing (`unknown`) | selected, target `gis.pipelinefc` | excluded and flagged for GIS confirmation | no rule |
| `GIS.Lease1Boundary` (Not approved) | missing | no rule; flagged with `GIS.Lease_Boundary` | no rule; flagged with `GIS.Lease_Boundary` | no rule |

Geometry and geography columns are copied as text only where DMS supports them. The task uses limited-LOB mode with a size cap. The cap is a constant in this story (proposed parameter `geometry_lob_max_kb`, default 64) until the GIS admin gives the largest shape size (F04-S10).

Out of scope: wiring the generated mapping files into the F04-S02 stack. That belongs to a later story.

## Acceptance criteria

1. Given an approved list with approved and not-approved rows, when the generator runs, then the mapping contains selection rules for exactly the approved rows and no wildcard in any schema or table name.
   - verify: unit test with a fixture list of 5 rows (3 approved, 1 not approved, 1 unsupported).
2. Given any mapping, when it is generated, then it includes lowercase transformation rules for the schema, table and column names of the selected objects only. A selected view's table name is set by its rename rule (criterion 8) instead of a table-level lowercase rule.
   - verify: unit test checks the `convert-lowercase` rules for each rule target.
3. Given `sdedbprod_mode: compress_state0` and the example list, when the generator runs, then SDEDBPROD selects exactly the approved base tables (`GIS.WellSurfaceFC`, `GIS.Lease_Boundary`, `GIS.PipelineFC`) and no `_evw` view.
   - verify: parameterized unit test over the three modes with the example list.
4. Given the task settings, when they are generated, then LOB mode is limited, the LOB size equals the configured cap, and the cap is written in the repo README with the note that larger shapes are truncated.
   - verify: unit test on task settings, and `grep -q "LOB size cap" README.md`.
5. Given `sdedbprod_mode: evw_views` and the example list, when the generator runs, then SDEDBPROD selects `GIS.WellSurfaceFC_evw` with `table-type: view` and skips `GIS.WellSurfaceFC`, selects `GIS.Lease_Boundary` as a table, and excludes `GIS.PipelineFC` with one warn log event and a flagged-list entry (object and reason), and the generator exits 0.
   - verify: unit test asserts the selected objects, the `table-type` of each, the warn event, the flagged list and the exit code.
6. Given `sdedbprod_mode: undecided`, when the generator runs, then it writes no SDEDBPROD selection rule and no SDEDBPROD mapping or task-settings file, and `lib/dms/replication.ts` and its inert rule are unchanged.
   - verify: unit test, and the existing F04-S02 replication tests pass unchanged.
7. Given the same approved list, when the generator runs in each of the three modes, then the MEPWELL and MEPS_ARIES mappings and task settings are byte-identical across the modes.
   - verify: unit test compares the three outputs.
8. Given a selected `_evw` view, when the mapping is generated, then the view has exactly one table-level transformation, a `rename` whose value is the final lowercase name without `_evw` (`wellsurfacefc` for `GIS.WellSurfaceFC_evw`), and no `remove-suffix` or table-level `convert-lowercase` rule. Every transformation rule names a selected object by its exact schema and object name.
   - verify: unit test checks the view's table-level rules and that no transformation rule refers to an object without a selection rule.
9. Given two selected objects that resolve to the same target name (for example the view `GIS.WellSurfaceFC_evw` and a table `GIS.wellsurfacefc` with `versioning: unversioned` in `evw_views` mode), when the generator runs, then it exits non-zero and names both source objects.
   - verify: unit test with a collision fixture.
10. Given an approved list with a similarly named object that is not approved (`GIS.Lease1Boundary`), when the generator runs in any mode, then no selection or transformation rule names that object.
    - verify: unit test with the example list in all three modes. This proves only what the generated rules name. DMS matches `_` as a single-character wildcard, so the selection rule `GIS.Lease_Boundary` can still load `GIS.Lease1Boundary` at runtime. F04-S10 criterion 4 checks the loaded tables.
11. Given the example list in `compress_state0` or `evw_views` mode, when the generator runs, then `GIS.Lease_Boundary` and `GIS.Lease1Boundary` are both in the flagged list with one warn log event each, and the generator exits 0.
    - verify: unit test.
12. Given SDEDBPROD rows with `versioning` missing, `versioned`, `unversioned` or `unknown`, and a view row spelled `_EVW`, when the generator runs, then a missing value is treated as `unknown`, the suffix is detected case-insensitively, and every selection and rename rule writes the source names exactly as they are in the list. Given a row with an explicitly invalid `versioning` value (for example `versioning: maybe`), when the generator runs, then it exits non-zero and the error names the row and the value.
    - verify: unit test, including the invalid-value case.

## Dependencies

| ID | Type | What the story needs | Placeholder used until resolved |
|---|---|---|---|
| DEP-10 | A+C | Approved table list | Sandbox list from F04-S04 |
| DEP-11 | E | SDEDBPROD approach | `sdedbprod_mode: undecided`. Both options built behind the switch. |

## Evidence

PR with passing unit tests and a generated mapping for the sandbox list.

## Status log

- 2026-11-19: created
- 2026-11-19: repo moved to project-mep-AWS-Code (ADR 0002: project infrastructure lives with the project)
- 2026-12-02: SDEDBPROD selection and naming rules confirmed by Venkat. Recorded per-mode selection, unchanged MEPWELL and MEPS_ARIES, one table-level rename for selected views, failure on target-name collisions, exact names with object-scoped lowercase rules, the DMS `_` wildcard limitation, and the example list. Amended criterion 2, rewrote criterion 3, added criteria 5 to 10. Open questions Q1 to Q8 stay open. Status stays ready.
- 2026-12-02: Venkat answered Q1 to Q8. Recorded the optional SDEDBPROD `versioning` field (missing means `unknown`), approved `_evw` rows as confirmed versioned, view names only from approved rows with `table-type: view`, `column-name: "%"` allowed when schema and table are exact, flagged objects (warn event and flagged list, exit 0), `_` wildcard warnings, case-insensitive `_evw` detection with exact names, `replication.ts` unchanged, and stack wiring left to a later story. Amended criteria 1, 5, 6 and 9, added criteria 11 and 12, removed the open questions. Status stays ready.
- 2026-12-02: Venkat confirmed that in `evw_views` a versioned base table with no approved `_evw` row is skipped and flagged, and that `compress_state0` selects the approved base table. Clarified that a `_` wildcard warning reports both names, keeps the approved object selected and gives the unselected object no rule. Criterion 12 now requires an invalid `versioning` value to fail the generator, naming the row and value. Status stays ready.
- 2026-12-03: done (submodule 63403bf)
