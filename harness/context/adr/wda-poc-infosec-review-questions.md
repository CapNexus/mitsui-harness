<!-- Generated from adr/WDA-POC-InfoSec-Review-Questions.docx by .bootstrap/prepare_inputs.py. Do not edit. -->

Well Data Assistant POC

Information security review: questions for Mitsui InfoSec

## 1. Purpose

The Well Data Assistant POC copies approved SQL Server tables into Mitsui's AWS account and lets named users ask questions about them in plain English through Microsoft Teams, Claude Code and Claude Desktop. Before any data leaves the data center, we need Mitsui InfoSec to review the design and answer the questions in this document.

CapNexus already has access to the POC AWS account, so vendor access is not asked again here.

## 2. How to use this document

Each question has the same parts:

What we ask: the decision or information we need.

Why we ask: what it is used for and the controls already in the design.

How to answer: who can answer and where the information comes from.

Sample answer: an example of the form of an answer. It is not a recommendation of Mitsui policy; replace it with your decision.

Your answer: please write the answer, any conditions, your name and the date in the yellow box.

A conditional approval is welcome. List the conditions, and CapNexus confirms in writing how each one is met. Please return the completed document by email; we record each answer in the POC evidence.

## 3. POC at a glance

Data copy: once a day, AWS DMS reads the approved tables over a private site-to-site VPN using a read-only SQL login and an encrypted connection. The copy is one-way.

Storage: Mitsui's POC AWS account, us-east-1 only. Encrypted at rest, with a Mitsui customer-managed KMS key for staging, secrets and logs.

Access control: AWS Lake Formation grants access per Entra ID group. One sensitive column is masked for users outside the permitted group.

Read-only assistant: the assistant can only list tables, describe columns, sample rows and run SELECT. AgentCore Policy refuses any other request, and Lake Formation also refuses writes. The assistant has no network path to the on-premises databases.

Model: Claude on Amazon Bedrock through the US-only inference profile.

Sign-in and audit: users sign in with their own Entra accounts; every question is logged against the named user.

Related documents: architecture diagram (WDA-POC-Architecture), data workflow (WDA-POC-Data-Workflow), model selection recommendation (model-selection-recommendation).

## 4. Summary of questions

## 5. Questions

### A. Reviewer and approval process

Q1. Who reviews and approves security for this POC?

Tracking reference: DEP-05; Client Dependencies item 1.3

Q2. What form of approval do you accept?

Tracking reference: DEP-05

### B. Network connection (site-to-site VPN)

Q3. Do you approve the site-to-site VPN between the Mitsui data center and the POC AWS account?

Tracking reference: DEP-05, DEP-07; Client Dependencies items 3.1 to 3.3

Q4. Does Mitsui have required VPN encryption settings?

Tracking reference: DEP-07

### C. Copying data into AWS

Q5. Do you approve copying the approved tables into the POC AWS account?

Tracking reference: DEP-05, DEP-10; Client Dependencies item 1.4

Q6. What classification and contractual limits apply to this data?

Tracking reference: DEP-05, DEP-10, DEP-16; Client Dependencies items 1.4, 6.2

### D. Use of the AI model (Claude on Amazon Bedrock)

Q7. Do you approve sending question text and query data to Claude on Amazon Bedrock?

Tracking reference: DEP-05, DEP-06; Client Dependencies item 1.3

Q8. Are there columns or tables that must never be sent to the model?

Tracking reference: DEP-10, DEP-16

### E. Audit logs

Q9. Is it acceptable to keep prompts and responses in the encrypted audit log, and who may read it?

Tracking reference: DEP-24; Client Dependencies item 10.1

### F. Internet-facing access

Q10. Do you approve one internet-facing endpoint for the Microsoft Teams bot?

Tracking reference: DEP-05; Client Dependencies items 3.5, 7.1

Q11. Do you approve how Claude Code and Claude Desktop connect for IT/PMO users?

Tracking reference: DEP-20, DEP-15; Client Dependencies item 8.1

### G. After the POC

Q12. What must happen to the copied data and logs when the POC ends?

Tracking reference: DEP-28; Client Dependencies item 10.2

