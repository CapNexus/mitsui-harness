# Well Data Assistant POC: Data Workflow

Mitsui E&P USA and CapNexus, SOW Mitsui.CapNexus.SOW2026001.

Version 0.3, Thu Dec 3, 2026. Status: InfoSec review answered and approved on Dec 3 by Matt Schiefelbein and Noah Jackson (WDA-POC-InfoSec-Review-Questions). Matt Schiefelbein approves security questions from now on, by email.

This document describes how data and identity move through the Well Data Assistant POC. It pairs with the architecture diagram (WDA-POC-Architecture). Step IDs (D1 to D8, Q1 to Q9, C1, I1 to I3, A1 to A2) are the same in both documents. Related documents: InfoSec review questions (WDA-POC-InfoSec-Review-Questions) and model selection recommendation (model-selection-recommendation).

## 1. Sources and assumptions

Sources: the InfoSec review answers of Thu Dec 3, the signed SOW, the Kickoff Agenda, the Client Dependencies and Sharing Strategy (rev 1.6), the CapNexus task list, dependency register and parameter list, and the delivery plan of Wed Dec 2.

Where the documents differ, this file follows the task list as replanned on Dec 2. The unattended-load window is Mon Dec 14 to Fri Dec 25 (decided Nov 17, matching the Dependencies document).

Assumptions and proposed values. Please correct any that are wrong:

| # | Assumption | Basis |
|---|---|---|
| 1 | The four MCP tools run as AWS Lambda functions in private subnets behind the AgentCore Gateway. The compute behind the Teams bot messaging endpoint is not chosen yet, so the diagram shows it as a box without a service icon. | SOW names AgentCore Gateway, Runtime and Policy only. Tool design in the task list. |
| 2 | The load step from the S3 staging bucket into S3 Tables uses Athena or Glue, whichever the Data & Platform Engineer picks. The choice is recorded in the code repository. | Dependencies doc, finding 3. |
| 3 | Approved row limits, enforced by AgentCore Policy and the tools: `list_tables` 200 rows, `describe_columns` 300 rows, `sample_rows` 10 by default and 50 at most, `run_select` 1,000 rows. Timeouts: 10 seconds for list, describe and sample, 30 seconds for `run_select`, 55 seconds per question. Athena stops any query that scans more than 10 GB. These are configuration settings. InfoSec approved model use on the condition that they stay in place (Q7), so a change needs a new email approval. | SOW says "row limits and timeouts" without numbers. Same values as Appendix B of the InfoSec review questions. |
| 4 | Daily load window is not agreed. The 1:00 to 4:00 AM Central example is only an example. | Open item 4.5 (DEP-12). |
| 5 | The SDEDBPROD approach (compress to state 0, or versioned `_evw` views) is still undecided. Noah Jackson is the interim owner and no GIS admin is named. The build supports both approaches through one setting. Until the decision is made, SDEDBPROD is left out of the daily load and an SDEDBPROD-skipped alarm is raised; MEPWELL and MEPS_ARIES still load. | Open item 4.4 (DEP-11), due Mon Nov 23, overdue. |

## 2. Data end to end

Mitsui data is copied once a day, one way, into the POC account. Nothing flows back to the source databases.

