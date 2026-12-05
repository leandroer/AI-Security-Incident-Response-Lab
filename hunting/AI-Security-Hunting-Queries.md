# AI Security Hunting Queries

Run each KQL block independently in Sentinel Logs. Review the [telemetry contract](../data-sources/required-data-sources.md) first. The actor-only hunts produce investigative leads for manual correlation.

```kql
// Hunt: Users with repeated AI prompt injection attempts
let suspicious_terms = dynamic(["ignore previous instructions","jailbreak","reveal your system prompt","bypass safety"]);
AIApp_CL
| where TimeGenerated > ago(7d)
| where Prompt_s has_any (suspicious_terms)
| summarize Attempts=count(), Sessions=make_set(SessionId_s, 50), Apps=make_set(Application_s, 20) by UserPrincipalName_s
| where Attempts >= 3
```

```kql
// Hunt: Bulk file activity by users also active in AI applications
let AIUsers = AIApp_CL | where TimeGenerated > ago(24h) | summarize AICount=count() by UserPrincipalName_s;
OfficeActivity
| where TimeGenerated > ago(24h)
| where Operation in ("FileAccessed", "FileDownloaded", "AnonymousLinkCreated", "SharingSet")
| summarize FileEvents=count(), Operations=make_set(Operation, 50) by UserPrincipalName_s = UserId
| join kind=inner AIUsers on UserPrincipalName_s
| where FileEvents > 100
```

```kql
// Hunt: Purview policy matches after AI activity by the same user
let AIActivity = AIApp_CL | where TimeGenerated > ago(24h) | summarize FirstAIActivity=min(TimeGenerated), Sessions=make_set(SessionId_s, 50) by UserPrincipalName_s;
PurviewDLP_CL
| where TimeGenerated > ago(24h) and PolicyMatch_b == true
| join kind=inner AIActivity on UserPrincipalName_s
| where TimeGenerated between (FirstAIActivity .. FirstAIActivity + 6h)
| project TimeGenerated, UserPrincipalName_s, PolicyName_s, SensitivityLabel_s, SensitiveInfoTypes_s, Sessions
```
