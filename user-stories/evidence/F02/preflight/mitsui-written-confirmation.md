# F02-S01 Mitsui written confirmation of the Appendix B answers

Records who at Mitsui confirmed which Appendix B answer, when, and in which message. The first
three columns are copied from `appendix-b.md` (state of 2026-12-04). The last three columns are
left blank: Soma fills them in from Mitsui's written reply (Noah Jackson or Matt Schiefelbein).
Do not paste message bodies, credentials or external IDs here; give a reference only (sender,
subject line or ticket number).

Questions 5 and 8 need management-account access that CapNexus does not have. Criterion 6 of
F02-S01 requires a confirmer, a date and a message reference for each of them.

| # | Answer as recorded | Answered by | Mitsui confirmer | Date | Message reference |
|---|---|---|---|---|---|
| 1 | Organizations enabled, feature set ALL, management account 463768556578 | Soma CLI (2026-11-22) | | | |
| 2 | Five accounts including management; Log Archive (707641390779) and Audit (171584503454) exist | Soma CLI (2026-11-22) | | | |
| 3 | Control Tower landing zone exists, set up by Mitsui in the management account | Soma, from Mitsui's setup (2026-11-20, 2026-11-22) | | | |
| 4 | IAM Identity Center ACTIVE in us-east-1, Identity Center directory, one user; Entra switch planned in F06-S03 | Soma CLI and portal check (2026-12-04) | | | |
| 5 | Config trusted access enabled; Config recorder exists in management account 463768556578 (not verified by CLI); no recorder in 166390307071 | Soma CLI for trusted access; Soma statement for the management-account recorder (2026-12-04) | | | |
| 6 | Organization trail `aws-controltower-BaselineCloudTrail`; no organization-level GuardDuty, Security Hub or Macie | Soma CLI (2026-12-04) | | | |
| 7 | SCPs at Root and Security OU; Region restriction to us-east-1, us-east-2, us-west-2; us-east-1 opened for 166390307071 (Mitsui change 2026-12-02) | Soma CLI (2026-12-04) | | | |
| 8 | STS Regional endpoints in us-east-1, us-east-2, us-west-2 succeed from 166390307071 | Soma CLI (2026-12-04) | | | |
| 9 | AWS Marketplace not denied by any SCP; Budgets spend-limit SCPs may block new chargeable resources (DEP-26) | Soma CLI (2026-12-04) | | | |
| 10 | Root notices to the account root emails; billing contact IT.Procurement@mitsui-ep.com | Soma CLI and DEP-26 (2026-12-01, 2026-12-04) | | | |
| 11 | Project tag `mep-wda-poc`, no tag policies, VPN and KMS standards from InfoSec answers of 2026-12-03 | Soma and Mitsui InfoSec (2026-12-03, 2026-12-04) | | | |
| 12 | New account, default quotas; Bedrock quotas to reconfirm in F02-S08 | Kickoff | | | |
| 13 | No existing AWS-to-on-prem link; new site-to-site VPN to 172.18.0.0/22 (InfoSec Q3 approval 2026-12-03) | Soma CLI and InfoSec (2026-12-03, 2026-12-04) | | | |

## Request text for Soma to send

> To: Noah Jackson, Matt Schiefelbein
> Subject: WDA POC pre-flight: please confirm Appendix B answers (F02-S01)
>
> Hello Noah, hello Matt,
>
> For the pre-flight check we recorded answers to the 13 Appendix B questions. CapNexus has no
> role in the management account 463768556578, so we could confirm some of them only from the POC
> account 166390307071. Please confirm in writing, or correct, the following:
>
> 1. Question 5: AWS Config trusted access is enabled for the organization, and a Config recorder
>    and delivery channel exist in the management account 463768556578.
> 2. Question 8: STS endpoints are active in us-east-1, us-east-2 and us-west-2 for the
>    management account (we confirmed this only from 166390307071).
> 3. Question 3: The Control Tower landing zone in the management account is complete and
>    healthy.
> 4. Question 7: The service control policies listed in the attached table are the full set in
>    force, including the 2026-12-02 change that opens us-east-1 for 166390307071.
> 5. Question 12: No quota limits in the management account affect the POC.
>
> A short reply naming the question numbers is enough. Please do not send credentials or external
> IDs.
>
> Thank you,
> Soma

## Open checklist

| Gate (F02-S01) | Owner | State |
|---|---|---|
| Caller identity saved (criterion 5) | Soma | `caller-identity.txt` holds an entry of 2026-12-04; Soma confirms it counts |
| Written confirmation of management-account answers, questions 5 and 8 (criterion 6) | Noah Jackson or Matt Schiefelbein | Open until the table above is filled |
| Design responses for service gaps R-02 and R-03 (criterion 7) | Soma | Open until Soma records the dated response in `user-stories/raid-log.md` |

## Status log line (for Soma to add to the story)

`- YYYY-MM-DD: <gates closed>; open: <gate> (owner: <name>). Due 2026-11-17 missed; <reason>.`