```mermaid
flowchart LR
    subgraph ONPREM["Mitsui data center"]
        DB1["MEPWELL<br/>well hub and crosswalk<br/>about 0.2 GB"]
        DB2["SDEDBPROD<br/>ArcGIS geodatabase<br/>about 10 GB"]
        DB3["MEPS_ARIES<br/>economics and reserves<br/>about 5 GB"]
        PA["Palo Alto VPN device"]
    end

    subgraph AWSVPC["POC account, us-east-1, workload VPC"]
        VGW["Virtual private gateway"]
        DMS["AWS DMS<br/>replication instance"]
    end

    subgraph LAKE["Governed data lake"]
        STG[("S3 staging bucket<br/>CSV or Parquet")]
        LOAD["Glue or Athena load job<br/>plus row-count check"]
        S3T[("S3 Tables<br/>approved tables only")]
        CAT["Glue Data Catalog<br/>table and column descriptions"]
        LF["Lake Formation<br/>Entra group permissions<br/>and column masking"]
    end

    ATH["Amazon Athena<br/>identity-aware workgroup"]

    DB1 --> PA
    DB2 --> PA
    DB3 --> PA
    PA -- "D1 and D2: read-only SQL over IPsec VPN" --> VGW
    VGW -- "D3: private route, DMS subnet only" --> DMS
    DMS -- "D4: daily one-way full load" --> STG
    STG -- "D5: load approved tables" --> LOAD
    LOAD -- "D6: write lowercase tables" --> S3T
    S3T -- "D7: register" --> CAT
    LF -- "D8: governs access" --> CAT
    LF -- "governs access" --> S3T
    ATH -- "Q9: SELECT" --> S3T
    ATH -. "authorize and mask" .-> LF
```

| Step | What happens | Control |
|---|---|---|
| D1 | DMS reads the approved tables with a SQL-authenticated, read-only login (`db_datareader`, `VIEW DATABASE STATE`, `VIEW DEFINITION`) over an encrypted connection (TLS required). | No `sysadmin` or `db_owner`. Mitsui DBAs create the login, and a Mitsui person enters the password into Secrets Manager; CapNexus never sees it. Secrets are encrypted with the Mitsui customer-managed KMS key. |
| D2 | Traffic crosses the site-to-site VPN (two IPsec tunnels, Palo Alto PA-1410 on the Mitsui side). | Firewall allows only the DMS subnet, to TCP 1433 on SQL Server 172.18.1.245, the one instance that holds all three databases. IPsec set by Mitsui: IKEv2, AES-256-GCM, SHA2-384, DH group 20, phase 1 lifetime 8 hours, phase 2 lifetime 1 hour (InfoSec Q4). Approved by InfoSec with tunnel logs kept for the POC and the VPN disabled at POC end unless Mitsui keeps it (Q3). |
| D3 | The virtual private gateway routes to the DMS replication instance. | Only the DMS subnet has a route to the VPN. The assistant has no network path to the databases. |
| D4 | DMS writes CSV or Parquet to a regular S3 bucket. | DMS cannot write directly to S3 Tables, so this staging step is required. The bucket is encrypted with the Mitsui customer-managed KMS key. |
| D5 | A Glue or Athena job loads the approved tables from staging into S3 Tables. | Only tables on the signed approved-table list are selected, by exact name. Row counts are compared with the source after every load. A partial-load alarm covers DMS marking a dropped load as complete. |
| D6 | Tables are written with lowercase table and column names. | A source-to-target name mapping table is kept. Lake Formation and Glue require lowercase. |
| D7 | The tables are registered in the Glue Data Catalog with SME-written table and column descriptions. | The `describe_columns` tool reads these descriptions, so they drive SQL quality. |
| D8 | Lake Formation grants access by Entra group and masks at least one column. | Matrix signed off by Noah Jackson (tables) and Matt Schiefelbein (groups). All three databases are classed Internal, with no confidential or sensitive data (InfoSec Q6). The masked column is a demonstration column proposed by CapNexus and approved by Matt Schiefelbein by email (DEP-16, due Fri Dec 4). |

## 3. Daily load run

The load runs once a day inside the agreed window. It must run without intervention for the final two weeks of the POC (Dec 14 to Dec 25).

