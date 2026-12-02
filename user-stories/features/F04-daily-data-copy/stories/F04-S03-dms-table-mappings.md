---
id: F04-S03
feature: F4
title: Generate DMS table mappings from the approved list
tier: build
executor: agent
owner: Venkat
repo: project-mep-AWS-Code
status: ready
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

Feature criteria 2, 4 and 10. The generator reads `config/approved-tables.yaml` and writes the DMS table-mapping JSON for each database's task. Only rows with decision `Approved` or `Approved with masking` are included. Selection rules use explicit table names, never wildcards.

S3 Tables, Glue and Lake Formation need lowercase names, so the mappings add DMS transformation rules that lowercase schema, table and column names. For a selected `_evw` view, the table name comes from one rename rule instead (see Naming).

SDEDBPROD is undecided (DEP-11, type E). The switch `sdedbprod_mode` selects the source. Venkat confirmed these rules on 2026-12-02:
- `compress_state0`: select only the approved SDEDBPROD base tables. Skip every `_evw` view row.
- `evw_views` (DMS reads views in full-load-only tasks):
  - Confirmed versioned feature class: select its approved `_evw` view and skip its base table.
  - Confirmed unversioned: select the approved base table directly.
  - No matching approved `_evw` view and versioning unknown: exclude the object and flag it for GIS confirmation.
- `undecided`: generate no SDEDBPROD selection rules and no SDEDBPROD task. The orchestration raises the SDEDBPROD-skipped alarm (F04-S08).
- MEPWELL and MEPS_ARIES keep their existing behavior in every mode.

Naming:
- Selection rules use the exact schema and object names from the approved list.
- Lowercase transformation rules are scoped to the selected objects: one schema rule per selected schema, and for each selected base table one table rule and one column rule.
- A selected `_evw` view gets exactly one table-level `rename` transformation whose value is the final lowercase target name without `_evw` (`GIS.WellSurfaceFC_evw` lands as `gis.wellsurfacefc`). There is no `remove-suffix` rule and no separate table-level `convert-lowercase` rule for that view.
- If two selected objects resolve to the same target name, the generator fails and names both.
- DMS treats `_` in a selection rule as a single-character wildcard, and offers an escape character only for Oracle endpoints (AWS DMS User Guide, "Wildcards in table mapping"). An exact name with `_` can therefore also match other source objects at runtime: `Lease_Boundary` also matches `Lease1Boundary`, and `WellSurfaceFC_evw` also matches `WellSurfaceFCXevw`. The generator's unit tests prove only what the generated rules name. F04-S10 checks the tables DMS actually loaded.

Example list (SDEDBPROD rows; MEPWELL and MEPS_ARIES rows are unchanged in every mode):

| Approved list row | Versioning | `compress_state0` | `evw_views` | `undecided` |
|---|---|---|---|---|
| `GIS.WellSurfaceFC` (Approved) | versioned | selected, target `gis.wellsurfacefc` | skipped (its view is selected) | no rule |
| `GIS.WellSurfaceFC_evw` (Approved) | view | skipped | selected, renamed to `gis.wellsurfacefc` | no rule |
| `GIS.Lease_Boundary` (Approved) | unversioned | selected, target `gis.lease_boundary` | selected, target `gis.lease_boundary` | no rule |
| `GIS.PipelineFC` (Approved, no `_evw` row) | unknown | selected, target `gis.pipelinefc` | excluded and flagged for GIS confirmation | no rule |
| `GIS.Lease1Boundary` (Not approved) | any | no rule | no rule | no rule |

Geometry and geography columns are copied as text only where DMS supports them. The task uses limited-LOB mode with a size cap. The cap is a constant in this story (proposed parameter `geometry_lob_max_kb`, default 64) until the GIS admin gives the largest shape size (F04-S10).

## Acceptance criteria

1. Given an approved list with approved and not-approved rows, when the generator runs, then the mapping contains selection rules for exactly the approved rows and no wildcard rules.
   - verify: unit test with a fixture list of 5 rows (3 approved, 1 not approved, 1 unsupported).
