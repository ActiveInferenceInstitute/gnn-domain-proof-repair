import json
import unittest

from scripts.model_study import ROOT, replay, recompute, study


class RankStudyTests(unittest.TestCase):
    def test_scheduler_cannot_read_original_rank_from_ids(self):
        from unittest.mock import patch
        from scripts.model_study import choose

        def inspect(policy, view):
            self.assertEqual([s.id for s in view.candidates],
                             [f"slot-{i}" for i in range(len(view.candidates))])
            return choose(policy, view)

        with patch("scripts.model_study.choose", side_effect=inspect) as observed:
            study()
        self.assertTrue(observed.called)

    def test_exhaustive_ranks_have_closed_form_costs(self):
        rows = study()["problems"]
        self.assertEqual(len(rows), 6)
        for row in rows:
            n = 3 if row["failure"] == "name" else 2
            runs = row["orders"]
            self.assertEqual(len({tuple(x["rank"]) for x in runs}), 6 if n == 3 else 2)
            for run in runs:
                rank = run["rank"].index(row["accepted"]) + 1
                self.assertEqual(run["retrieval"], rank)
                self.assertEqual(run["diagnostic"], 1 if n == 3 else rank)
                self.assertEqual(run["masked"], min(rank, 2))

    def test_incomplete_inventory_cannot_be_replayed(self):
        problem = json.loads((ROOT / "fixtures/problems.json").read_bytes())[0]
        with self.assertRaisesRegex(ValueError, "exhaustive"):
            replay(problem, {"checks": 1, "terminal": "accepted"}, 8)

    def test_registered_total_weights_theorems_equally(self):
        data = json.loads(recompute())
        self.assertEqual(data["expected_checks"], {"retrieval": 10, "diagnostic": 8, "masked": 28 / 3})
        self.assertEqual(recompute(), (ROOT / "evidence/model-study.json").read_bytes())