## Appendix A. Site-to-site VPN settings (AWS side, as designed)

## Appendix B. Data sent to the model while answering one question

The assistant answers a question in several steps. At each step, the model receives only what is listed here, and only for data the asking user is allowed to see.

Limits are the proposed POC defaults and are configuration settings. Steps 5 and 6 contain real data values.

## Change log

| Item | Detail |

| Client | Mitsui E&P USA (SOW Mitsui.CapNexus.SOW2026001) |

| Prepared by | CapNexus, Soma Muniyappa (Solution Architect) |

| For | Mitsui InfoSec reviewer, through Noah Jackson |

| Version and date | Version 0.1, Dec 2, 2026. Status: sent for answers |

| First answers needed by | Thu Dec 3, 2026 (Q1, Q2); the rest by the dates shown per question |

| # | Question | Needed by | Status |

| Q1 | Who reviews and approves security for this POC? | Thu Dec 3, 2026 |  |

| Q2 | What form of approval do you accept? | Thu Dec 3, 2026 |  |

| Q3 | Do you approve the site-to-site VPN between the Mitsui data center and the POC AWS account? | Fri Dec 4, 2026 (before traffic opens) |  |

| Q4 | Does Mitsui have required VPN encryption settings? | Fri Dec 4, 2026 |  |

| Q5 | Do you approve copying the approved tables into the POC AWS account? | Fri Dec 4, 2026 |  |

| Q6 | What classification and contractual limits apply to this data? | Fri Dec 4, 2026 |  |

| Q7 | Do you approve sending question text and query data to Claude on Amazon Bedrock? | Mon Dec 7, 2026 |  |

| Q8 | Are there columns or tables that must never be sent to the model? | Mon Dec 7, 2026 |  |

| Q9 | Is it acceptable to keep prompts and responses in the encrypted audit log, and who may read it? | Mon Dec 7, 2026 |  |

| Q10 | Do you approve one internet-facing endpoint for the Microsoft Teams bot? | Tue Dec 8, 2026 |  |

| Q11 | Do you approve how Claude Code and Claude Desktop connect for IT/PMO users? | Wed Dec 9, 2026 |  |

| Q12 | What must happen to the copied data and logs when the POC ends? | Mon Dec 14, 2026 |  |

| What we ask | The name of the person or team who reviews the POC for Mitsui, their expected turnaround, and whether a Mitsui & Co. (parent company) security or compliance review also applies. |

| Why we ask | The POC copies Mitsui data out of the data center into AWS and uses a large language model. These are the reviews most likely to take more than a week, so we need to start them now. Questions Q2 to Q12 need one accountable reviewer so the answers are consistent and can be recorded as evidence. |

| How to answer | Noah Jackson names the reviewer, or confirms that he or Matt Schiefelbein approves directly. If a parent-company review applies, name the contact and the expected lead time. |

| Needed by | Thu Dec 3, 2026 |

| Sample answer (example only) | Reviewer: <name>, IT Security, Mitsui E&P USA. Turnaround: 3 business days per item. No separate Mitsui & Co. review is needed for a POC with no production data changes. |

| Your answer | Matt. S (Senior Manager). Turnaround: 5 business days – Pending availability. No other person is needed to approve. |

| Conditions (if any) | Noah or Sean can be backup and included in all approval correspondence. |

| Answered by and date | Noah Jackson, Manager IT/PMO, Mitsui E&P USA. Dec 3, 2026 |

| What we ask | How approvals should be given and recorded: email, a signed form, a ticket in your system, or a conditional approval with a list of conditions. |

| Why we ask | Several acceptance criteria need the approval saved as evidence before the work happens (for example, before the first data load). We will store the approval in the POC evidence pack in the format you choose. |

| How to answer | State the format. If approvals are conditional, list the conditions; CapNexus confirms in writing how each condition is met. |

| Needed by | Thu Dec 3, 2026 |

| Sample answer (example only) | Email approval from the reviewer is sufficient. Conditional approvals will be listed in the reply, and CapNexus confirms each condition before go-live. |

| Your answer | Email approval is sufficient |

