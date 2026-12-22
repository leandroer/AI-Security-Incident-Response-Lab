# Sentinel workspace validation — 22 December 2026

Scope: LRSEC lab Log Analytics workspace. Read-only KQL against synthetic inline
fixtures and aggregate live telemetry health. No resources or analytics rules were
created and no data was ingested.

## Executed synthetic checks

All 13 detection assertions passed in Azure Log Analytics: AGENT01–04,
LLM01, LLM02, LLM06, LLM07, LLM10, and PURVIEW01–04. The assertion predicates
require matching expected results, zero mislabeled rows, and zero raw-content
indicators. The original HEALTH assertion failed: its seven source rows had zero
observations because Kusto labeled let-bound union inputs `union_argN`. Explicit
input attribution was tested with the same health pipeline and synthetic data.
It returned nine AIApp rows, one missing AI correlation key, and unavailable
ingestion delay for synthetic inputs as expected. Re-execution of the aggregate
suite returned `Total=14`, `PassedCount=14`, `Failed=[]`.

## Live workspace readiness

The original production health query executed successfully. Over its seven-day
lookback, AuditLogs returned 11 events and was stale under its configured six-hour
threshold. AIApp_CL, AIToolExecution_CL, Agent365_CL, PurviewDLP_CL,
PurviewSensitivity_CL, and OfficeActivity returned no recent rows or were unavailable.
The Logs table browser showed only CustomFirewall_CL and MockAPIEvents_CL under
Custom Logs; a targeted AIApp_CL search returned no tables.

## Remaining release gates

- Provision required custom tables and an approved ingestion path in the lab.
- Validate the hunts against populated, schema-compatible sources.
- Verify ingestion latency, stale and incomplete feeds with real ingestion.
- Run the synthetic LLM02 ingestion-to-incident and notification dry run,
  replay reconciliation, late Purview correlation and approval/containment tests.

Status: synthetic query execution verified; operational release validation remains
pending lab telemetry and workflow configuration. The results contain only counts
and synthetic test identifiers.