```mermaid
sequenceDiagram
    autonumber
    participant GIS as GIS admin job (SDEDBPROD)
    participant SCH as DMS task schedule
    participant SQL as SQL Server (3 databases)
    participant DMS as AWS DMS
    participant STG as S3 staging bucket
    participant JOB as Glue or Athena load job
    participant S3T as S3 Tables and Glue Catalog
    participant CW as CloudWatch alarms
    participant DBA as Mitsui alarm list and CapNexus on-call

    GIS->>SQL: Compress geodatabase to state 0 (or expose versioned views)
    Note over GIS,SQL: Open decision (DEP-11). Until decided, SDEDBPROD is skipped.
    SCH->>DMS: Start full-load task inside the window
    DMS->>SQL: Read approved tables (read-only login, over VPN)
    SQL-->>DMS: Rows
    DMS->>STG: Write CSV or Parquet files
    DMS-->>CW: Task status and errors
    DMS->>JOB: Task complete
    JOB->>STG: Read staged files
    JOB->>S3T: Replace tables (lowercase names)
    JOB->>DMS: Read table statistics (source row counts)
    JOB->>JOB: Compare source and target row counts
    alt Counts match
        JOB-->>CW: Load succeeded metric
    else Mismatch or task failed
        JOB-->>CW: Partial-load alarm
        CW->>DBA: Alarm email
        DBA->>SCH: Investigate and rerun (outside unattended window only for approved fixes)
    end
```

Rules for the unattended window (task list, Week 4 and Week 5):

- No manual loads and no source or VPN maintenance from Mon Dec 14 to Fri Dec 25. Mitsui DBAs and the network team are told in advance.
- The first full load must land by about Mon Dec 7. Stable daily load by Fri Dec 11 is a hard target, and Dec 7 to Dec 11 is for four clean scheduled runs and stabilizing.
- The load pipeline is frozen from Dec 14. Only fixes for a failed load are allowed.
- Fri Dec 25 is a holiday and the load still runs. On Thu Dec 24 the DMS task history and alarm history for Dec 14 to Dec 24 are exported as acceptance evidence. The Dec 25 run is checked on the next business day and added.

### Load decision flow

```mermaid
flowchart TD
    A["Load window opens"] --> B{"SDEDBPROD approach decided<br/>and data current?<br/>compressed to state 0<br/>or versioned views"}
    B -- "No, or undecided" --> B1["Skip SDEDBPROD<br/>raise SDEDBPROD-skipped alarm"]
    B -- "Yes" --> C["DMS full load of<br/>MEPWELL, MEPS_ARIES<br/>and SDEDBPROD"]
    B1 --> C2["DMS full load of<br/>MEPWELL and MEPS_ARIES"]
    C2 --> D
    C --> D{"DMS task<br/>completed?"}
    D -- "No" --> X["Partial-load alarm<br/>email to Mitsui alarm list"]
    D -- "Yes" --> E["Load staged files into S3 Tables"]
    E --> F{"Row counts match<br/>source?"}
    F -- "No" --> X
    F -- "Yes" --> G["Update Glue Catalog<br/>metadata if schema changed"]
    G --> H["Data ready for questions"]
    X --> I["Investigate, fix, rerun"]
    I --> C
```

## 4. Business question to answer (Microsoft Teams)

A pilot user asks a question in the Teams channel. The assistant writes SQL, runs it as that user, and replies with a short table and the SQL. The target is a typical answer within 60 seconds.

```mermaid
sequenceDiagram
    autonumber
    actor U as Pilot user
    participant T as Microsoft Teams
    participant AB as Azure Bot Service (single tenant)
    participant WAF as AWS WAF and bot endpoint
    participant RT as AgentCore Runtime (assistant)
    participant BR as Claude on Bedrock (US profile, Guardrails)
    participant GW as AgentCore Gateway
    participant POL as AgentCore Policy
    participant TL as MCP tools
    participant ATH as Athena
    participant LF as Lake Formation
    participant S3T as S3 Tables

    U->>T: Q1 Ask a question in plain English
    T->>AB: Q2 Message with Teams sign-in token
    AB->>WAF: Q3 HTTPS POST /api/messages
    WAF->>WAF: Validate Bot Framework JWT
    WAF->>RT: Q4 Question plus user identity
    RT->>BR: Q5 Plan the steps
    RT->>GW: Q6 MCP call list_tables with user token
    GW->>GW: Validate Entra JWT (WDA-API audience)
    GW->>POL: Q7 Check tool, SELECT only, limits
    POL-->>GW: Allowed
    GW->>TL: Call tool
    TL->>ATH: Q8 Query as the signed-in user
    ATH->>LF: Check permissions for the user's groups
    LF-->>ATH: Allowed tables and masked columns
    ATH->>S3T: Q9 Read approved data
    S3T-->>ATH: Rows
    ATH-->>TL: Result (masked where required)
    TL-->>RT: Rows or schema
    loop Until the answer is ready
        RT->>BR: Next step (describe_columns, sample_rows, run_select)
        RT->>GW: Tool call with user token
    end
    RT->>BR: Format the answer
    RT-->>WAF: Short table plus the SQL that ran
    WAF-->>T: Reply
    T-->>U: Answer in channel
```

