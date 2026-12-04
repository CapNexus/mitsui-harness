---
id: F04-S02
feature: F4
title: Define DMS, staging bucket and source secrets as code
tier: build
executor: agent
owner: Venkat
repo: project-mep-AWS-Code
status: done
sow: D3
due: 2026-11-24
blocked_by: []
depends_on_stories: [F02-S12]
params: [sql_server_endpoints, onprem_cidrs, secret_dms_mepwell, secret_dms_sdedbprod, secret_dms_meps_aries, aws_home_region, geometry_lob_max_kb, dms_min_capacity_dcu, dms_max_capacity_dcu, staging_retention_days, dms_source_ssl_mode, secrets_manager_endpoint_override]
human_gates: []
---

## Story

As Venkat (DevOps), I want the DMS replication, the three source endpoints, the S3 staging bucket and the source credentials defined in CDK, so that the copy can be deployed and rebuilt from the repository with no console work.

## Context

Data flow steps D1 to D4. DMS reads with a SQL-authenticated, read-only login. Credentials live in Secrets Manager under the customer-managed KMS key from F2. DMS runs only in the DMS subnet from F3, which is the only subnet with a route to the VPN. DMS Serverless is the proposed default (bills only while a task runs). DMS cannot write to S3 Tables, so it writes CSV or Parquet to a regular staging bucket.

Endpoints and secrets use placeholders from `config/parameters.md`. The harness never sees the secret values. A human enters them in F04-S09.

Out of scope: table mappings (F04-S03), the load into S3 Tables (F04-S05), alarms (F04-S07).

## Decisions (planning clarification, 2026-12-01)

These answer the F04-S02 analysis questions. They are build decisions for the Code
repository. They do not resolve the live dependencies below.

**Replication layout.** Three DMS Serverless full-load replication configs, three SQL
Server source endpoints and three S3 target endpoints. All three targets write to one
staging bucket, each under its own `BucketFolder`. They share one replication subnet
group and the imported baseline DMS security group.

| Database | Source endpoint `DatabaseName` | Secret | Target `BucketFolder` | Replication config |
|---|---|---|---|---|
| MEPWELL | `MEPWELL` | `wda/dms/mepwell` | `mepwell` | MEPWELL source to `mepwell` target |
| SDEDBPROD | `SDEDBPROD` | `wda/dms/sdedbprod` | `sdedbprod` | SDEDBPROD source to `sdedbprod` target |
| MEPS_ARIES | `MEPS_ARIES` | `wda/dms/meps_aries` | `meps_aries` | MEPS_ARIES source to `meps_aries` target |

**Confirmed source connection inputs.** Matt Schiefelbein confirmed by email on
2026-12-01 that the SQL Server port is TCP 1433. On the 2026-12-01 call and Teams chat he
confirmed that MEPWELL, SDEDBPROD and MEPS_ARIES are all on `172.18.1.245`, and that the
on-prem CIDR is `172.18.0.0/22`. These are confirmed connection inputs only. Whether 1433
is a fixed-port configuration, and whether the sources are reachable, have not been
tested (F03-S06, F04-S09).

**Configuration.** Offline example values, clearly labelled as examples, are used for
synth and unit tests. Real deployment values come from typed deployment configuration
under their `config/parameters.md` names. A missing value fails synth naming the
parameter. The typed names for this story are:

| Config name | Offline example | Meaning |
|---|---|---|
| `dms_min_capacity_dcu` | `2` | Minimum DCU per replication config |
| `dms_max_capacity_dcu` | `8` | Maximum DCU per replication config |
| `staging_retention_days` | `30` | Staging bucket lifecycle expiration |
| `dms_source_ssl_mode` | `require` | SSL mode of each SQL Server source endpoint (minimum `require`) |
| `secrets_manager_endpoint_override` | offline DNS fixture | Secrets Manager private-endpoint DNS name |
| `geometry_lob_max_kb` | `64` | DMS limited-LOB cap |

The capacity, retention and LOB examples are offline values, not approved live settings.
No baseline SSM parameter is defined for the endpoint override; none is invented here.

**TLS to the sources.** Each SQL Server source endpoint requires TLS. `require` is the
minimum SSL mode. DMS supports `require` and `verify-full` for SQL Server, and not
`verify-ca`. Live TLS and certificate validation are pending. Whether `verify-full` can be
used depends on the server certificate and CA chain, and that has not been checked.

