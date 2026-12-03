# Well Data Assistant POC: Claude model selection (recommendation)

Mitsui E&P USA and CapNexus, SOW Mitsui.CapNexus.SOW2026001.

Status: **approved** by Mitsui InfoSec on 2026-12-03 (InfoSec review Q7; Matt Schiefelbein and Noah Jackson): Claude Opus 5.5 default, Claude Sonnet 5.5 for comparison, US inference profile only, Appendix B row limits kept. Claude Fable 5.x is not used. Proposed by CapNexus on 2026-12-02. Region us-east-1. Prices are AWS list prices in USD, before tax, credits and discounts.

## 1. Decision requested

CapNexus asks Mitsui to agree to the following:

1. The assistant uses **Claude Opus 5.5** on Amazon Bedrock as its default model.
2. During the evaluation week, the frozen question set is also run on **Claude Sonnet 5.5**. If Sonnet 5.5 meets the same acceptance bar (at least 80% correct, typical answer within 60 seconds), the readout recommends it for the next phase because it costs half as much.
3. All model calls use the **US cross-Region inference profile**. Requests are processed only in US Regions. The global profile is not used.
4. Mitsui supports two account actions that are needed before the first model call (section 7).

The model is a configuration setting. Switching it later is a configuration change deployed through the normal pipeline, not a code change.

## 2. What the model has to do in this POC

The assistant answers business questions about MEPWELL, SDEDBPROD and MEPS_ARIES. For each question it finds the right tables, reads their descriptions, samples values, writes SQL (including joins across the three databases through the well-identifier crosswalk), runs it through the read-only tools, and replies with a short table and the SQL it ran. One question usually takes several model calls.

The acceptance criteria that depend on the model:

| Criterion | What it asks of the model |
|---|---|
| Question-set accuracy | At least 80% of the frozen question set (24 of 30) correct, scored by Mitsui SMEs. This is the hardest criterion and depends most on model quality. |
| Response time | A typical answer in Teams arrives within 60 seconds, including the database queries. |
| Cost | AWS usage stays within the approved spend limit, and the readout states the cost per question from actual usage. |

Write refusal and prompt-injection safety do not depend on the model choice. AgentCore Policy refuses every non-SELECT tool call, Lake Formation refuses writes, and Bedrock Guardrails are attached whichever model is used.

## 3. Models considered

All four are current Anthropic models and are enabled for the POC account in us-east-1.

| Model | Strengths for this POC | Concerns |
|---|---|---|
| Claude Fable 5.2 | Anthropic's most capable model | Twice the price of Opus 5.5. Its reasoning is always on and turns run long, which puts the 60-second target at risk. |
| **Claude Opus 5.5** | Strong reasoning for multi-step SQL across three databases. Reasoning depth can be tuned to keep answers quick. | Twice the price of Sonnet 5.5 |
| **Claude Sonnet 5.5** | Half the price of Opus 5.5 and faster | Not yet proven on Mitsui's schemas and cross-database questions |
| Claude Haiku 5.5 | Very low cost | Likely too weak for SQL that joins across three databases |

Older models (Claude Sonnet 4.5 and Opus 4.1) are marked legacy in us-east-1 and are not considered.

## 4. Bedrock prices

Source: AWS Price List API, service `AmazonBedrockFoundationModels`, us-east-1, read on 2026-12-02. Claude on Bedrock is billed through AWS Marketplace on the Mitsui AWS bill.

USD per 1 million tokens, US cross-Region profile:

| Model | Input | Output | Cache read | Cache write (5 min) |
|---|---:|---:|---:|---:|
| Claude Fable 5.2 | 8.80 | 44.00 | 0.22 | 11.00 |
| **Claude Opus 5.5** | **4.40** | **22.00** | 0.22 | 5.50 |
| **Claude Sonnet 5.5** | **2.20** | **11.00** | 0.11 | 2.75 |
| Claude Haiku 5.5 | 0.11 | 0.55 | 0.011 | 0.1375 |

The global profile is 10% cheaper, but it can route requests outside the US, so it is not proposed.

## 5. Estimated cost

Volumes come from the POC run-cost estimate ([WDA-POC-AWS-Run-Cost-Estimate.md](WDA-POC-AWS-Run-Cost-Estimate.md)). Base: 1,650 questions a month at about 25,000 input and 2,000 output tokens each. High: 3,300 questions a month at about 40,000 input and 4,000 output tokens each. The figures assume no prompt caching.

| Model | Base month | High month | POC total (assistant in use about Dec 7 to Dec 24) |
|---|---:|---:|---:|
| Claude Fable 5.2 | $508 | $1,742 | $300 to $1,050 |
| **Claude Opus 5.5** | **$254** | **$871** | **$150 to $520** |
| **Claude Sonnet 5.5** | **$127** | **$436** | **$75 to $260** |
| Claude Haiku 5.5 | $6 | $22 | under $15 |

- The other AWS services in the POC (VPN, private endpoints, data copy, monitoring) add about $160 to $330 a month.
- With Opus 5.5, the whole POC stays well within the proposed $2,000 spend limit, even at the high volume.
- Prompt caching lowers the model cost further. The instructions, tool definitions and table descriptions repeat on every call, and cached input costs 5% of the normal input price. The saving is measured in the evaluation week and reported in the readout.

## 6. Recommendation and how it will be confirmed

**Recommendation: Claude Opus 5.5 as the default.** Accuracy decides acceptance, and Opus 5.5 gives the most margin on the 80% criterion. Over the POC it costs roughly $75 to $260 more than Sonnet 5.5, which is small compared with the risk of missing the accuracy criterion.

**Confirmed by measurement, not assumption.** In the evaluation week, the frozen question set runs on both Opus 5.5 and Sonnet 5.5. For each model we record:

- accuracy, as scored by the SMEs against the agreed tolerance;
- typical (median) and slow (p90) response time in Teams;
- tokens and cost per question.

The readout reports both results. If Sonnet 5.5 meets the same bar, it is recommended for the next phase at half the cost. Otherwise Opus 5.5 stays.

## 7. What is needed before the first model call

| Item | Status on 2026-12-02 | Needed from |
|---|---|---|
| Model access | Granted for all current Claude models in the POC account | Done |
| Account verification | A test call returned "Your account is currently being verified". AWS states this normally clears within 2 hours. If it persists, the account owner contacts aws-verification@amazon.com. | Mitsui (account owner), with the AWS account team if needed |
| Throughput quota | The default US cross-Region quota for Sonnet 5.5 is 0 tokens per minute, and Opus 5.5 is expected to be the same. We propose about 1,000,000 tokens per minute for the chosen model, and the same for the comparison model during the evaluation week. | Mitsui approves the quota requests, or submits them |
| Spend limit | Raise to $2,000 requested, with a further raise if usage approaches it | Mitsui |

## 8. Data handling

- Model calls go to Amazon Bedrock in the POC account and use the US cross-Region profile, so prompts and responses are processed in US Regions only.
- Questions, table descriptions, sample values and query results are sent to the model. Mitsui InfoSec approved this data flow on 2026-12-03 (Q7), and nothing outside the approved table list may reach the model (Q8).
- Bedrock invocation logging records prompts and responses for the audit trail. The logs are encrypted with the customer-managed key. InfoSec Q9: readers are AWSMEP-Management@mitsui-ep.com through a named Entra group, and Bedrock invocation logs are kept until 90 days after the POC ends.
