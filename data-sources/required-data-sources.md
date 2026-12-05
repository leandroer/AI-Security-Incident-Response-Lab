# Required Data Sources

This framework depends on telemetry from AI applications, Microsoft security platforms, Microsoft Agent 365, Microsoft Purview, Copilot services, identity systems, enterprise data sources, and automation workflows.

## Telemetry Priority

1. Microsoft Agent 365
2. Microsoft Purview
3. Microsoft 365 Copilot
4. Microsoft Security Copilot
5. Copilot Studio
6. Azure AI Foundry
7. Azure OpenAI
8. RAG / Vector Databases
9. Microsoft Defender XDR
10. Microsoft Entra ID
11. Microsoft Sentinel
12. Logic Apps / Automation

## 1. Microsoft Agent 365 Telemetry

Microsoft Agent 365 should be treated as a primary control-plane telemetry source for enterprise AI agents.

### Required Signals

- Agent inventory
- Agent identity and registration status
- Agent owner / creator
- Agent permissions and delegated access
- Agent lifecycle events
- Agent execution history
- Agent-to-user relationships
- Agent-to-data relationships
- Agent-to-agent relationships
- Agent access reviews
- Agent risk posture
- Agent quarantine / disablement events
- Agent policy violations
- Agent connector usage
- Agent tool invocation history
- Agent behavior telemetry
- Agent security alerts

### Security Use Cases

- Detect unmanaged or unregistered agents.
- Detect agents accessing sensitive Microsoft 365 data.
- Detect agent privilege escalation.
- Detect abnormal autonomous actions.
- Detect agent-to-agent abuse chains.
- Detect agents using unauthorized connectors.
- Detect rogue or compromised agents.
- Detect excessive agent execution volume.
- Detect agents interacting with high-risk users, mailboxes, SharePoint sites, Teams, or business applications.

## 2. Microsoft Purview Telemetry

Microsoft Purview provides critical telemetry for identifying sensitive data access, oversharing, exfiltration, insider threats, and AI-assisted data exposure.

### Data Security Signals

- Sensitivity labels
- Sensitivity label changes
- Data classification events
- Sensitive Information Types
- Trainable classifier matches
- Exact Data Match events
- DLP policy matches
- DLP policy overrides
- DLP policy exceptions
- DLP incidents
- DLP alert metadata

### Insider Risk Signals

- Insider Risk alerts
- Risky user activity
- Data theft indicators
- Data hoarding indicators
- Policy violations
- User risk score changes
- Departing employee risk indicators
- Security policy bypass activity

### Data Access Signals

- SharePoint file access
- OneDrive file access
- Exchange mailbox access
- Teams file access
- External sharing events
- Anonymous link creation
- Link permission changes
- File download activity
- File sync activity
- Mass file access activity

### AI Security Signals

- Microsoft 365 Copilot interactions
- Copilot data access paths
- Prompt-to-document relationships
- Sensitive data grounding events
- AI-generated content labeling
- AI data access auditing
- AI content exposure events
- Agent access to regulated data
- Agent or Copilot use of labeled documents

### Compliance Signals

- Audit logs
- eDiscovery cases
- Content Search results
- Retention policy events
- Records management events
- Communication Compliance events

### Recommended Sentinel Integrations

- OfficeActivity
- Microsoft Purview Audit
- Microsoft Purview DLP
- Microsoft Purview Insider Risk Management
- Microsoft Purview Communication Compliance
- Microsoft 365 Unified Audit Log

## 3. Microsoft 365 Copilot Telemetry

- Copilot interaction logs
- Prompt activity
- Response activity
- Plugin usage
- Copilot agent execution events
- Copilot conversation metadata
- User/session context
- Data grounding events
- File, Teams, email, and SharePoint references

## 4. Security Copilot Telemetry

- Prompt history
- Promptbook execution events
- Plugin executions
- Skill invocations
- Analyst interactions
- Generated response metadata
- Investigation session metadata

## 5. Copilot Studio Agent Telemetry

- Agent conversation logs
- Agent action invocations
- Agent workflow executions
- Agent authentication events
- Agent connector usage
- Agent escalation events
- Agent publishing lifecycle events

## 6. Azure AI Foundry / Azure OpenAI Telemetry

- Azure OpenAI diagnostic logs
- Azure AI Foundry project logs
- Prompt and response logs
- Token usage metrics
- Model deployment metadata
- Content filtering events
- Azure AI Content Safety events
- Prompt Shields events

## 7. RAG and Vector Database Telemetry

- Vector database query logs
- Embedding request logs
- Embedding generation logs
- Vector index changes
- Knowledge base access logs
- Semantic search query logs
- Retrieval source attribution
- Document ingestion metadata

## 8. Microsoft Security Telemetry

- Microsoft Sentinel incidents and analytics rules
- Microsoft Defender XDR incidents and alerts
- Microsoft Entra ID sign-in logs
- Microsoft Entra audit logs
- Defender for Cloud Apps events
- Office 365 Unified Audit Log
- SharePoint and OneDrive file access logs
- Teams activity logs
- Exchange activity logs
- AzureActivity
- AzureDiagnostics

## 9. Automation and Response Telemetry

- Logic App workflow run history
- Sentinel Playbook execution logs
- API Management logs
- Azure Function logs
- ServiceNow / ITSM ticketing events
- Remediation action logs
- Privileged Identity Management events

## Query schema contract

