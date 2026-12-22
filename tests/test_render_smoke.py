"""Verify that every production detection has a reproducible synthetic assertion."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import render_smoke


class SmokeRenderingTests(unittest.TestCase):
    def test_every_detection_has_exactly_one_assertion(self):
        paths = list((render_smoke.ROOT / "detections").glob("*.kql"))
        rule_ids = [path.name.split("-", 1)[0] for path in paths]
        self.assertEqual(len(rule_ids), len(set(rule_ids)))
        self.assertEqual(set(rule_ids), set(render_smoke.CASES))

    def test_assertions_embed_production_query_and_fixture(self):
        fixture = render_smoke.FIXTURES.read_text()
        for rule_id in (*render_smoke.CASES, "HEALTH"):
            with self.subTest(rule_id=rule_id):
                query = render_smoke.render(rule_id)
                self.assertTrue(query.startswith(fixture))
                source = (render_smoke.ROOT / "health" / "Telemetry-Health.kql"
                          if rule_id == "HEALTH" else
                          next((render_smoke.ROOT / "detections").glob(f"{rule_id}-*.kql")))
                if rule_id == "HEALTH":
                    original = source.read_text().strip()
                    before, after = original.split("let Observations = ", 1)
                    _, pipeline = after.split("\n| where TimeGenerated", 1)
                    self.assertIn(before, query)
                    self.assertIn("\n| where TimeGenerated" + pipeline, query)
                    for table in ("AIApp_CL", "AIToolExecution_CL", "Agent365_CL", "PurviewDLP_CL",
                                  "PurviewSensitivity_CL", "OfficeActivity", "AuditLogs"):
                        self.assertIn(f'({table} | extend InputTable="{table}")', query)
                else:
                    self.assertIn(source.read_text().strip(), query)
                self.assertIn("Passed", query)
                if rule_id != "HEALTH":
                    self.assertIn("Mislabeled == 0", query)
                    self.assertIn("RawContent == 0", query)

    def test_cli_generates_every_expected_query(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch("sys.argv", ["render_smoke.py", "--output-dir", directory]):
                render_smoke.main()
            files = {path.stem: path.read_text() for path in Path(directory).glob("*.kql")}
            self.assertEqual(set(files), {*render_smoke.CASES, "HEALTH"})
            for rule_id, query in files.items():
                self.assertEqual(query, render_smoke.render(rule_id))
