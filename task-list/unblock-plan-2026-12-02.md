# Unblock and delivery plan: remaining stories (as of Wed 2026-12-02)

Sources: story front-matter (`user-stories/features/*/stories`), `user-stories/dependencies/README.md`,
`user-stories/raid-log.md`, `user-stories/config/parameters.md`, `evidence/F02/preflight/`,
`adr/WDA-POC-Data-Workflow.md`, `knowledge/Mitsui-WDA-POC-Client-Dependencies-and-Sharing-Strategy.md`,
`task-list/week-3`, submodule history and `run_story.py list`. Everything here is a proposal until Soma and Mike accept it.

## 1. Where we are

| | Stories | Done | In progress | Ready (agent can start) | Blocked |
|---|---|---|---|---|---|
| F1 to F8 (written) | 70 | 18 | 1 (F02-S01) | 24 | 27 |
| F9 to F14 | **none written** | | | | |

- **Built:** Infrastructure has CDK skeleton, KMS, budget, teardown, CI, VPC, VPN and PrivateLink (F02-S02 to S05, S14, F03-S02 to S04). Code has skeleton and baseline lookup, CI, DMS staging and secrets, and sandbox sources (F02-S12, S15, F04-S02, S04).
- **Nothing is deployed.** Every deployed-state story waits on F02-S09 (the first baseline deploy), and that waits on the SCP below.
- **Week 3 exit criteria are not reachable this week.** Entra federation, Lake Formation in the account, the Gateway and the A/B/C permission test all need Mitsui actions that are still open.

## 2. Critical path: the blockers that matter most

| # | Blocker | Why it is first | Owner | Ask by |
|---|---|---|---|---|
| 1 | ~~SCP `p-qsjzj34m` denies the POC services in us-east-1 (RAID R-04)~~ **Resolved 2026-12-02.** Recheck: all list calls allowed, and 28 create/write actions allowed by Organizations (`evidence/F02/preflight/scp-recheck-2026-12-02.txt`). Spend-limit SCPs (BudgetsSpendLimitDeny*) apply to the POC account; raise to 2,000 USD requested from Noah (DEP-26, RAID R-05). | Deploy path is open; the first real deploy (F02-S09) confirms it | Noah Jackson (confirm 2,000 USD limit) | Fri Dec 4 |
| 2 | **First baseline deploy (F02-S09):** DEP-25 (only the protected `poc` environment is left; issuer and `sub` verified 2026-12-02), DEP-26 (budget approved 2026-12-02, AWS-funded; only the 2,000 USD spend-limit raise is pending), I-15 (harness steering still says CDK Pipelines) | Code deploys need the baseline SSM contract (Infrastructure first, ADR 0002) | Mitsui GHE admin, Noah; I-15 Soma | Fri Dec 4 |
| 3 | **Source data for first loads (F04-S09):** DEP-10 table list (due Nov 27), DEP-08 inventory scripts A1/A3/A4, DEP-09 read-only logins, DEP-05 InfoSec data-copy approval, DEP-07 VPN finish (IKE/IPsec, static IP, DNS) plus DEP-04 change-request number | The two-week unattended window (Dec 14 to 25) needs four clean runs and a stable load by **Fri Dec 11**, so the first load must land by about Mon Dec 7. | Noah, DBAs, Matt | VPN call Thu Dec 3, 2 PM ET; rest Fri Dec 4 |
| 4 | **Entra (DEP-14, DEP-29 guest, D-04 P1 licence/UPN):** tenant ID, issuer URL, WDA-API audience, groups, three app registrations, test users A/B/C | Blocks F06-S01 to S03, S05, F07-S04, S06, F08-S06 and all of F10 and F11. Entra sessions 1 and 2 (Nov 24, Nov 30) have not happened. | Matt Schiefelbein | Book session for Thu Dec 3 or Fri Dec 4 |
| 5 | **DEP-27 identity mode (ours, due today)** | F06-S07, F07-S01/S02/S04/S05/S07 and F08-S01/S02 use `identity_mode`. The spike (F06-S06) has not run, and R-02 says identity-aware workgroups do not support the Lambda/JDBC path. | Soma | **Today** |

### Recommendation for #5

Set `identity_mode: group_fallback` as the build default now. Keep `propagated` behind the switch, as the type E rule allows. Send Noah the SOW Assumption 8 fallback text today so his written acceptance can arrive by Fri Dec 4 (the F06-S07 gate). Run F06-S06 afterwards to show whether `propagated` can be switched on later. This takes DEP-27 off the critical path. User logging at the application layer moves into F12 scope.