The custom tables below are lab-defined. Sentinel connectors and licenses determine what you can actually collect. Use a data collection rule or another ingestion transform to populate these schemas from authorized source records. Treat the product signal lists above as onboarding candidates.

All tables use `TimeGenerated:datetime` in UTC. For custom tables, use these types after ingestion. Column suffixes are part of the names. Query fields below are required in the schema even when a row may contain an empty value.

| Custom table | Columns by type | Required by |
|---|---|---|
| `AIApp_CL` | string: `TenantId_s`, `EventId_s`, `ResourceKey_s`, `Prompt_s`, `UserInput_s`, `Response_s`, `UserPrincipalName_s`, `SourceIP_s`, `SessionId_s`, `Application_s`, `Model_s`; real: `TotalTokens_d` | LLM01, LLM02, LLM07, LLM10, PURVIEW02 |
| `AIToolExecution_CL` | string: `AgentName_s`, `UserPrincipalName_s`, `ToolName_s`, `Action_s`, `ToolRisk_s`, `SessionId_s`; guid: `AgentId_g`; bool: `ApprovedTool_b` | AGENT01, LLM06 |
| `Agent365_CL` | string: `TenantId_s`, `EventType_s`, `AgentName_s`, `OfficeActorKey_s`, `ExecutionId_s`, `EventId_s`, `ResourceKey_s`, `UserPrincipalName_s`, `ConnectorName_s`, `Action_s`; guid: `AgentId_g`, `PrincipalObjectId_g` | AGENT02, AGENT03, AGENT04, PURVIEW04 |
| `PurviewDLP_CL` | string: `TenantId_s`, `EventId_s`, `ResourceKey_s`, `UserPrincipalName_s`, `Workload_s`, `FileName_s`, `SensitivityLabel_s`, `SensitiveInfoTypes_s`, `PolicyName_s`, `Action_s`, `Severity_s`; bool: `PolicyMatch_b` | PURVIEW01, PURVIEW02, PURVIEW04 |
| `PurviewSensitivity_CL` | string: `TenantId_s`, `EventId_s`, `ResourceKey_s`, `SensitivityLabel_s` | PURVIEW03 |

For AGENT01 and LLM06, optionally supply string fields `EventId_s` and `TenantId_s` for portable replay keys and string `ActionOutcome_s` for the observed action outcome (for example, Succeeded, Blocked, or Failed). Missing outcomes are reported as Unknown. To enable the LLM06 action-approval signal, supply bool `SensitiveAction_b` and string `ActionApproval_s` with Approved, Denied, or Missing. An empty approval on an explicitly sensitive action is treated as Missing. Derive sensitivity from the actual action and approval from the action-level decision record. `ApprovedTool_b` records whether the tool is allowed and cannot establish approval for a specific action.

For AI resource coverage in the [health query](../health/README.md), populate optional bool `ResourceExpected_b` when the upstream event is expected to identify an item. This lets the monitor distinguish missing item references from ordinary prompts with no resource.

PURVIEW01 uses event and tenant IDs when available and also supports its older schema.

The native [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity) fields used are `OfficeTenantId`, `OfficeId`, `OfficeObjectId`, `OfficeWorkload`, `UserId`, `Operation`, `Site_Url`, `SourceFileName`, and `TargetUserOrGroupType`. The native [AuditLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/auditlogs) fields are `AADTenantId`, `Id`, `OperationName`, `Result`, `InitiatedBy`, and `TargetResources`. Check populated fields and operation values with representative records from your connectors.

| Key or event | Normalization and availability |
|---|---|
| Tenant and actor | `TenantId_s` is the source directory tenant ID. Map it to `OfficeTenantId` or `AADTenantId` as applicable. Map custom `UserPrincipalName_s` to the same identity as Office `UserId` before correlation. Case folding and trimming handle presentation differences. Aliases and delegation require upstream resolution. |
| Resource | Supply the exact canonical `OfficeObjectId` value for the matching Office item in `ResourceKey_s`. PURVIEW04 also accepts an agreed stable resource identifier shared by its two custom sources. Use the same source tenant and item namespace on both sides. Leave unresolved keys empty. Filenames alone cannot establish attribution. |
| Event identity | Preserve the source event ID in `EventId_s` and native audit IDs. Evidence references need the source name and tenant as well as the ID. For LLM alerts, retrieve raw text through the restricted source using this reference. |
| `Inventory` | Refresh within seven days. Supply agent ID and the Entra principal **object ID** for AGENT02. Supply `OfficeActorKey_s` for AGENT03 only when the Office audit identity exclusively identifies that agent. Publish only current mappings in this window or withhold attribution until conflicting snapshots age out. Delegated activity under a person's shared account requires separate agent evidence. |
| `ExecutionCompleted` | Emit the terminal execution with the durable `ExecutionId_s` and original completion timestamp. Keep the same ID on replay. |
| `DataAccess` | Emit a resource-level agent data-access event with agent, actor, and resource IDs. Preserve the source outcome for analyst verification. |
| DLP and classification | Set `PolicyMatch_b` from a qualifying policy event. Map source SIT and label values to the lab's terms, or tune the rule to your local taxonomy. For PURVIEW03, include label removals and lower classifications so the latest pre-sharing observation can supersede a sensitive label. Supply at least seven days of classification history or document the resulting blind spot. |

Missing join keys suppress the high-confidence joins. If older rows cannot be safely backfilled, keep the revised rules in evaluation mode until representative data is available. Review access and retention for prompt and response fields at ingestion and keep raw content out of alert and notification payloads.