The assistant uses the four read-only tools in the usual order:

1. `list_tables` finds candidate tables.
2. `describe_columns` reads the SME descriptions and join hints.
3. `sample_rows` checks values and formats.
4. `run_select` runs the final SQL on Athena. Cross-database questions join MEPWELL, SDEDBPROD and MEPS_ARIES on well identifiers using the MEPWELL crosswalk tables.

What reaches the model: the question, the assistant's fixed instructions, and the tool results for data the asking user may see (table names, column descriptions, sample rows and query results), within the row limits in assumption 3. Appendix B of the InfoSec review questions lists each step. All model calls use the US cross-Region inference profile, so requests are processed in US Regions only. InfoSec approved this flow on Dec 3 (Q7) for Claude Opus 5.5 (default) and Claude Sonnet 5.5 (comparison), with the row limits in assumption 3. Claude Fable 5.x is not used. Another model provider or Region needs a new review.

## 5. IT/PMO access from Claude Code and Claude Desktop

IT/PMO users reach the same Gateway tools directly, under their own sign-in. The Teams bot and the assistant runtime are not involved.

```mermaid
sequenceDiagram
    autonumber
    actor IT as IT/PMO user (sg-wda-itpmo-tools)
    participant CL as Claude Code or Claude Desktop
    participant EN as Microsoft Entra ID
    participant GW as AgentCore Gateway
    participant POL as AgentCore Policy
    participant TL as MCP tools
    participant ATH as Athena and Lake Formation

    IT->>CL: Add the Gateway as an MCP server
    CL->>EN: Sign in with the pre-registered WDA-Clients app
    Note over CL,EN: Entra has no dynamic client registration.<br/>Conditional Access and MFA apply.
    EN-->>CL: Access token for WDA-API
    CL->>GW: C1 MCP call with Entra JWT
    GW->>GW: Validate issuer, audience and signature
    GW->>POL: Check tool, SELECT only, limits
    POL-->>GW: Allowed or refused
    GW->>TL: list_tables, describe_columns, sample_rows, run_select
    TL->>ATH: Query as the signed-in user
    ATH-->>TL: Rows (masked where required)
    TL-->>GW: Result
    GW-->>CL: Result
    CL-->>IT: Answer built by the user's Claude client
```

Decided Dec 3 (InfoSec Q11, DEP-20). Claude Code is approved for members of `sg-wda-itpmo-tools` on Mitsui-managed laptops, configured to use Claude on Amazon Bedrock, so model traffic stays under the Q7 approval. Claude Desktop is approved for named users on the Mitsui Claude Team plan, connecting to the Gateway as a custom connector; Mitsui accepts that those sessions are processed by Anthropic under the Team plan's commercial terms, which exclude training on Mitsui data. Personal Claude accounts (Free, Pro, Max) must not connect. Conditions: the same tools, row limits and Lake Formation permissions as Teams; the Gateway is internet-reachable only for these clients and accepts only WDA-API tokens issued to `sg-wda-itpmo-tools` members, with AWS WAF and a per-user rate limit; WDA-Clients access tokens last 1 hour or less and sign-in requires MFA; the Development Partner Program stays off; Claude Desktop conversations stay in the Team plan, and the Gateway logs user, tool call, SQL and result size. Still open: the named Claude Desktop user list (Noah Jackson so far).