## 3. Dependency actions, grouped by Mitsui owner (for Mike's chase list)

**Noah Jackson**
- R-04 is closed (SCP changed, rechecked Dec 2). DEP-26: confirm the spend limit is raised to 2,000 USD and name who can raise it further over the holidays (RAID R-05).
- DEP-10 approved table list (overdue since Nov 27) and DEP-08 DBA scripts A1, A3, A4 (Appendix A).
- DEP-09 read-only SQL logins (script A2).
- **DEP-05 InfoSec (nothing recorded yet; no reviewer named; the Nov 16 "send architecture summary to InfoSec" task is unchecked).** Send the summary, data-flow diagram and cost estimate now and ask Noah to name the reviewer with a turnaround date. Split the row: **05a** architecture acknowledged (releases F03-S05 AC3), **05b** written data-copy approval for the approved tables (hard stop for F04-S09, needed by about Dec 4; run the classification walkthrough together with DEP-10), **05c** Bedrock data handling and the internet-facing bot endpoint (before F9/F10, about Dec 7 to 8). If no reviewer by Dec 4, record DEP-05 as slipped.
- DEP-11 SDEDBPROD approach and GIS admin (overdue since Nov 23). Propose a default and a decision date, after which we load base tables with a documented staleness caveat.
- DEP-12 load window and blackouts. DEP-04 change-freeze calendar (Dec 14 to 25 must hold).
- DEP-16 masked column and classification rules (due Fri Dec 4), feeding F07-S03 sign-off.
- DEP-27 written acceptance of the fallback.
- DEP-19 Teams admin approval for one pilot channel (SOW date Mon Nov 30, **missed**; escalate).
- Week 4 asks, to start now: DEP-13 SME data-model session, DEP-17 descriptions (F05-S01 sheet), DEP-21 question set, DEP-22 pilot users, DEP-24 alarm recipients and log readers, DEP-23 UAT testers.

**Matt Schiefelbein**
- DEP-07 VPN finish on Thu Dec 3, with DEP-04 change-request number and window.
- DEP-14 Entra session: P1 licence and UPN = email (D-04), groups, app registrations WDA-API, WDA-TeamsBot and WDA-Clients, tenant ID, issuer, audience, test users A/B/C. DEP-29 guest invitations.
- DEP-15 Conditional Access policy list. DEP-06 Anthropic first-use form and Bedrock quota request (with Noah).

**Mitsui GHE admin**: DEP-25. Issuer and `sub` format are verified (2026-12-02: issuer `https://token.actions.mepusa.ghe.com`, immutable subject with owner ID 400671 and repository ID 4001426). Remaining ask: a repository admin creates the protected `poc` environment in `project-mep-AWS-Infrastructure` (required reviewers, deployments only from `main`); CapNexus has write, not admin. I-13 closed 2026-12-02 (RCP checked, no exception needed).

**To be named by Noah**: DEP-18 Azure subscription for the bot, DEP-20 InfoSec device and connection approval (Dec 9).

**Propose to close**: DEP-03 (three account emails). Mitsui already runs Control Tower and the POC account is 166390307071 (D-14, D-15), so no new accounts are created.

## 4. CapNexus-side fixes (no Mitsui input needed)

| Fix | Owner | Why |
|---|---|---|
| Record the Code submodule pointer at `fc02f32` (F04-S04 merge) | Venkat | `904b1de` set F04-S04 `done`, but the parent still points at `c1adce0` (ADR 0002 rule 2) |
| Update F02-S06, S07 and S09 from `108953016877` to `166390307071` (D-15). Drop the stale "D-16 still pending" note in F02-S09 | Soma | D-15 and D-16 are closed |
| I-15: update `.kiro/steering/infra.md` and `engineering-standards.md` for GitHub Actions OIDC through harness maintenance | Soma | Must land before F02-S09 runs |
| I-12/I-14: decide the Code delivery path. Recommendation: GitHub Actions OIDC, like D-16, with `BaselineReady` redefined against the baseline workflow run | Venkat, Soma | Removes the unverified CodeConnections/ghe.com path |
| Confirm a **CapNexus sandbox AWS account** exists for integration tests (F04-S05 `make test-load`, F06-S06 spike) | Soma | Not recorded anywhere. If it exists, it is the way to prove code during R-04. If not, those ACs move to the POC account after the SCP fix |
| Fix status labels: F04-S11, F04-S12 and F05-S06 say `ready` but have open DEPs and blocked predecessors | Mike | They look runnable in Studio filters |
| **Write F9 to F14 stories** (F9 due Dec 7, F12 Dec 7 to 9, F10 Dec 8, F11 Dec 9). Use `frame_elaborate` or the story template | Soma (F9, F12, F13), Mike (F14) | Nothing can be planned or run for week 4 without them |