| Conditions (if any) | CapNexus confirms in writing (email) how each condition is met before the gate it affects (for example, before the first data load, before the bot endpoint goes live). A change to an approved design (new tables, new Region, new model provider, new internet-facing endpoint) needs a new email approval before it is made. |

| Answered by and date | Noah Jackson, Manager IT/PMO, Mitsui E&P USA. Dec 3, 2026 |

| What we ask | Approval of the VPN design (Appendix A) before it carries traffic. |

| Why we ask | The VPN is the only path from AWS to the SQL Server that holds MEPWELL, SDEDBPROD and MEPS_ARIES. It is a change to Mitsui's network perimeter. Design: two IPsec tunnels from an AWS virtual private gateway to the Mitsui Palo Alto firewall, static routes to the SQL Server subnet only. Only the data-copy (DMS) subnet in AWS can use the VPN; the assistant and its tools have no network path to the on-premises databases. |

| How to answer | Review Appendix A and the architecture diagram (WDA-POC-Architecture). Matt Schiefelbein's team confirms the firewall side: allow only the AWS DMS subnet, to TCP 1433 on 172.18.1.245. |

| Needed by | Fri Dec 4, 2026 (before traffic opens) |

| Sample answer (example only) | Approved. Conditions: (1) firewall rule limited to the AWS DMS subnet and TCP 1433 on the SQL Server; (2) tunnel logs retained for the POC; (3) VPN disabled when the POC ends unless Mitsui decides to keep it. |

| Your answer | Approved. Conditions: (1) firewall rule limited to the AWS DMS subnet and TCP 1433 on the SQL Server; (2) tunnel logs retained for the POC; (3) VPN disabled when the POC ends unless Mitsui decides to keep it. |

| Conditions (if any) | N/A |

| Answered by and date | Noah Jackson, Manager IT/PMO, Mitsui E&P USA. Dec 3, 2026 |

| What we ask | Any mandatory IKE/IPsec settings (encryption, integrity, Diffie-Hellman group, lifetimes) or a Mitsui VPN standard we must follow. |

| Why we ask | The AWS side is already defined with IKEv2, AES-256-GCM, SHA2-384 and DH group 20 (Appendix A). Both sides must match, and your standard may require different values. |

| How to answer | Confirm Appendix A is acceptable, or send the required values. Matt Schiefelbein confirms the Palo Alto (PA-1410, PAN-OS 11.2) supports them. |

| Needed by | Fri Dec 4, 2026 |

| Sample answer (example only) | Appendix A meets the Mitsui standard. Use IKEv2, AES-256-GCM, SHA2-384, DH group 20; phase 1 lifetime 8 hours, phase 2 lifetime 1 hour. |

| Your answer | Use IKEv2, AES-256-GCM, SHA2-384, DH group 20; phase 1 lifetime 8 hours, phase 2 lifetime 1 hour. |

| Conditions (if any) | N/A |

| Answered by and date | Noah Jackson, Manager IT/PMO, Mitsui E&P USA. Dec 3, 2026 |

| What we ask | Approval to copy the tables on the signed approved-table list from MEPWELL, SDEDBPROD and MEPS_ARIES into Mitsui's POC AWS account once a day for the length of the POC. |

| Why we ask | This is the first time this data leaves the Mitsui data center. The approval is a hard stop before the first load, which must run by about Mon Dec 7 so the two-week unattended-load window can start on Dec 14. Controls: read-only SQL login (Mitsui DBAs create it; a person enters the password into AWS Secrets Manager; CapNexus never sees it); encrypted connection to SQL Server (TLS required); data stays in Mitsui's AWS account in us-east-1; encryption at rest, with the Mitsui customer-managed KMS key for staging, secrets and logs; only approved tables are copied, and nothing is written back to the source. |

| How to answer | Data owners review the table inventory (DBA scripts A1, A3, A4) and mark each table Approved, Approved with masking, or Not approved. The reviewer approves the copy of that list. |

| Needed by | Fri Dec 4, 2026 |

| Sample answer (example only) | Approved for the tables on the signed list dated <date>. Tables marked Not approved must not be copied. The copy must be deleted within 30 days of the POC ending unless Mitsui decides to keep the environment. |