## 6. Identity and permission flow

### 6.1 One-time setup

```mermaid
flowchart LR
    subgraph MITSUI["Mitsui Entra ID (Matt Schiefelbein)"]
        G["Security groups<br/>sg-wda-users-well, -geo, -econ<br/>sg-wda-econ-sensitive<br/>sg-wda-itpmo-tools<br/>sg-wda-admins<br/>sg-wda-capnexus-engineers"]
        APP["App registrations<br/>WDA-API, WDA-TeamsBot, WDA-Clients"]
    end
    subgraph MGMT["AWS management account"]
        IDC["IAM Identity Center<br/>external identity provider = Entra"]
        TTI["Trusted token issuer<br/>for the Entra tenant"]
    end
    subgraph POC["POC workload account"]
        LF["Lake Formation grants<br/>by Entra group"]
        GW["AgentCore Gateway<br/>JWT authorizer"]
        ATH["Athena workgroup<br/>identity-aware"]
    end

    G -- "I1: SAML sign-in and SCIM sync" --> IDC
    IDC --> LF
    APP -- "I2: OIDC discovery URL and WDA-API audience" --> GW
    APP --> TTI
    TTI -- "I3: trusted identity propagation" --> ATH
    ATH --> LF
```

SCIM does not sync nested groups, so group membership must be flat. The identity source is switched once, in one session with Matt Schiefelbein. The planned Entra sessions (Nov 24 and Nov 30) did not take place; the session is being booked for Thu Dec 3 or Fri Dec 4 (DEP-14). It also covers the tenant ID, issuer URL, WDA-API audience, the three app registrations and test users A, B and C.

Fallback (SOW Assumption 8): if the signed-in user cannot be carried through to Athena within the POC, the pilot runs on permissions by Entra group. The user is then logged at the application layer so every question still traces to a named person. Noah Jackson must accept this fallback in writing. CapNexus proposes building with the group fallback as the default and keeping full identity propagation behind a setting, to be switched on if the identity test succeeds (DEP-27, open).

### 6.2 What each test user sees

The permission tests use three Entra users and run through Teams, Claude Code and Claude Desktop.

```mermaid
flowchart TD
    Q["Question arrives with<br/>the user's Entra token"] --> V{"Valid token<br/>for WDA-API?"}
    V -- "No" --> R1["Refused at Gateway"]
    V -- "Yes" --> W{"Tool is read-only<br/>and SQL is SELECT?"}
    W -- "No, write attempt" --> R2["Refused by AgentCore Policy"]
    W -- "Yes" --> L{"User's group allows<br/>the table?"}
    L -- "No" --> R3["Refused by Lake Formation<br/>table not visible"]
    L -- "Yes" --> M{"User in<br/>sg-wda-econ-sensitive?"}
    M -- "Yes" --> F["Full result<br/>unmasked column"]
    M -- "No" --> K["Result with masked column"]
```

| Test user | Group membership | Expected result |
|---|---|---|
| User A | All permitted groups, including `sg-wda-econ-sensitive` | Sees all approved tables and the unmasked column. |
| User B | Permitted groups, not `sg-wda-econ-sensitive` | Sees approved tables. The masked column is hidden. |
| User C | None of the groups | Sees no restricted tables and no masked column. |

Write attempts must be refused twice: by AgentCore Policy first, then by Lake Formation if the first layer were bypassed.

## 7. Audit and observability

Every question must trace to a named user, the SQL that ran, and the rows returned.

