# Logic App / Sentinel Playbook Automation

Route by the exact `RuleId` supplied as a custom detail in the originating analytics rule. An incident can contain alerts from several rules. Enumerate each alert and route each valid finding independently. Unknown rule IDs or missing evidence go to manual triage.

| Rule IDs | Playbook | Triage owner |
|---|---|---|
| LLM01 | [Prompt injection](prompt-injection-response.md) | SOC and application owner |
| LLM02, LLM07 | [Sensitive data disclosure](sensitive-data-disclosure-response.md) | SOC and secret, application, or data owner |
| AGENT01–04, LLM06, LLM10 | [Agent security](agent-security-response.md) | SOC and agent or platform owner |
| PURVIEW01–04 | [Purview data response](purview-data-exfiltration-response.md) | SOC Tier 2 and data protection owner |

## Workflow

1. Use a Sentinel incident trigger, a dedicated managed identity, and the least privileges required to read and update incidents. Grant any approved containment connector separate scoped access. Test against lab incidents before connecting production.
2. Parse the alert custom details, validate rule ID and evidence references, and apply the replay key from the [rule guide](../detections/README.md). Pass rule ID, alert and incident links, classification, relevant entity IDs, and opaque evidence references to the responder. Restrict Logic App run inputs and outputs for any actions that retrieve protected evidence. Keep raw prompt/response text, secrets, and regulated data out of incident fields and notification payloads.
3. Claim the finding in durable storage under its replay key with a conditional insert. If it already exists, merge any new evidence or severity and update the original record. Check the latest state before notifying. Use separate action keys scoped to the finding, action type, and exact target.
4. Enrich the incident, notify the listed owners, and record the proposed action. Record the evidence for the proposed change, exact target, approver identity, decision time, expiry, and rollback or recovery plan. Require approval from the SOC lead and the responsible resource owner before containment. The approval applies only to the stated target and action.
5. After approval, re-read target state and evidence. Atomically claim the action key and perform the approved action once. Save its operation identifier and outcome. If the workflow stops after claiming an action or receives an ambiguous connector result, reconcile with the target and audit logs before retrying. Escalate unknown state for manual review.
6. Record the outcome and recovery owner in the incident. Test rejection, expiry, retry, and ambiguous outcomes in dry-run mode. Notifications and enrichment should still work for a low-confidence finding, which remains open for investigation.
