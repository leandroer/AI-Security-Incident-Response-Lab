# Sentinel scheduled rule setup

The KQL files are standalone lab queries. Use the [schema contract](../data-sources/required-data-sources.md) and [fixture runner](../tests/README.md) before deploying them as scheduled analytics rules. Start in a lab with enrichment and notifications in dry-run mode.

1. Confirm source connectivity, field types, event time, and ingestion delay for each table. Run the rule in Logs and verify that the evidence references resolve. Tune the fixed count thresholds against local activity before enabling alert delivery.
2. Use the starting settings below. Match the Sentinel lookup period to the **longest** time filter used by the query, including context tables. These queries intentionally rescan open buckets and cross-source context. Validate the schedule with the actual workspace latency and query cost.
3. Set a static rule severity as a fallback and map the query's `Severity` field as an alert detail override. Allowed values are Informational, Low, Medium, and High. Represent internal Critical as a separate incident priority or map it to High. Map `RuleId` and evidence references to custom details. Map account names as UPNs only when confirmed by the source. Treat `ActorKey` as a custom detail when its format is ambiguous. Record agent and resource IDs as custom details.
4. Use one alert per result when testing entity mapping. Shorter frequency than lookback can re-emit a result. Configure incident grouping for the available entities and use the replay key below in the playbook's shared state so repeated alerts do not repeat a notification or containment action. A duplicate finding may add newly arrived evidence to the same case. For rollups, reconcile new evidence or severity before discarding a replay.
5. Replay a positive case and a negative case with a late input stream. Verify that the late evidence is included within the lookback, linked to the correct investigation, and can update the case. Measure repeat-alert volume before activation. For sources whose lag exceeds the query windows, adjust both the KQL and rule lookup period or record the coverage gap.

| Rule | Run every / lookup | Entity or investigation fields | Replay key after rule ID and workspace |
|---|---|---|---|
| AGENT01 | 1h / 24h | User UPN, agent, tool | Prefer upstream tool event ID when available. Otherwise combine time, agent, session, tool, and action. |
| AGENT02 | 1h / 7d | Agent, directory, audit ID | Directory, agent, audit ID |
| AGENT03 | 1h / 7d | Agent, directory, Office actor | Directory, agent, actor, 15-minute bucket |
| AGENT04 | 1h / 24h | Agent, tenant, execution IDs | Tenant, agent, hourly bucket |
| LLM01, LLM02, LLM07 | 1h / 24h | User UPN, source IP, session, event ID | Tenant and AI event ID |
| LLM06 | 1h / 24h | User UPN, agent, session, signal category, approval, action outcome | For volume, tenant, user, agent, session, and 15-minute bucket. For approval findings, use tenant and source event ID when available, otherwise combine time, agent, session, tool, and action. |
| LLM10 | 1h / 24h | User UPN, application | User, application, hourly bucket |
| PURVIEW01 | 1h / 24h | User UPN, policy, action | Prefer upstream DLP event ID. Otherwise combine time, user, workload, file, policy, and action. |
| PURVIEW02 | 1h / 25h | Directory, actor, item, Office/AI/DLP IDs | Directory, actor, item, 15-minute bucket |
| PURVIEW03 | 1h / 7d | User, directory, item, Office event ID | Directory and Office event ID |
| PURVIEW04 | 1h / 25h | Directory, agent, actor, item, agent/DLP IDs | Directory, agent, agent event ID, actor, item |

Where source IDs are unavailable, fallback replay keys can collide. Reserve those findings for manual triage and enrichment. Review Microsoft’s [scheduled-rule settings](https://learn.microsoft.com/en-us/azure/sentinel/scheduled-rules-overview) and [ingestion-delay guidance](https://learn.microsoft.com/en-us/azure/sentinel/ingestion-delay) when choosing workspace-specific settings.
