# F02-S01 service availability in us-east-1

Checked 2026-11-22 against AWS documentation (no AWS account call). Home Region `aws_home_region` = us-east-1. Result values: `available`, `limited`, `missing`. "Limited" means the service exists in us-east-1 with a constraint that affects the design. Account-level proof (quotas, model access, a working call) comes later in F02-S08 and the F06 spikes.

| # | Service | Result | Note | Source |
|---|---|---|---|---|
| 1 | AgentCore Gateway | available | Listed as supported in us-east-1, us-east-2 and us-west-2. | https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-regions.html |
| 2 | AgentCore Identity | available | Listed as supported in all three Regions. | https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-regions.html |
| 3 | AgentCore Runtime | available | Both microVM and Instances forms are listed as supported in us-east-1. | https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-regions.html |
| 4 | AgentCore Policy | available | "Policy in AgentCore" is listed as supported in us-east-1, us-east-2 and us-west-2. Closes the Policy part of risk 17. | https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-regions.html |
| 5 | S3 Tables | available | The `s3tables.us-east-1.amazonaws.com` endpoint exists. Default quota: 100 table buckets per Region and account. | https://docs.aws.amazon.com/general/latest/gr/s3.html |
| 6 | Lake Formation with S3 Tables | available | The S3 Tables catalog integration supports table-level, column-level and row-level grants. No Regional restriction is documented. Enabling Lake Formation control removes existing IAM-based access to the tables, so grants must be in place first. Not proven in the account until F05-S05. | https://docs.aws.amazon.com/lake-formation/latest/dg/create-s3-tables-catalog.html and https://docs.aws.amazon.com/lake-formation/latest/dg/change-access-iam-to-lf.html |
| 7 | Identity-aware Athena workgroups | limited | us-east-1 is a supported Region. Constraints: queries cannot run from the Athena console and run through EMR Studio or SageMaker Unified Studio; no support for federated access with the JDBC and ODBC drivers or for Athena for Spark; default query timeout 30 minutes (maximum 1 hour); entitlement changes can take up to an hour; the workgroup type cannot be changed after creation. Whether the tool Lambdas can call Athena with a propagated identity is tested in the F06-S06 spike. | https://docs.aws.amazon.com/athena/latest/ug/workgroups-identity-center.html |
| 8 | Claude model access in Bedrock | limited | Claude models are documented for us-east-1, and the US geographic inference profile routes inside US Regions. Account-level access (Anthropic first-use form, default quotas) is not confirmed. A model listed as legacy in us-east-1 has an end-of-life date of 2026-11-26, so the model choice must avoid it. Confirmed by a real call in F02-S08. | https://docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.html and https://docs.aws.amazon.com/bedrock/latest/userguide/cross-region-inference.html |

Eight services: the task list names seven items ("S3 Tables with Lake Formation" is one). It is split into rows 5 and 6 to match the story's eight.

## Account check, 2026-11-30

Read-only list calls run by Soma Muniyappa in CloudShell, account `166390307071`, role `CapNexusDeploymentRole`, Region us-east-1. This is the POC account (RAID D-15, superseding the Blank Canvas `108953016877` choice in D-14).

| # | Service | Call | Result |
|---|---|---|---|
| 1 | AgentCore Gateway | `bedrock-agentcore-control list-gateways` | AccessDenied, explicit deny in SCP `p-qsjzj34m` |
| 2 | AgentCore Identity | `bedrock-agentcore-control list-oauth2-credential-providers` | AccessDenied, explicit deny in SCP `p-qsjzj34m` |
| 3 | AgentCore Runtime | `bedrock-agentcore-control list-agent-runtimes` | AccessDenied, explicit deny in SCP `p-qsjzj34m` |
| 4 | AgentCore Policy | `bedrock-agentcore-control list-policy-engines` | AccessDenied, explicit deny in SCP `p-qsjzj34m` |
| 5 | S3 Tables | `s3tables list-table-buckets` | AccessDenied, explicit deny in SCP `p-qsjzj34m` |
| 6 | Lake Formation | `lakeformation get-data-lake-settings` | AccessDenied, explicit deny in SCP `p-qsjzj34m` |

The console Gateways page shows an empty list with no error banner, but its call is denied too. CloudTrail event `ListGateways` at 2026-11-30T17:56:57Z (browser user agent, request ID `b038fd47-4201-4d49-bd5a-44b46c365107`) has `errorCode` `AccessDenied`, and the browser's network response carries the same SCP message.

SCP `p-qsjzj34m` (`AdvancedModeRegionRestrictionSecurityControlPolicy`, management account `463768556578`), statement `UsEast1Partitional`, denies in us-east-1 every action not on its allow list, except for Control Tower roles. `bedrock-agentcore`, `s3tables`, `lakeformation`, `glue`, `athena`, `dms`, `lambda`, `secretsmanager`, `ssm`, `events` and most `s3` and `ec2` actions are not on it. Bedrock model invocation is allowed. The services exist in us-east-1 (rows 1 to 6 above stay `available`), but the policy blocks them for CapNexus. RAID R-04.

## Account recheck, 2026-12-02

Mitsui changed SCP `p-qsjzj34m`. Soma Muniyappa reran the six calls above, plus list calls for Glue, Athena, DMS, Lambda, Secrets Manager, SSM, EventBridge, S3, EC2, KMS, CloudFormation, SNS, CloudWatch, Logs, Identity Center, Bedrock and IAM, in CloudShell (account `166390307071`, `CapNexusDeploymentRole`, us-east-1). All of them are allowed. `iam simulate-principal-policy` for 28 create and write actions returns `AllowedByOrganizations: True` for each one. The spend-limit SCPs are not covered by this check. Full output: `scp-recheck-2026-12-02.txt`. RAID R-04 is closed.

## Gaps for the RAID log

- Row 7: RAID R-02.
- Row 8: RAID R-03.
- Rows 1 to 6 blocked by SCP `p-qsjzj34m` in us-east-1: RAID R-04 (closed 2026-12-02 after the recheck above).

Soma records the design response for each gap in the RAID log (F02-S01 gate).
