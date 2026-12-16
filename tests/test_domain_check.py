import json
from unittest import TestCase

from scripts.domain_check import ROOT, recompute


class StaleDiagnosticTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = recompute()
        cls.measures = json.loads(cls.record)["measures"]

    def test_same_verified_terms_under_every_schedule(self):
        for row in self.measures["rows"]:
            accepted = [name for name, audit in row["current_audits"].items()
                        if audit["state"] == "accepted" and audit["axioms"] == []]
            self.assertEqual(len(accepted), 1)
            for order in row["orders"]:
                for outcome in order["outcomes"]["3"].values():
                    self.assertTrue(outcome["accepted"])
                    self.assertEqual(outcome["attempts"][-1], accepted[0])

    def test_stale_diagnostic_delays_acceptance(self):
        self.assertEqual(self.measures["total_orders"], 12)
        shares = self.measures["acceptance_share_by_budget"]
        self.assertEqual(shares["1"], {"fresh": "1", "masked": "1/3", "stale": "0"})
        self.assertEqual(shares["2"], {"fresh": "1", "masked": "1", "stale": "2/3"})

    def test_record_reproduces(self):
        self.assertEqual(self.record, (ROOT / "evidence/domain-check.json").read_bytes())
