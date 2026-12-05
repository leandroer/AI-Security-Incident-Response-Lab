# Detection smoke tests

Generate a standalone KQL assertion from a production detection and the shared synthetic fixture. Python 3 is the only local requirement.

```sh
python3 tests/render_smoke.py LLM02
python3 tests/render_smoke.py --output-dir /tmp/ai-ir-smoke
```

Paste a generated query into the Sentinel Logs query editor and run it. Set the editor time range wide enough to include the rule's lookback. Each test returns one row with `Passed`, `Expected`, `Actual`, `Mislabeled`, and `RawContent`. A successful test has `Passed == true` and zero counts for mislabeled rows and raw content. The generator only prepares the queries. Running them in Logs evaluates the assertions.

The fixtures cover a real agent principal versus a similarly named app, a failed role change, ambiguous Office actor attribution, duplicate audit and execution records, same-name files across sites, internal-only sharing, stale and unrelated DLP events, and LLM input and output indicators with redacted alert results. They use relative timestamps so tests can be pasted into Logs on any day.

## Workspace release check

1. Run all 13 assertions. Then run the [three standalone hunts](../hunting/AI-Security-Hunting-Queries.md) against a populated lab workspace.
2. Deploy LLM02 using the [scheduled rule guide](../detections/README.md). Ingest the fixture's synthetic input, output, and benign events through your lab data collection rule. Confirm the input and output appear with distinct categories and the benign event is excluded.
3. Repeat one qualifying event with the same source ID. Use the incident's replay key to reconcile repeated alerts into one investigation. Confirm the dry-run notification and incident contain references but no fixture secret.
4. For PURVIEW02, ingest a qualifying DLP event after the related AI and Office rows have already been evaluated, with its original timestamp still within the correlation window. Verify that a subsequent scheduled run links the evidence. Repeat with unrelated resources and out-of-window timestamps and verify no escalation.
5. Exercise a low-confidence alert, a confirmed incident, and an interrupted containment action in the [playbook dry run](../playbooks/README.md). Record the notification, approval, replay, and recovery outcomes in the release evidence.
