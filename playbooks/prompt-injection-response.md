# Prompt Injection Response

- Route `LLM01` to the SOC and application owner. Use the event ID, tenant, session, application, and source IP to locate the request in restricted source logs.
- Check the content-safety decision and any tool, connector, or data access triggered by the session. Record whether the attempt was blocked, allowed, or corroborated by a downstream action.
- When confirmed downstream activity requires containment, obtain the approvals in the [common workflow](README.md) for the exact session or connector. Record its prior configuration. Restore access only after the application owner has verified the guardrail or tool-policy correction.
