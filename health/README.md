# Telemetry health

Run [Telemetry-Health.kql](Telemetry-Health.kql) in Logs with a seven-day query range. Keep only enabled feeds in `Settings` and tune `StaleAfter` and `MaxDelay` against their typical activity and ingestion latency.

| Output | What to check |
|---|---|
| Freshness | The most recent event time indicates whether the feed is current. If there are no recent rows, use query warnings and connector status to distinguish an unavailable table from a quiet feed. |
| DelayStatus | The 95th percentile uses rows with a valid nonnegative difference between ingestion and event time. Unavailable means delay could not be measured. Check whether ingestion time is populated and whether source clocks are correct. |
| MissingCoreKeys | Rows missing source-specific tenant, event, agent, or execution identifiers. For AIToolExecution, event and tenant IDs are optional in legacy schemas. Missing counts there indicate limited replay and tenant attribution coverage. |
| MissingCorrelationKeys | Rows with unusable actor or item keys where the event type requires them. Check the associated denominator in `ResourceRows`. For AI, the denominator includes explicitly resource-bearing rows and rows with an item key already present. |
| AI resource totals | Compare rows with a resource against rows with a resource and actor. If neither is populated, verify whether your AI source logs item access and whether normalization supplies `ResourceExpected_b` for events that should carry item IDs. |

Track these metrics alongside alert volume. Run `python3 tests/render_smoke.py HEALTH` to generate a synthetic assertion for missing correlation keys and unavailable ingestion timestamps.
