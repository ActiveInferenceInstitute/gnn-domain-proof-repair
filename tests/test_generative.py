from dataclasses import replace
from unittest import TestCase

from scripts.generative import (P, SPEC, accepted, audit_packet, choose, microcase,
                                run, world)


class TestGenerativeProofRepair(TestCase):
    def test_hand_computed_scope_controls(self):
        self.assertEqual(microcase(), {"stale_filtered_preserves_first": 1,
                                       "stale_unfiltered_demotes_first": 1,
                                       "fresh_demotes_first": 1,
                                       "foreign_receipt_accepted": 0})

    def test_audit_requires_current_scope_candidate_term_and_empty_axioms(self):
        case = audit_packet()[0]
        candidate, receipt = case.inventory[-1], case.receipts[-1]
        self.assertTrue(accepted(candidate, receipt, case.scope))
        for tampered in (replace(receipt, scope="stale"), replace(receipt, candidate="other"),
                         replace(receipt, term_digest="other"), replace(receipt, axioms=("x",)),
                         replace(receipt, state="rejected")):
            self.assertFalse(accepted(candidate, tampered, case.scope))

    def test_probe_charged_and_cannot_claim_repair(self):
        case = next(c for c in audit_packet() if c.name == "B-name")
        ordered = case.inventory[:2]
        decision, head = choose(ordered, (case.stale,), "provenance", case.scope, 5, 2, frozenset())
        self.assertEqual((decision, head), ("probe", ordered[0].head))
        score, _, trace = run(case, ordered, case.stale, frozenset(), "provenance")
        self.assertEqual(score, 0)
        self.assertEqual([step["action"] for step in trace], ["probe", "stop"])
        self.assertEqual(trace[0]["work_left"], P["work_budget"] - P["probe_cost"])

    def test_interruption_censors_even_a_valid_receipt(self):
        case = audit_packet()[0]
        candidate = case.inventory[-1]
        score, recovery, trace = run(case, (candidate,), case.initial, frozenset({candidate.name}), "rank")
        self.assertEqual((score, recovery, trace[0]["result"]), (0, 6, "timeout"))
        self.assertEqual(trace[0]["checks_left"], 1)

    def test_holdout_menus_vary_and_accept_only_evaluator_verified_candidates(self):
        cases = [world(seed, SPEC["heldout"]) for seed in range(50000, 50040)]
        self.assertEqual({len(row["truth"]["valid"]) for row in cases}, {0, 1, 2})
        for row in cases:
            self.assertTrue(row["public"]["case"].startswith("B-"))
            self.assertNotIn("valid", row["public"])
            for policy, trace in row["public"]["policies"].items():
                checks = [step for step in trace if step["action"] == "check"]
                self.assertLessEqual(len(checks), P["check_budget"])
                self.assertGreaterEqual(min(step["work_left"] for step in trace), 0)
                successes = [step for step in checks if step["result"] == "accepted"]
                self.assertEqual(row["scores"][policy], float(bool(successes)))
                for step in successes:
                    self.assertIn(step["candidate"], row["truth"]["valid"])
                    self.assertNotIn(step["candidate"], row["truth"]["interrupted"])

    def test_authored_labels_do_not_reach_the_menu(self):
        for seed in (1000, 50000, 50001):
            rows = world(seed, SPEC["heldout"])["public"]["order"]
            for row in rows:
                self.assertRegex(row["name"], r"^t[0-9a-f]{16}$")
            self.assertEqual(len(rows),len({r["name"] for r in rows}))

    def test_packet_is_reused_and_unknown_scenarios_rejected(self):
        self.assertIs(audit_packet(), audit_packet())
        self.assertEqual(world(1001, SPEC["development"]), world(1001, SPEC["development"]))
        with self.assertRaises(ValueError):
            world(1001, "unknown")