```mermaid
flowchart LR
    subgraph SRC["Event sources"]
        RT["AgentCore Runtime and Gateway"]
        BR["Bedrock model calls"]
        API["AWS API activity<br/>Athena, Lake Formation, DMS"]
        DMSEV["DMS task events<br/>and row-count checks"]
    end
    subgraph SINK["Observability stack"]
        AO["AgentCore Observability<br/>question, tool call, SQL,<br/>user, time, result size"]
        BL["Bedrock invocation logging<br/>prompts and responses"]
        CT["CloudTrail"]
        CW["CloudWatch dashboard<br/>and alarms"]
    end
    subgraph ORG["Log Archive account"]
        LA[("Log archive S3 bucket<br/>org trail and Config")]
    end
    SNS["SNS email to<br/>Mitsui distribution list"]

    RT -- "A1" --> AO
    BR --> BL
    API --> CT
    DMSEV --> CW
    AO --> CW
    BL --> CW
    CT --> CW
    CT -- "A2" --> LA
    CW -- "alarms" --> SNS
```

Handling notes:

- Logs are encrypted with the Mitsui customer-managed KMS key. Retention set by InfoSec (Q9): Bedrock invocation logs are kept until 90 days after the POC ends, then deleted; CloudTrail, AgentCore Observability and DMS logs are kept for the POC and 1 year after it ends.
- Bedrock invocation logs contain question text and result rows, so they count as business data. InfoSec approved storing full prompts and responses (Q9). Readers of the logs and alarm emails: AWSMEP-Management@mitsui-ep.com. Log access is granted through a named Entra group (group name still to come from Matt Schiefelbein), and access to the log bucket is logged by CloudTrail.
- The CloudWatch dashboard reports latency, errors and throttling. The latency report supports the 60-second criterion.

## 8. Data readiness timeline

Dates follow the task list as replanned on Wed Dec 2. Items before Dec 3 that slipped are shown at their new dates. Week 6 is test-only.

```mermaid
gantt
    title Data and access readiness (replanned Dec 2, 2026)
    dateFormat YYYY-MM-DD
    axisFormat %b %d
    section Foundation
    Control Tower and POC account (done)      :done, a1, 2026-11-16, 5d
    AWS stacks written, VPN included (done)    :done, a2, 2026-11-23, 8d
    First baseline deploy to POC account       :a4, 2026-12-03, 2d
    VPN finish with Mitsui network team        :a3, 2026-12-03, 2d
    section Approvals
    InfoSec reviewer named (done)              :done, milestone, p1, 2026-12-03, 0d
    InfoSec data-copy approval (done)          :done, milestone, p2, 2026-12-03, 0d
    Approved table list and logins             :milestone, p3, 2026-12-04, 0d
    InfoSec model, logs, bot, clients (done)   :done, p4, 2026-12-03, 1d
    section Data load
    First full loads                           :b1, 2026-12-05, 3d
    Four clean scheduled runs, stabilize       :b2, 2026-12-07, 5d
    Stable daily load                          :milestone, b3, 2026-12-11, 0d
    Unattended-load window                     :crit, b4, 2026-12-14, 12d
    section Governance and identity
    Glue Catalog and SME descriptions          :c1, 2026-12-03, 8d
    Entra session and federation               :c2, 2026-12-03, 2d
    Lake Formation and masking                 :c3, 2026-12-03, 6d
    section Assistant and access
    MCP tools behind Gateway                   :d1, 2026-12-03, 6d
    Assistant on AgentCore Runtime             :d2, 2026-12-07, 2d
    Teams bot and Claude clients               :d3, 2026-12-08, 2d
    section Validation
    Evaluation, permission and latency tests   :e1, 2026-12-14, 5d
    UAT, acceptance and handover               :e2, 2026-12-21, 4d
```

## 9. Open items that change the data flow

Status as of Thu Dec 3, 2026.

