# Dependency register

This register is the dependency tracker for F1 (feature list Section 3). The "why" and the resolve steps for each DEP stay in `../../WDA-POC-Feature-List.md` Section 3. This file adds the type, which tells the harness what it can do.

## Types

| Type | Meaning | Harness behavior |
|---|---|---|
| A | A value (CIDR, table list, column name, URL, address) | Build with a placeholder from `config/parameters.md`. Swapping the value is a config change. |
| B | A secret or credential | Reference it by Secrets Manager name only. A human enters the value. The harness never sees it. |
| C | An approval or sign-off | Human gate. Stop at the gate. |
| D | Access or an action in Mitsui's environment | Human gate. Stop at the gate. |
| E | A decision that changes the design | Ask a human before building. Build the likely option behind a switch, or wait. |

A secondary type is shown after the primary one (for example A+C: a value that also needs a signature).

## Register

Status values: `open`, `requested`, `in-progress`, `resolved`, `slipped`. A `slipped` row needs a slip date and cause in the Notes column (SOW Assumption 8), written as `slip-date: YYYY-MM-DD; cause: <text>`. Notes stay empty for other rows.

| ID | Dependency | Owner (Mitsui) | Needed by | Type | Status | Used by features | Notes |
|---|---|---|---|---|---|---|---|
| DEP-01 | Named owners and backups | Noah Jackson | Nov 16 | D | resolved | F1 | Owners named at the team meeting; no backups named, backups optional (RAID D-09). Attested by Soma Muniyappa 2026-11-20. |
| DEP-02 | Management account, root MFA, cross-account role | Noah Jackson, Matt Schiefelbein | Nov 17 | D+B | in-progress | F2, F3, F6 | Control Tower set up by Mitsui in management account 463768556578 (all-features mode). CapNexus has CapNexusDeploymentRole in the Identity Delegated Admin account 166390307071, which is also the POC account (RAID D-15), without external ID or MFA; role accepted without them (RAID D-14). No management-account role yet; Mitsui answers management-account questions in writing (Soma Muniyappa, 2026-11-22). |
| DEP-03 | Three account emails | Noah Jackson | Nov 18 | D+A | open | F2, F4 | |
| DEP-04 | Change-freeze calendar and CAB rules | Noah Jackson | Week 1 | C | in-progress | F1, F3 | Matt Schiefelbein, 2026-12-01: the VPN work needs a change request, and Matt can expedite it outside the normal CAB schedule. Still open: change-request number, approved change window and change-freeze calendar. |
| DEP-05 | InfoSec, vendor and data-copy approval | Noah Jackson (names reviewer) | Week 1 and ongoing | C | open | F3, F4 | |
| DEP-06 | Region, service availability, Bedrock access and quotas | Soma (Solution Architect), Matt, Noah | Week 1 | A+D | in-progress | F2, F8, F9 | Checked 2026-12-02 from 166390307071 (Soma Muniyappa, evidence/F02/bedrock/dep06-check-2026-12-02.txt): Region services allowed (RAID R-04 closed); every US Claude profile model is AUTHORIZED; current models ACTIVE (Sonnet 4.5 and Opus 4.1 are LEGACY). Still open: the account verification hold that denies Converse (RAID I-16), the model choice (`bedrock_model_id`), and a quota increase (US cross-region tokens per minute for Sonnet 5 and 5.5 is 0; Sonnet 4.6 has 10 requests per minute). |
| DEP-07 | VPN, IP plan, DNS, firewall rules | Matt Schiefelbein | Nov 20 | A+D | in-progress | F3, F4 | Matt Schiefelbein, 2026-12-01 call and Teams chat: public IP, PA-1410 / PAN-OS 11.2.10-h7, static routing, VPC CIDR, on-prem SQL subnet and SQL Server IP received (F03-S01, `config/parameters.md`). Matt Schiefelbein confirmed TCP 1433 by email on 2026-12-01. Fixed-port configuration and connectivity have not been tested. Still open: final IKE/IPsec settings, static-IP confirmation, DNS decision and the OneDrive sharing link. VPN follow-up 2026-12-03, 2 PM Eastern. |
| DEP-08 | Source inventory, mixed-mode authentication, TDE | DBAs via Noah | Week 1 | D+A | open | F4 | |
| DEP-09 | Read-only SQL logins | Noah Jackson, DBAs | Nov 20 | B | open | F4 | |
| DEP-10 | Approved table list | Noah Jackson | Nov 27 | A+C | open | F4, F5 | |
| DEP-11 | SDEDBPROD approach and owner | Noah Jackson (interim) | Nov 23 | E | open | F4 | |
| DEP-12 | Daily load window and blackouts | Noah Jackson, DBAs | Week 2 | A | open | F4, F13 | |
| DEP-13 | Data dictionary, join keys, SME sessions | Noah Jackson, SMEs | Week 2 | A | open | F4, F5, F9 | |
| DEP-14 | Entra administrator, licensing, groups, app registrations | Matt Schiefelbein | Weeks 1 to 3 | D+B+A | open | F6, F7, F11 | |
| DEP-15 | Conditional Access and MFA review | Matt Schiefelbein | Weeks 2 to 3 | D | open | F6, F11 | |
| DEP-16 | Masked column and classification rules | Noah Jackson, Matt Schiefelbein | Dec 4 | A+C | open | F7 | |
| DEP-17 | SME table and column descriptions | Noah Jackson, SMEs | Dec 10 | A | open | F5 | |
| DEP-18 | Azure subscription for the Azure Bot | to be named | Week 3 | D | open | F10 | |
| DEP-19 | Teams administrator approval for one pilot channel | Noah Jackson | Nov 30 | C | open | F10 | |
| DEP-20 | IT/PMO device readiness, connection-method approval, user list | Noah Jackson, InfoSec | Dec 9 | C+E | open | F11 | |
| DEP-21 | SMEs and question set of about 30 questions | Noah Jackson, SMEs | Dec 10 | A | open | F9, F13 | |
| DEP-22 | About 15 pilot users | Noah Jackson | Week 4 | A+D | open | F10, F13 | |
| DEP-23 | Acceptance owner and UAT testers | Noah Jackson | Week 6 | C | in-progress | F1, F13, F14 | Noah Jackson confirmed as acceptance owner (Soma Muniyappa, 2026-11-20). UAT testers not yet named. |
| DEP-24 | Audit and logging policy, alarm recipients | Noah Jackson, InfoSec | Week 5 | A | open | F12 | |
| DEP-25 | Repository and pipeline home | Mitsui | Week 1 | A+D | in-progress | F2, F14 | Repository home confirmed: both repositories stay on MEPUSA.ghe.com (Noah Jackson, 2026-11-30). Pipeline home decided: GitHub Actions with OIDC for the baseline (RAID D-16, Soma Muniyappa, 2026-12-01). Verified 2026-12-02 (Soma Muniyappa, read-only GitHub API and OIDC discovery): Mitsui uses GitHub Enterprise Cloud with data residency (MEPUSA.ghe.com); issuer is `https://token.actions.mepusa.ghe.com`; both repositories use the immutable OIDC subject (prefix `repo:MEPUSA@400671/project-mep-AWS-Infrastructure@4001426` and `repo:MEPUSA@400671/project-mep-AWS-Code@4001451`); Actions CI runs in both. Still open: no environments exist in either repository, and CapNexus has write but not admin, so a Mitsui repository admin creates the protected `poc` environment (required reviewers, deployments only from `main`). `main` has no branch protection (Soma Muniyappa, 2026-12-02); protection is requested together with `poc`. CodeConnections approval is not needed for F02-S09; the Code pipeline's source is tracked in RAID I-12 and I-14. |
| DEP-26 | Budget approval and billing contact | Noah Jackson | Week 1 | C+A | in-progress | F1, F2 | Billing contact IT.Procurement@mitsui-ep.com (2026-12-01). Monthly budget amount 450 USD (Soma, 2026-12-01 call). Budget approved: the POC is AWS-funded (Soma Muniyappa, 2026-12-02). The BudgetsSpendLimitDeny* SCPs apply to the POC account 166390307071; Soma asked Noah Jackson on 2026-12-02 to raise the spend limit to 2,000 USD, to be raised again if POC spend approaches it. Still open: Noah confirms the limit is raised. |
| DEP-27 | Identity propagation to Athena | Soma (Solution Architect, test), Noah (accepts fallback) | Dec 2 | E | open | F6, F7, F8, F12 | |
| DEP-28 | Handover recipients, readout attendees, post-POC decision | Noah Jackson | Dec 14 | A+C | open | F14 | |
| DEP-29 | CapNexus working access (Teams, Entra guest, AWS portal) | Mitsui | Week 1 | D | in-progress | F1, F6 | All five engineers have AWS and Git access (Soma Muniyappa, 2026-11-20). Shared Teams channel not needed (RAID D-12). Entra guest invitation still open, tracked under F6. |

Status values start as `open` because this folder has no record of what was sent. Update them as items are requested and resolved.