| Your answer | Yes, all tables that (will be provided). Are approved to be migrated. The copy must be deleted within 30 days of the POC ending unless Mitsui decides to keep the environment. |

| Conditions (if any) | Read-only SQL login exactly as in D1 of the data workflow (db_datareader, VIEW DATABASE STATE, VIEW DEFINITION; no sysadmin or db_owner). Mitsui enters the password into Secrets Manager; CapNexus never sees it. The login is disabled at the end of the POC. |

| Answered by and date | Noah Jackson, Manager IT/PMO, Mitsui E&P USA. Dec 3, 2026 |

| What we ask | The data classification of MEPWELL, SDEDBPROD and MEPS_ARIES, and any contractual limits on copying or analyzing them, for example joint-venture partner data, royalty-owner data, reserves and economics figures, or price decks. |

| Why we ask | Economics and reserves data is the most sensitive data in scope. The classification decides which tables are approved, which column is masked, and which Entra groups may see what. |

| How to answer | Name the classification level of each database, or of each table where it differs. List contractual restrictions and the tables they affect. |

| Needed by | Fri Dec 4, 2026 |

| Sample answer (example only) | MEPWELL: Internal. SDEDBPROD: Internal. MEPS_ARIES: Confidential. Royalty-owner and lessor columns are restricted to the economics-sensitive group. Joint-venture partner tables are Not approved for the POC. |

| Your answer | MEPWELL: Internal. SDEDBPROD: Internal. MEPS_ARIES: Internal. There is no confidential or sensitive data |

| Conditions (if any) | NA |

| Answered by and date | Noah Jackson, Manager IT/PMO, Mitsui E&P USA. Dec 3, 2026 |

| What we ask | Approval to send question text, table and column descriptions, a few sample rows and query results to Claude on Amazon Bedrock while the assistant answers a question (Appendix B lists exactly what is sent at each step). |

| Why we ask | The model cannot write correct SQL or summarize results without seeing table structure and some data. This is the main new data flow in the POC. Controls: only data the asking user is already allowed to see is sent (Lake Formation enforces permissions per Entra group); tables not approved are never copied, so they can never be sent; the masked column is never sent for users outside the permitted group; requests use the US-only inference profile, so they are processed in US Regions only; volume is capped per call (Appendix B). AWS documents that Amazon Bedrock does not use prompts and responses to train models and does not share them with model providers. We recommend the reviewer confirm this in the AWS Bedrock data-protection documentation. |

| How to answer | Review Appendix B and the model selection recommendation (model-selection-recommendation), section 8. |

| Needed by | Mon Dec 7, 2026 |

| Sample answer (example only) | Approved for Claude on Amazon Bedrock using the US inference profile only. Conditions: the row limits in Appendix B stay in place; no other model provider or Region is used without a new review. |

| Your answer | Approved for Claude on Amazon Bedrock using the US inference profile only. Conditions: the row limits in Appendix B stay in place; no other model provider or Region is used without a new review. |

| Conditions (if any) | Models limited to Claude Opus 5.5 (default) and Claude Sonnet 5.5 (comparison). Claude Fable 5.x is not used: AWS requires a data retention mode that keeps prompts and responses for human review for those models. |

| Answered by and date | Noah Jackson, Manager IT/PMO, Mitsui E&P USA. Dec 3, 2026 |

| What we ask | A list of columns or tables that must never reach the model, even for users who may see them in other systems. |

| Why we ask | Anything on this list is either left off the approved-table list or masked for everyone, so it cannot reach the model in any answer. |

| How to answer | List database, table and column names, or a rule (for example, every column holding a social security or bank account number). |

| Needed by | Mon Dec 7, 2026 |

| Sample answer (example only) | Never send: owner tax IDs, bank account numbers and personal contact details of royalty owners. The royalty interest percentage column is masked for users outside sg-wda-econ-sensitive. |

| Your answer | Anything not in the approved list. |

| Conditions (if any) | NA |

| Answered by and date | Noah Jackson, Manager IT/PMO, Mitsui E&P USA. Dec 3, 2026 |