## 5. Agent build plan: the 24 ready stories

The harness needs a clean tree per repository, so each repository checkout runs **one story at a time**. The Code repository has 17 ready stories, but it closed only 4 between Nov 23 and Dec 1. **Run three Code lanes from three separate clones (one engineer each)**, plus one Infrastructure lane and one planning lane. Expect small merge conflicts in `bin/` and `package.json`; rebase before each PR.

| Lane | Owner | Order | Target |
|---|---|---|---|
| Infra | Venkat | F02-S13 baseline contract → F06-S04 trusted token issuer construct | Dec 3 to 4 |
| Code A: data | Venkat | F04-S05 load + name map → F04-S06 row count → F04-S07 alarms → F04-S03 table mappings (placeholder list) → F04-S08 orchestration → F05-S03 catalog loader → F05-S04 schema-change detection | S05 to S07 by Dec 4; rest by Dec 9 |
| Code B: access | Soma or Integration & Test | F06-S09 identity-aware workgroup → F07-S01 LF grants → F07-S02 masking filter → F07-S07 write refusal → F07-S05 permission test harness → F06-S06 spike (after F06-S04) | S09, S01, S02 by Dec 4; rest by Dec 8 |
| Code C: tools | AI Engineer (Uday) | F08-S01 tool contract (Soma approves) → F08-S02 tool Lambdas → F08-S03 JWT authorizer → F08-S04 Policy (select only) | S01, S02 by Dec 4; S03, S04 by Dec 8 |
| Planning | Mike, Soma | F05-S01 description sheet to SMEs (send this week) → F05-S02 crosswalk (needs DEP-13 session) → F9 to F14 stories | Stories written by Fri Dec 4 |

Before each run: `run_story.py analyze <id>` (target ≥80%). Build against `config/parameters.md` placeholders (`approved_table_list`, `masked_column`, `entra_*`, `identity_mode: group_fallback`).

## 6. Gated stories and what releases them

| Story (blocked) | Released by | Earliest realistic |
|---|---|---|
| F02-S06, S07, S10, S11 (verify-only) | DEP-02 written answers and landing-zone export from Mitsui | Dec 4 |
| F02-S08, F03-S08 Bedrock access | DEP-06 first-use form and quota, R-04, F03-S05 | Dec 7 |
| F02-S09 baseline deploy | DEP-25 (`poc` environment), DEP-26 spend-limit confirmation, I-15, F02-S07 | Dec 4 to 7 |
| F03-S01, S05, S06, S07 network deploy and proof | DEP-07, DEP-04, DEP-05, F02-S09 | Dec 7 to 8 |
| F04-S01, S09, S10 then S11, S12, S13 | DEP-08/09/10/11/12/05, F03-S06 | First load Dec 7 to 8, which is **late for four clean runs by Dec 11** |
| F05-S05, S06 | F04-S09, DEP-10, DEP-13, DEP-17, DEP-21 | Dec 9 to 10 |
| F06-S01, S02, S03, S05, S08 | DEP-14, DEP-15, DEP-29, DEP-02 | Entra session + 1 to 2 days |
| F06-S07 | DEP-27 decision (section 2 #5) + F06-S05 | Fallback acceptance Dec 4 |
| F07-S03, S04, S06 | DEP-16 sign-off, F06-S03, test users | Dec 7 to 8 |
| F08-S05, S06 | DEP-07, DEP-06, DEP-14, F07-S04 | Dec 8 to 9 |

## 7. Schedule risk to raise now (SOW Assumption 8, F01-S06)

- The **unattended-load window (Dec 14 to 25)** depends on items 1 to 3 in section 2 closing by about Fri Dec 4. If any one of them slips past Dec 7, the window moves day for day. That collides with the load-pipeline freeze (Dec 14), the code freeze (Dec 18) and the Dec 24 readout. Log the slip with Noah this week, not at the Dec 11 hard target.
- Week 4 (F9 assistant, F10 bot, F11 clients) needs the Gateway in the POC account, which needs R-04 and DEP-14. Have Plan B ready: prove F8 and F9 in the CapNexus sandbox (if it exists) with sandbox OIDC, then promote.
- Teams approval (DEP-19) has already missed its SOW date. Record it as slipped with date and cause.