| Item | Effect on the flow | Needed by | Owner | Status |
|---|---|---|---|---|
| InfoSec review and data-copy approval (DEP-05) | No data leaves the data center until the approved tables are approved for copy. Model use, logs, the bot endpoint and Claude clients also need approval. | Reviewer Thu Dec 3; data copy Fri Dec 4; rest Dec 7 to Dec 14 (InfoSec questions Q1 to Q12) | Noah Jackson (names reviewer), Mitsui InfoSec | Approved Dec 3 (Q1 to Q12) by Matt Schiefelbein and Noah Jackson. Copy approved in advance for every table on the list. Matt Schiefelbein approves later changes by email. |
| Approved table list and inventory scripts A1, A3, A4 (DEP-10, DEP-08) | Decides which tables DMS copies (D1, D5). Nothing outside the list is copied. | Fri Dec 4 (was Nov 27) | Noah Jackson, DBAs | Open, overdue. The copy of the listed tables is already approved (Q5). |
| Read-only SQL logins (DEP-09), TDE or other source restrictions, mixed-mode authentication (items 4.1, 4.2) | DMS needs SQL-authenticated logins. A Windows-only instance needs a restart and change window. | Fri Dec 4 | DBAs | Open. Login terms approved (Q5); logins not yet created. |
| VPN finish (DEP-07) and change request (DEP-04) | IKE/IPsec settings received (Q4). Still needed: static-IP confirmation and DNS decision. Connectivity to 172.18.1.245:1433 is not yet tested. | Thu Dec 3 call | Matt Schiefelbein | In progress |
| SDEDBPROD approach and owner (item 4.4, DEP-11) | Decides whether DMS reads base tables after a compress to state 0, or `_evw` views. Until decided, SDEDBPROD is skipped (section 3). | Was Mon Nov 23 | Noah Jackson (interim), GIS admin not named | Open, overdue |
| Geometry storage and largest shape size (item 4.4) | Shape columns copy as text only where DMS supports the type. Limited-LOB mode with a size cap (example 64 KB, not validated) can truncate very large shapes. | Before SDEDBPROD is loaded | GIS admin | Open |
| Daily load window and blackout periods (item 4.5, DEP-12) | Sets the DMS schedule and the GIS compress timing. | Before scheduled runs, Mon Dec 7 | Noah Jackson, DBAs | Open |
| Masked column and classification rules (item 6.2, DEP-16) | Defines the Lake Formation data filter at step D8 and the User A/B/C results. | Fri Dec 4 | Noah Jackson, Matt Schiefelbein | Classification answered (Q6, all Internal). Masked column open: demonstration column for Matt Schiefelbein to approve. |
| Entra groups, app registrations and test users (DEP-14) | Needed for steps I1 to I3, the Gateway authorizer and the permission tests. | Session Thu Dec 3 or Fri Dec 4 | Matt Schiefelbein | Open |
| Identity propagation to Athena (SOW Assumption 8, DEP-27) | If it fails, permissions are by Entra group with user logging in the application. Group fallback proposed as the build default. | Wed Dec 2; written acceptance by Fri Dec 4 | Solution Architect (test), Noah Jackson (accepts fallback) | Open |
| Log retention, log readers and alarm recipients (item 10.1, DEP-24) | Sets retention and access for the audit logs in section 7. | Mon Dec 7 | Mitsui InfoSec | Answered (Q9). Entra group for log readers still to come. |
| Claude Desktop connection method (item 8.1, DEP-20) | May require the Gateway to be internet-reachable. | Wed Dec 9 | Mitsui InfoSec | Approved (Q11). Claude Desktop user list still open. |

## Change log

| Date | Version | Change |
|---|---|---|
| 2026-11-19 | 0.1 | First version. |
| 2026-12-03 | 0.2 | Aligned with the InfoSec review questions and the Dec 2 replan: proposed row limits and timeouts (assumption 3); tool compute named; SDEDBPROD shown as still undecided, with the skip behaviour in the load flow; single SQL Server instance, TLS and credential handling in D1 and D2; model data flow and US inference profile in section 4; Entra session and identity fallback status; log retention and readers pending InfoSec; timeline replanned; open items updated with owners, dates and status. |
| 2026-12-03 | 0.3 | Recorded the InfoSec answers approved by Matt Schiefelbein and Noah Jackson: row limits approved (assumption 3); IPsec settings and VPN conditions (D2); classification and demonstration masked column (D8); approved models (section 4); Claude Code and Claude Desktop decision (section 5); log retention and readers (section 7); approvals done in the timeline; section 9 status updated. |