**Staging bucket.**
- Parquet output.
- SSE-KMS with the imported baseline key (`/mep/baseline/kms/key-arn`).
- Public access blocked and TLS enforced.
- Retention configurable as a lifecycle rule. It is not fixed in code.
- Each S3 target endpoint has its own access role, with only these permissions:
  - `s3:PutObject`, `s3:DeleteObject` and `s3:PutObjectTagging` on objects under that
    target's database prefix (`mepwell/*`, `sdedbprod/*` or `meps_aries/*`);
  - `s3:ListBucket` on the staging bucket ARN;
  - `kms:GenerateDataKey` and `kms:Decrypt` on the imported baseline key ARN.

  Whether the baseline key policy actually allows these roles is unverified. It must be
  checked before deployment, and this story does not change the baseline key policy.
- Typed references to the bucket, the endpoints and the replication configs are exposed
  for downstream stories (F04-S03, F04-S05, F04-S07, F04-S08).

**Secrets.**
- The three named secrets (`wda/dms/mepwell`, `wda/dms/sdedbprod`, `wda/dms/meps_aries`)
  are created with the imported baseline key. Each gets a generated placeholder password
  at deployment. No real SQL credentials are written in code or config.
- The secret JSON uses the DMS fields `username`, `password`, `host` and `port`.
- Each source endpoint sets `DatabaseName`, `SecretsManagerSecretId` and
  `SecretsManagerAccessRoleArn`. It does not also set `ServerName`, `Port`, `Username` or
  `Password`.
- Each source endpoint passes `secretsManagerEndpointOverride=<configured DNS name>`
  through `CfnEndpoint.extraConnectionAttributes`, using
  `secrets_manager_endpoint_override`. `SqlServerSettings` has no dedicated property for
  it, and that is not a reason to defer it. An offline fixture is used until F03-S04
  (Uday) supplies the real value. That value is not in the ADR 0002 baseline contract
  today. Code reading it from `/mep/baseline/` first needs an Infrastructure change that
  publishes it (project-context rule context-6). This is an open item, not a Code
  workaround.
- A human supplies the actual credentials in F04-S09.
- Baseline key-policy access for DMS and Secrets Manager is unverified and must be checked
  before deployment. This story does not change the baseline key policy and does not add
  automatic suppressions of security findings.

**cdk-nag exceptions.**
- Every exception is resource-specific (`NagSuppressions.addResourceSuppressions` on the
  exact resource) and states a factual reason. There are no stack-wide or automatic
  suppressions.
- `AwsSolutions-IAM5` exceptions may cover only the wildcards this design needs: the
  object-prefix wildcards in the S3 target access roles (`mepwell/*`, `sdedbprod/*`,
  `meps_aries/*`), scoped with `appliesTo`.
- No exception may claim that DBA rotation of the source credentials is confirmed. It is
  not confirmed.
- The Code pipeline artifact bucket's `AwsSolutions-S1` exception (short-lived build
  artifacts, `lib/pipeline/pipeline-stack.ts`) does not carry over to the DMS staging
  bucket.
- Any finding without an agreed, factual exception is left unresolved and listed in the
  PR for review. It is not suppressed to make the build pass.

**Account-level DMS prerequisites.** These are outside the Code project stack and are
deployment prerequisites. Their existence and permissions are unverified.
- `dms-vpc-role`.
- `dms-cloudwatch-logs-role`.
- The service-linked role `AWSServiceRoleForDMSServerless`. DMS creates it when a
  replication first starts if it is absent. The identity that starts it then needs
  `iam:CreateServiceLinkedRole` for the service name `dms.amazonaws.com`.

F04-S02 creates only the project-specific endpoint access roles: the Secrets Manager
access role for the source endpoints and the S3 access role for the target endpoints.

**Mappings, capacity and LOBs.**
- Table mappings are offline fixtures, clearly labelled, until F04-S03 provides the
  approved mappings. This story does not start a replication or add a schedule.
- Capacity is configurable per replication config. 2 to 8 DCU per config is a provisional
  build assumption, not approved production sizing. With three configs the aggregate cost
  must be reassessed against `adr/WDA-POC-AWS-Run-Cost-Estimate.md`, which assumed one
  load.
