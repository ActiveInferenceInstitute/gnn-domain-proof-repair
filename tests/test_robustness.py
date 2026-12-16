import json
import unittest
from pathlib import Path

from scripts.robustness import budget_frontier, study


class RobustnessTests(unittest.TestCase):
    def test_fixture_frontier(self):
        pilot = json.loads((Path(__file__).resolve().parents[1] / "evidence/pilot.json").read_text())
        result = study(pilot)
        rows = result["outputs"]["frontier"]
        self.assertEqual(result["panel"]["values"], [2, 2, 0, 0, 0, 0, 0, 0])
        self.assertEqual(
            [(row["retrieval_checks"], row["diagnostic_checks"]) for row in rows[:3]],
            [(6, 6), (12, 10), (14, 10)],
        )
        self.assertEqual([rows[1]["by_failure"][key]["diagnostic_only"]
                          for key in ["name", "type", "order"]], [2, 0, 0])

    def test_timeout_cost_and_incomplete_pairs(self):
        cases = [
            {"problem": "x", "failure": "name", "policy": "retrieval",
             "checks": 2, "terminal": "accepted"},
            {"problem": "x", "failure": "name", "policy": "diagnostic",
             "checks": 1, "terminal": "timeout"},
        ]
        _, rows = budget_frontier(cases, 3)
        self.assertEqual([(row["retrieval_only"], row["neither"]) for row in rows],
                         [(0, 1), (1, 0), (1, 0)])
        self.assertEqual([row["diagnostic_checks"] for row in rows], [1, 1, 1])
        with self.assertRaisesRegex(ValueError, "one episode per policy"):
            budget_frontier(cases[:1], 3)