2. Given any mapping, when it is generated, then it includes lowercase transformation rules for the schema, table and column names of the selected objects only. A selected view's table name is set by its rename rule (criterion 8) instead of a table-level lowercase rule.
   - verify: unit test checks the `convert-lowercase` rules for each rule target.
3. Given `sdedbprod_mode: compress_state0` and the example list, when the generator runs, then SDEDBPROD selects exactly the approved base tables (`GIS.WellSurfaceFC`, `GIS.Lease_Boundary`, `GIS.PipelineFC`) and no `_evw` view.
   - verify: parameterized unit test over the three modes with the example list.
4. Given the task settings, when they are generated, then LOB mode is limited, the LOB size equals the configured cap, and the cap is written in the repo README with the note that larger shapes are truncated.
   - verify: unit test on task settings, and `grep -q "LOB size cap" README.md`.
5. Given `sdedbprod_mode: evw_views` and the example list, when the generator runs, then SDEDBPROD selects the view `GIS.WellSurfaceFC_evw` and skips `GIS.WellSurfaceFC`, selects `GIS.Lease_Boundary` directly, and excludes `GIS.PipelineFC` and flags it for GIS confirmation by schema and name.
   - verify: unit test asserts the selected objects and the flagged object.
6. Given `sdedbprod_mode: undecided`, when the generator runs, then it writes no SDEDBPROD selection rule and no SDEDBPROD mapping or task-settings file.
   - verify: unit test.
7. Given the same approved list, when the generator runs in each of the three modes, then the MEPWELL and MEPS_ARIES mappings and task settings are byte-identical across the modes.
   - verify: unit test compares the three outputs.
8. Given a selected `_evw` view, when the mapping is generated, then the view has exactly one table-level transformation, a `rename` whose value is the final lowercase name without `_evw` (`wellsurfacefc` for `GIS.WellSurfaceFC_evw`), and no `remove-suffix` or table-level `convert-lowercase` rule. Every transformation rule names a selected object by its exact schema and object name.
   - verify: unit test checks the view's table-level rules and that no transformation rule refers to an object without a selection rule.
9. Given two selected objects that resolve to the same target name (for example the view `GIS.WellSurfaceFC_evw` and a confirmed unversioned table `GIS.wellsurfacefc` in `evw_views` mode), when the generator runs, then it exits non-zero and names both source objects.
   - verify: unit test with a collision fixture.
10. Given an approved list with a similarly named object that is not approved (`GIS.Lease1Boundary`), when the generator runs in any mode, then no selection or transformation rule names that object.
   - verify: unit test with the example list in all three modes. This proves only what the generated rules name. DMS matches `_` as a single-character wildcard, so the selection rule `GIS.Lease_Boundary` can still load `GIS.Lease1Boundary` at runtime. F04-S10 criterion 4 checks the loaded tables.

## Open questions

These are not decided. The builder must not choose an answer; each needs Venkat (or the named owner) before the build.

- Q1. How is versioning recorded per SDEDBPROD object in the approved list (field name and values, for example `versioned: yes | no | unknown`), and who fills it (GIS admin through Appendix A5)?
- Q2. If an approved `_evw` view row exists but versioning is not recorded, is the feature class treated as confirmed versioned?
- Q3. Should view names come only from approved `_evw` rows in the list (inventory scripts A3 and A4 omit views), so the generator never derives a view name from a base table name? Should a selected view's selection rule set `table-type: view`?
- Q4. Criterion 1 says "no wildcard rules". DMS lowercases columns only with `column-name: "%"`. Is that acceptable when the rule names one selected schema and table exactly?
- Q5. How is a flagged object reported: a log event, a field in the evidence JSON, and does the generator still exit 0?
- Q6. In `undecided`, "no SDEDBPROD task" is read as no SDEDBPROD mapping or task-settings files from the generator, while the F04-S02 stack keeps its SDEDBPROD replication config with the inert rule. Is that correct? Does that inert rule (`'table-name': '%'` in `lib/dms/replication.ts`) change in this story or later?
- Q7. Is the `_evw` suffix matched case-insensitively (for example `_EVW`)?
- Q8. Is the runtime `_` wildcard risk accepted with the F04-S10 loaded-tables check as the control, or should the generator also warn when an approved name containing `_` could match another inventory object?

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