- The LOB limit is configurable (`geometry_lob_max_kb`). The 64 KiB value is an example.
  It is not evidence that source LOBs fit, and it must be validated before real loads
  with the mapping and GIS work (F04-S03, F04-S10).

## Acceptance criteria

1. Given the CDK app, when it is synthesized, then it contains three DMS Serverless full-load replication configs, three SQL Server source endpoints and three S3 target endpoints. All three targets use one staging bucket, with `BucketFolder` values `mepwell`, `sdedbprod` and `meps_aries`. Each config pairs the matching source and target (MEPWELL to `mepwell`, SDEDBPROD to `sdedbprod`, MEPS_ARIES to `meps_aries`). Each source endpoint has its `DatabaseName`, reads its credentials from the matching secret (`wda/dms/mepwell`, `wda/dms/sdedbprod`, `wda/dms/meps_aries`) through `SecretsManagerSecretId` and `SecretsManagerAccessRoleArn`, sets no `ServerName`, `Port`, `Username` or `Password`, and requires TLS with SSL mode `require` or stricter. Each source endpoint has `extraConnectionAttributes` containing `secretsManagerEndpointOverride=<configured DNS name>` from `secrets_manager_endpoint_override`, and its SSL mode from `dms_source_ssl_mode`. Capacity (`dms_min_capacity_dcu`, `dms_max_capacity_dcu`), retention (`staging_retention_days`) and the LOB limit (`geometry_lob_max_kb`) come from typed configuration.
   - verify: `npm test` (CDK assertion tests) passes in `project-mep-AWS-Code`, including resource counts, the source/config/target pairing, the `BucketFolder` values and negative assertions on the forbidden endpoint properties.
2. Given the synthesized template, when it is checked, then the staging bucket writes Parquet, blocks public access, enforces TLS, is encrypted with SSE-KMS using the imported baseline key and has a configurable lifecycle retention. The three secrets use the same key and hold only generated placeholder passwords. Each source endpoint access role is limited to its own secret and the key. Each S3 target access role has exactly `s3:PutObject`, `s3:DeleteObject` and `s3:PutObjectTagging` on objects under its own database prefix, `s3:ListBucket` on the staging bucket ARN, and `kms:GenerateDataKey` and `kms:Decrypt` on the imported baseline key ARN. Actual key-policy access is unverified and is not changed by this story.
   - verify: CDK assertion tests, and `cdk-nag` (AwsSolutions pack) with no unsuppressed errors. Every exception is resource-specific with a factual reason, as set out under "cdk-nag exceptions". `AwsSolutions-IAM5` covers only the needed object-prefix wildcards. Any unresolved finding is listed in the PR for review rather than suppressed.
3. Given the synthesized template, when it is checked, then the replication subnet group uses the imported baseline DMS subnet IDs (`/mep/baseline/subnets/dms`), every replication config attaches the imported baseline DMS security group (`/mep/baseline/sg/dms`), and the Code app creates no subnets, security groups, security group rules or routes.
   - verify: CDK assertion tests on the replication subnet group and each config's security groups, and resource counts of zero for `AWS::EC2::Subnet`, `AWS::EC2::SecurityGroup`, security group ingress and egress rules, and `AWS::EC2::Route`.
   - The network rules (DMS egress only to `sql_server_cidrs` on the SQL Server port and to the endpoints; `onprem_cidrs` is the VPN routing range, F03-S05 decision of 2026-12-04) and private Secrets Manager access are verified in `project-mep-AWS-Infrastructure` (F03-S02, F03-S04). That verification is not part of this story and is not claimed as passed here.
4. Given the synthesized template, when it is checked, then no DMS endpoint has SQL Server as a target, so nothing can write back to the sources (feature criterion 9).
   - verify: CDK assertion test fails if any endpoint with engine `sqlserver` has type `target`.
## Dependencies

