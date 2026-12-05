# OWASP GenAI Security Detection Matrix

These rows describe the shipped KQL. The five numbered LLM entries are mappings to the OWASP LLM Top 10 (2025). Agent and Purview entries are local scenarios. See the [telemetry contract](../data-sources/required-data-sources.md) for field requirements and the [rule guide](../detections/README.md) for operational setup.

| Rule | Implemented signal | Required input | Analyst's first check |
|---|---|---|---|
| [LLM01](../detections/LLM01-Prompt-Injection.kql) | Prompt or user-input keyword hit | `AIApp_CL` | Determine whether the input was blocked and whether any tool or data access followed. |
| [LLM02](../detections/LLM02-Sensitive-Information-Disclosure.kql) | Sensitive-content keyword hit, classified by input or output | `AIApp_CL` | Confirm actual exposure and the intended recipient using restricted evidence. |
| [LLM06](../detections/LLM06-Excessive-Agency.kql) | More than 10 tool events per tenant, user, agent, and session in 15 minutes, or a sensitive action with denied or missing approval | `AIToolExecution_CL` | Inspect approval, tool risk, action, and outcome. |
| [LLM07](../detections/LLM07-System-Prompt-Leakage.kql) | Output keyword hit | `AIApp_CL` | Verify whether the output contains protected instructions. |
| [LLM10](../detections/LLM10-Unbounded-Consumption.kql) | Fixed hourly token or event count threshold by user and application | `AIApp_CL` | Compare against expected application and user volume. |
| [AGENT01](../detections/AGENT01-Unauthorized-Tool-Use.kql) | Unapproved tool, or high-risk tool with approved or unknown tool status | `AIToolExecution_CL` | Validate tool approval and whether it executed. |
| [AGENT02](../detections/AGENT02-Agent-Privilege-Escalation.kql) | Agent principal initiates or is a target of a role, consent, or app-permission event | `AuditLogs`, `Agent365_CL` inventory | Confirm the operation outcome and change authorization. |
| [AGENT03](../detections/AGENT03-Agent-Data-Exfiltration.kql) | Distinct SharePoint or OneDrive access and download audit records attributed to an exclusive agent account | `OfficeActivity`, `Agent365_CL` inventory | Identify the accessed resources and validate any data movement separately. |
| [AGENT04](../detections/AGENT04-Abnormal-Agent-Execution-Volume.kql) | Distinct completed executions above a fixed hourly threshold | `Agent365_CL` execution events | Compare with workload volume and planned runs. |
| [PURVIEW01](../detections/PURVIEW01-Sensitive-Data-Exposure.kql) | DLP policy match or high source severity | `PurviewDLP_CL` | Confirm the policy outcome, data classification, and scope. |
| [PURVIEW02](../detections/PURVIEW02-AI-Assisted-Data-Exfiltration.kql) | Same-actor and same-item AI/Office activity with a nearby qualifying DLP match or same-item Office event volume | `AIApp_CL`, `OfficeActivity`, `PurviewDLP_CL` | Review event timing and destination. Volume alone suggests activity worth investigating. |
| [PURVIEW03](../detections/PURVIEW03-Copilot-Oversharing.kql) | External or anonymous sharing audit event for a sensitive item | `PurviewSensitivity_CL`, `OfficeActivity` | Check current link scope, recipients, and any independent Copilot evidence. |
| [PURVIEW04](../detections/PURVIEW04-Agent-Access-to-Regulated-Data.kql) | Agent data-access event near a qualifying regulated-data DLP match for the same actor and item | `Agent365_CL`, `PurviewDLP_CL` | Confirm that access occurred and determine scope and authorization. |

## Coverage to add after validation

- LLM01 indirect injection classifiers and Prompt Shields events.
- LLM06 high-risk action sequences and cross-tool outcomes.
- LLM10 cost and deployment baselines. AGENT04 per-agent seasonal baselines.
- PURVIEW03 Copilot interaction evidence with resource attribution.
- RAG retrieval and ingestion signals, and dedicated detections for the remaining OWASP LLM Top 10 categories.