| What we ask | Approval to store questions, tool calls, SQL, results and the model's prompts and responses in the audit log, the retention period, and the named people who may read these logs. |

| Why we ask | The acceptance criteria require every question to be traceable to a named user, the tool calls, the SQL, the time and the result size. Bedrock invocation logging stores the full prompts and responses, which contain business data. Logs are encrypted with the Mitsui customer-managed KMS key. Retention uses AWS defaults unless you set a period. |

| How to answer | Approve or adjust what is logged and the retention period. Name the people or groups who may read the logs, and the alarm email distribution list. |

| Needed by | Mon Dec 7, 2026 |

| Sample answer (example only) | Approved. Retain for 90 days, then delete. Log readers: <name>, IT Security, and <name>, IT Operations. Alarm emails to it-ops@<domain>. |

| Your answer | Approved to log questions, tool calls, SQL, result sizes and the full Bedrock prompts and responses in the encrypted audit log. Retention: Bedrock invocation logs (full prompts and responses) 90 days after the POC ends, then deleted. CloudTrail, AgentCore Observability and DMS logs: kept for the POC and 1 year after it ends. Readers of full prompts and responses: Anyone who has access to the control tower: AWSMEP-Management@mitsui-ep.com Alarm Distro: AWSMEP-Management@mitsui-ep.com |

| Conditions (if any) | Log access is granted through a named Entra group, and access to the log bucket is itself logged by CloudTrail. |

| Answered by and date | Noah Jackson, Manager IT/PMO, Mitsui E&P USA. Dec 3, 2026 |

| What we ask | Approval for one public HTTPS endpoint that receives messages from Azure Bot Service and passes them to the assistant. |

| Why we ask | Azure Bot Service delivers Teams messages over the internet, so the bot endpoint cannot be private. Controls: AWS WAF in front of the endpoint; every request must carry a valid Bot Framework token, and requests without one are rejected before they reach the assistant; the assistant and its tools stay in private subnets; answers respect each user's permissions. |

| How to answer | Approve, or state required controls (for example, rate limits or IP allow-listing of Azure Bot Service ranges). |

| Needed by | Tue Dec 8, 2026 |

| Sample answer (example only) | Approved with AWS WAF managed rules and a rate limit. The endpoint is removed at the end of the POC unless Mitsui decides to keep it. |

| Your answer | Approved with AWS WAF managed rules and a rate limit. The endpoint is removed at the end of the POC unless Mitsui decides to keep it. |

| Conditions (if any) | NA |

| Answered by and date | Noah Jackson, Manager IT/PMO, Mitsui E&P USA. Dec 3, 2026 |

| What we ask | Approval of the connection method for IT/PMO users who query the data from Claude Code and Claude Desktop, including acceptance that returned rows reach the Claude client and its model provider. |

| Why we ask | This is a different data flow from Q7. When IT/PMO users ask through Claude Code or Claude Desktop, the query results go to the Claude client and the model that client uses, not only to Claude on Amazon Bedrock. If Claude Desktop calls from Anthropic's cloud, the AgentCore Gateway must be reachable from the internet, protected by Entra sign-in (JWT authorizer). Users sign in with their own Entra accounts and MFA applies; only members of the IT/PMO tools group can use it; the same read-only tools and permissions apply. |

| How to answer | Approve the method, or limit it (for example, Claude Code only, on Mitsui-managed laptops). Confirm which devices and which Conditional Access policies apply. |

| Needed by | Wed Dec 9, 2026 |

| Sample answer (example only) | Approved for members of sg-wda-itpmo-tools on Mitsui-managed laptops only. Claude Desktop is approved for the POC; results may reach the client's model provider for the users named. |

| Your answer | Claude Code: approved for members of sg-wda-itpmo-tools on Mitsui-managed laptops, with Claude Code configured to use Claude on Amazon Bedrock. Model traffic then stays in Bedrock under the Q7 approval. Claude Desktop: approved for named users signed in to the Mitsui Claude Team plan, connecting to the Gateway as a custom connector. Mitsui accepts that the questions, tool results and answers in these sessions are processed by Anthropic under the Team plan's commercial terms, which exclude training on Mitsui data. Named users: Noah Jackson, add others. Personal Claude accounts (Free, Pro, Max) must not connect to the Gateway. |