| ID | Type | What the story needs | Placeholder used until resolved |
|---|---|---|---|
| DEP-07 | A+D | SQL Server hosts, ports, on-prem CIDRs. Confirmed inputs: `172.18.1.245`, TCP 1433, `172.18.0.0/22` (Matt Schiefelbein, 2026-12-01). Fixed-port configuration and connectivity not tested | `sql_server_endpoints`, `onprem_cidrs` (offline examples in synth and tests) |
| DEP-09 | B | Read-only SQL logins | Secret names only. Generated placeholder passwords at deployment; real values entered by a Mitsui person in F04-S09 (InfoSec Q5: CapNexus never sees them). |
| DEP-11 | E | SDEDBPROD approach and owner (open). This offline build uses inert mapping fixtures, does not select a GIS approach and does not start replication | `geometry_lob_max_kb` = 64, an unvalidated example |

Reads the KMS key, the DMS subnets and the DMS security group from the baseline contract (`/mep/baseline/kms/key-arn`, `/mep/baseline/subnets/dms`, `/mep/baseline/sg/dms`, ADR 0002) through the F02-S12 lookup module. It never creates or changes them; unit tests use the stub values.

Other open items. None of them blocks the offline build, and none is resolved by it:
- The Secrets Manager private-endpoint DNS name comes from F03-S04 (Infrastructure,
  Uday). It is not yet in the ADR 0002 contract, so publishing it needs an Infrastructure
  change. An offline fixture is used until then.
- Baseline KMS key-policy access for DMS and Secrets Manager is unverified. It must be
  checked before deployment.
- `dms-vpc-role`, `dms-cloudwatch-logs-role` and `AWSServiceRoleForDMSServerless` (or
  permission to create it) are account prerequisites. Their existence is unverified.
- Live TLS and certificate validation for the SQL Server endpoints are pending.
- The approved table mappings come from F04-S03. Offline fixtures are used until then.
- Capacity sizing is provisional (2 to 8 DCU per config). The aggregate cost of three
  configs needs reassessing.

## Evidence

PR with passing tests and the `cdk-nag` report.

## Status log

- 2026-11-19: created
- 2026-11-19: repo moved to project-mep-AWS-Code (ADR 0002: project infrastructure lives with the project)
- 2026-11-19: depends on F02-S12 (project CDK app and baseline lookup in Code)
- 2026-12-01: planning clarification for the F04-S02 analysis questions. Recorded the decisions: three DMS Serverless full-load configs, three sources and three targets sharing one staging bucket (`BucketFolder` `mepwell`, `sdedbprod`, `meps_aries`); imported baseline subnets and security group, with Code creating no network resources; Parquet with SSE-KMS on the baseline key; three secrets with generated placeholder passwords and `SecretsManagerSecretId`/`SecretsManagerAccessRoleArn`; TLS `require` minimum; typed Secrets Manager endpoint override with an offline fixture; account-level DMS role prerequisites; offline mapping fixtures; configurable capacity (2 to 8 DCU provisional), retention and LOB limit. Recorded Matt Schiefelbein's 2026-12-01 confirmation of TCP 1433, host `172.18.1.245` and `172.18.0.0/22` as connection inputs only (not tested). Rewrote criteria 1 to 3. Live dependencies are not resolved. Status stays ready.
- 2026-12-01: implementation preparation after PR #27. Corrected DEP-11 to type E (SDEDBPROD approach and owner, open); the offline build uses inert mapping fixtures and selects no GIS approach. Registered the typed config names `dms_min_capacity_dcu`, `dms_max_capacity_dcu`, `staging_retention_days`, `dms_source_ssl_mode` and `secrets_manager_endpoint_override`, with offline examples that are not approved live settings. Required `secretsManagerEndpointOverride` through `CfnEndpoint.extraConnectionAttributes`. Recorded the cdk-nag exception rules. TCP 1433 stays confirmed but untested; live IAM, KMS, credentials and endpoint prerequisites stay unverified. Status stays ready.
- 2026-12-02: done. Soma approved and squash-merged [Code PR #3](https://mepusa.ghe.com/MEPUSA/project-mep-AWS-Code/pull/3) as `c1adce0`. Hosted CI passed on the PR. One AC1 test assertion (expected folder order) was corrected before merge and disclosed in the PR. Live deployment and replication are pending.
- 2026-12-03: InfoSec Q5 confirmed the credential handling: Mitsui enters the passwords into Secrets Manager and CapNexus never sees them; the login is disabled at POC end. Q12: the staging files and secrets are deleted within 30 days of a tear-down. No change to this story's build.
