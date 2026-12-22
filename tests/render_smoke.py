"""Render a standalone KQL assertion using the production query and synthetic tables."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "telemetry.kql"

# Each expected value identifies the row and, where useful, its classification.
CASES = {
    "AGENT01": (
        'strcat(ToolName_s, ":", SignalCategory, ":", Severity, ":", ActionOutcome)',
        ["tool-0:Unapproved tool:High:Unknown", "approved-risk:Approved high-risk tool:Medium:Succeeded"],
    ),
    "AGENT02": (
        'strcat(AuditEventId, ":", Severity, ":", tostring(Relations[0]))',
        ["audit-failed:Medium:Initiator", "audit-target:High:Target"],
    ),
    "AGENT03": ('strcat(AgentName_s, ":", ResourceAccessCount)', ["Test Agent:501"]),
    "AGENT04": ('strcat(AgentName_s, ":", ExecutionCount)', ["Test Agent:201"]),
    "LLM01": ("EventId_s", ["injection"]),
    "LLM02": (
        'strcat(EventId_s, ":", SignalCategory, ":", Severity)',
        ["input:Input exposure indicator:Medium", "output:Suspected output disclosure:High"],
    ),
    "LLM06": (
        'strcat(SessionId_s, ":", SignalCategory, ":", tostring(ToolCalls), ":", ActionOutcome)',
        [
            "tool-session:High tool volume:11:",
            "tool-denied:Sensitive action with denied approval::Blocked",
            "tool-missing:Sensitive action with missing approval::Succeeded",
        ],
    ),
    "LLM07": ("EventId_s", ["leakage"]),
    "LLM10": ("Application_s", ["batch-app"]),
    "PURVIEW01": (
        'strcat(FileName_s, ":", Severity)',
        ["report.txt:High", "report.txt:Medium", "report.txt:Medium", "report.txt:Medium"],
    ),
    "PURVIEW02": (
        'strcat(ResourceKey, ":", Severity, ":", FileEvents, ":", Matches)',
        ["item-1:High:1:1"],
    ),
    "PURVIEW03": ("OfficeEventId", ["share-match"]),
    "PURVIEW04": ('strcat(AgentEventId, ":", array_length(DLPEvidenceIds))', ["agent-access:2"]),
}


def render_health():
    query = (ROOT / "health" / "Telemetry-Health.kql").read_text().strip()
    # Kusto assigns generated union_argN names to let-bound expressions.
    # Preserve production table attribution for the synthetic input only.
    live_union = ("union isfuzzy=true withsource=InputTable HealthSeed, AIApp_CL, AIToolExecution_CL, Agent365_CL,\n"
                  "    PurviewDLP_CL, PurviewSensitivity_CL, OfficeActivity, AuditLogs")
    sources = ("AIApp_CL", "AIToolExecution_CL", "Agent365_CL", "PurviewDLP_CL",
               "PurviewSensitivity_CL", "OfficeActivity", "AuditLogs")
    fixture_union = "union isfuzzy=true HealthSeed, " + ", ".join(
        f'({source} | extend InputTable="{source}")' for source in sources
    )
    if query.count(live_union) != 1:
        raise ValueError("Telemetry health source union changed; update fixture attribution")
    query = query.replace(live_union, fixture_union)
    return f"""{FIXTURES.read_text()}let Health = () {{
{query}
}};
Health()
| summarize Sources = count(),
    AIKeyFailures = sumif(MissingCorrelationKeys, Source == "AIApp_CL"),
    IncompleteAISources = countif(Source == "AIApp_CL" and KeyStatus == "Incomplete"),
    UnavailableDelaySources = countif(DelayStatus == "Unavailable")
| extend Passed = Sources == 7 and AIKeyFailures == 1 and IncompleteAISources == 1
    and UnavailableDelaySources == Sources
"""


def render(rule_id):
    if rule_id == "HEALTH":
        return render_health()
    (query_path,) = (ROOT / "detections").glob(f"{rule_id}-*.kql")
    query = query_path.read_text().strip()
    expression, expected = CASES[rule_id]
    return f"""{FIXTURES.read_text()}let Detection = () {{
{query}
}};
let Expected = dynamic({json.dumps(sorted(expected))});
Detection()
| extend Signature = {expression}, Payload = tostring(pack_all())
| summarize Actual = array_sort_asc(make_list(Signature)),
    Mislabeled = countif(RuleId != "{rule_id}"),
    RawContent = countif(Payload contains "SYNTHETIC_FIXTURE_VALUE"
        or bag_has_key(todynamic(Payload), "Prompt_s")
        or bag_has_key(todynamic(Payload), "Response_s")
        or bag_has_key(todynamic(Payload), "UserInput_s"))
| extend Passed = tostring(Actual) == tostring(Expected) and Mislabeled == 0 and RawContent == 0
| project Passed, Expected, Actual, Mislabeled, RawContent
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rule_id", choices=(*CASES, "HEALTH"), nargs="?")
    parser.add_argument("--output-dir", type=Path, help="Write one verification query per rule")
    args = parser.parse_args()
    if args.output_dir is not None and args.rule_id is None:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for rule_id in (*CASES, "HEALTH"):
            (args.output_dir / f"{rule_id}.kql").write_text(render(rule_id))
    elif args.rule_id is not None and args.output_dir is None:
        print(render(args.rule_id), end="")
    else:
        parser.error("supply either a rule ID or --output-dir")


if __name__ == "__main__":
    main()