| Conditions (if any) | 1. The same read-only tools, row limits and Lake Formation permissions apply as for Teams. 2. The Gateway is reachable from the internet only to serve these clients. It accepts only Entra tokens for the WDA-API audience issued to members of sg-wda-itpmo-tools, with WAF and a per-user rate limit as in Q10. 3. Entra access tokens for WDA-Clients use a short lifetime (1 hour or less), and sign-in requires MFA. 4. The Development Partner Program (or any setting that shares data for training) stays off on the Mitsui Claude Team plan. 5. Mitsui accepts that Claude Desktop sessions are logged at the Gateway (user, tool call, SQL, result size) but the conversation itself is held in the Claude Team plan, not in the AWS audit log. |

| Answered by and date | Noah Jackson, Manager IT/PMO, Mitsui E&P USA. Dec 3, 2026 |

| What we ask | Requirements for the data, logs and access at the end of the POC, for each outcome Mitsui may choose: keep, pause or tear down. |

| Why we ask | The readout ends with Mitsui's keep, pause or tear-down decision. Security requirements (deletion, evidence of deletion, removal of CapNexus access) shape the teardown and the runbook. |

| How to answer | State the requirement for each outcome and what evidence you need (for example, a teardown report). |

| Needed by | Mon Dec 14, 2026 |

| Sample answer (example only) | Tear down: delete the copied data, staging files and secrets within 30 days and send a teardown report. Keep or pause: data stays encrypted, and CapNexus access is removed at handover. |

| Your answer | Tear down: delete the copied data, staging files and secrets within 30 days and send a teardown report. Keep or pause: data stays encrypted, and CapNexus access is removed at handover. |

| Conditions (if any) | Evidence: a teardown report from CapNexus listing each resource deleted or disabled, with dates |

| Answered by and date | Noah Jackson, Manager IT/PMO, Mitsui E&P USA. Dec 3, 2026 |

| Setting | Value |

| AWS side | Virtual private gateway attached to the POC workload VPC |

| Mitsui side | Palo Alto PA-1410 (PAN-OS 11.2) as the customer gateway, public IP 64.125.72.210 |

| Tunnels | Two IPsec tunnels (for redundancy) |

| Routing | Static. AWS routes only to the on-premises network 172.18.0.0/22, and only from the data-copy (DMS) subnets |

| Allowed traffic | AWS DMS subnet to SQL Server 172.18.1.245, TCP 1433 (MEPWELL, SDEDBPROD and MEPS_ARIES on one instance) |

| IKE version | IKEv2 |

| Encryption | AES-256-GCM or AES-256 (phase 1 and phase 2) |

| Integrity | SHA2-384 or SHA2-256 |

| Diffie-Hellman groups | 20 or 21 |

| Lifetimes | Phase 1: 8 hours. Phase 2: 1 hour |

| Dead peer detection | Restart the tunnel on timeout |

| Logging | Tunnel logs to Amazon CloudWatch, encrypted with the Mitsui customer-managed KMS key |

| Not used | Transit Gateway, Direct Connect, network hub account |

| Step | What the model receives | Example | Limit per call |

| 1. Question | The question as the user typed it | Which wells produced more than 10,000 barrels last month? | One message |

| 2. Instructions | The assistant's fixed instructions and join rules (crosswalk) | Join MEPWELL to MEPS_ARIES on well ID | Fixed text |

| 3. List tables | Names of tables the user may see | well_header, monthly_production | 200 rows |

| 4. Describe columns | Column names, types and SME descriptions | api_number: the well's API number | 300 rows |

| 5. Sample rows | A few real rows, to see what values look like | 10 rows of well names, dates and volumes | 10 by default, 50 at most |

| 6. Query results | The real results of the SELECT the model wrote | The wells and volumes asked for | 1,000 rows |

| 7. Answer | The model returns a short table and the SQL it ran |  |  |

| Date | Change | By |

| 2026-12-02 | Version 0.1 sent for answers | Soma Muniyappa, CapNexus |

|  |  |  |
