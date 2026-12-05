# Agent Security Response

- Route `AGENT01` through `AGENT04`, `LLM06`, and `LLM10` to the SOC and the agent or application owner. Resolve the affected identity and workspace from the alert and corroborating audit records.
- Check approved permissions, tool outcome, and normal workload volume. Differentiate a failed change, successful unauthorized change, and a volume anomaly. Corroborate agent attribution before targeting an account or connector.
- Record dependent workloads and pre-change permissions. After the approvals in the [common workflow](README.md), apply the narrowest available action, such as pausing an agent or removing the specific permission. Confirm the action in the control plane and restore the recorded configuration only after ownership and scope are revalidated.
