# AI Security Incident Response Runbook

## Purpose

This runbook provides a structured response process for AI, Copilot, Microsoft Agent 365, Microsoft Purview, and agentic workload incidents.

## Incident Categories

- Prompt injection
- Sensitive information disclosure
- System prompt leakage
- Excessive agency
- Unauthorized agent tool use
- Agent privilege escalation
- Agent data exfiltration
- AI-assisted data exfiltration
- Copilot oversharing
- Agent access to regulated data
- RAG poisoning or retrieval abuse
- Token abuse / unbounded consumption

## Triage

1. Confirm detection source and timestamp.
2. Identify user, agent, application, model, session, source IP, and affected data.
3. Determine if the event was blocked, allowed, or partially executed.
4. Use the alert rule ID and evidence references to retrieve the original events in authorized source systems. Record whether the evidence is a heuristic, a corroborated association, or a confirmed incident.
5. Review Microsoft Purview sensitivity labels, DLP matches, insider risk alerts, and audit evidence.
6. Identify whether the incident involves regulated data, secrets, privileged actions, or external sharing.

## Containment

The actions below require a verified finding and recorded approval from the SOC lead and affected resource owner. Use the [playbook workflow](../playbooks/README.md) to record the target, scope, recovery path, and outcome. Preserve link and access configuration before making changes.

- Disable or quarantine the affected agent.
- Disable risky plugin/tool/connector.
- Revoke affected user sessions.
- Revoke exposed API keys or secrets.
- Block external sharing links.
- Restrict SharePoint/OneDrive access.
- Temporarily block risky model deployment or AI gateway route.
- Apply Conditional Access or Defender controls if identity compromise is suspected.

## Investigation

- Review Microsoft Agent 365 telemetry for ownership, registration status, risk posture, permissions, relationships, and lifecycle events.
- Review Microsoft Purview DLP, sensitivity label, audit, insider risk, and eDiscovery evidence.
- Review AI application prompt/response logs.
- Review Microsoft 365 audit logs for data access.
- Review Entra ID sign-ins and audit logs.
- Review Defender XDR alerts/incidents.
- Review Logic App and automation run history.
- Preserve only the original evidence needed for the case. Keep raw prompts, responses, secrets, and regulated records in the access-controlled source or approved evidence store. Apply the incident retention policy and any legal hold. Record custodian, retrieval time, and opaque evidence IDs in the incident. Keep Slack or Teams messages, email, incident fields, and workflow logs limited to approved metadata and references.

## Recovery and closure

1. Verify containment in the relevant control-plane and data-source logs. Record what changed and who approved it.
2. Ask the recovery owner to verify corrected permissions or controls before restoring service. Use scoped access and replacement credentials as appropriate.
3. Record confirmed exposure scope, unresolved evidence gaps, and tuning changes. Close after the incident owner confirms the recovery and evidence record.
