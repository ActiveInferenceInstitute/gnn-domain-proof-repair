import json
import unittest
from pathlib import Path

from scripts.extension import recompute


class VerifiedAblationTests(unittest.TestCase):
    def test_recompile_and_score_matched_arms(self):
        raw = recompute()
        evidence = json.loads(raw)
        self.assertEqual(sum(len(row["orders"]) for row in evidence["problems"]), 20)
        for row in evidence["problems"]:
            self.assertEqual(row["original"]["state"], "accepted")
            self.assertEqual(row["broken"]["state"], "rejected")
            for order in row["orders"]:
                for budget, arms in order["outcomes"].items():
                    for outcome in arms.values():
                        attempts = outcome["attempts"]
                        self.assertLessEqual(len(attempts), int(budget))
                        states = [row["audits"][key]["state"] for key in attempts]
                        self.assertEqual(states.count("accepted"), int(outcome["accepted"]))
                        if outcome["accepted"]:
                            self.assertEqual(row["audits"][attempts[-1]]["axioms"], [])
        for arm, expected in {"neither": "8/9", "initial_only": "1",
                              "later_only": "1", "both": "1"}.items():
            self.assertEqual(evidence["acceptance_share"]["2"][arm]["all"], expected)
        self.assertEqual(raw, Path("evidence/extension.json").read_bytes())
