"""Render a standalone KQL assertion using the production query and synthetic tables."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "telemetry.kql"

# Each expected value identifies the row and, where useful, its classification.
CASES = {
    "AGENT01": ("ToolName_s", ["tool-0"]),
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
    "LLM06": ("tostring(ToolCalls)", ["11"]),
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


def render(rule_id):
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
    parser.add_argument("rule_id", choices=CASES, nargs="?")
    parser.add_argument("--output-dir", type=Path, help="Write one verification query per rule")
    args = parser.parse_args()
    if args.output_dir is not None and args.rule_id is None:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for rule_id in CASES:
            (args.output_dir / f"{rule_id}.kql").write_text(render(rule_id))
    elif args.rule_id is not None and args.output_dir is None:
        print(render(args.rule_id), end="")
    else:
        parser.error("supply either a rule ID or --output-dir")


if __name__ == "__main__":
    main()
