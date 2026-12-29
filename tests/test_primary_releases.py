"""Synthetic receipt and probe messages, independent of the Lean toolchain."""

import unittest
from copy import deepcopy
from itertools import product
from unittest.mock import patch

from examples.trace import primary_trace
from studies.primary import operators as op
from studies.primary import sequential as seq
from studies.primary import validation


class DiagnosticReleases(unittest.TestCase):
    def setUp(self):
        self.p = op.SPEC["parameters"].copy()
        self.world = dict(
            scope="here",
            diagnostic=dict(head="old", scope="elsewhere"),
            candidates=[dict(key=key, head=head) for key, head in zip("abcd", "XXYZ", strict=True)],
            probes=dict(X=True, Y=False, Z=False),
            checks={
                key: dict(scope="here", accepted=key == "c", unknown=key in "ab") for key in "abcd"
            },
        )

    def test_unrequested_probe_and_unchecked_candidate_do_not_reach_either_arm(self):
        obs = seq.observe(self.world, self.p)
        self.assertEqual(set(obs), {"scope", "diagnostic", "candidates", "work", "messages"})
        self.assertEqual((obs["work"], obs["messages"]), (0, []))
        trace = primary_trace(self.world, self.p)
        changed = deepcopy(self.world)
        changed["probes"]["Y"] = True
        changed["checks"]["d"].update(accepted=True, unknown=True, scope="elsewhere")
        self.assertEqual(seq.observe(changed, self.p), obs)
        self.assertEqual(primary_trace(changed, self.p), trace)
        for result in trace["arms"].values():
            self.assertEqual(result["decision"]["verified"], "c")
            self.assertNotIn(["check", "d"], result["decision"]["trace"])
        del changed["checks"]["d"], changed["probes"]["Y"]
        self.assertEqual(primary_trace(changed, self.p), trace)

    def test_probe_is_charged_before_reranking_and_check_terminates(self):
        with patch.object(seq, "decide", wraps=seq.decide) as decide:
            obs, decision = seq.play(self.world, self.p, "scoped_probe_stop")
        self.assertEqual(decide.call_count, 2)
        self.assertEqual(decide.call_args_list[0].args[0]["messages"], [])
        after_probe = decide.call_args_list[1].args[0]
        self.assertEqual(
            (after_probe["work"], after_probe["messages"]), (1, [["probe", "X", True]])
        )
        self.assertEqual(obs["messages"][-1], ["check", "c", self.world["checks"]["c"]])
        self.assertEqual(
            decision, dict(verified="c", work=3, trace=[["probe", "X"], ["check", "c"]])
        )
        before = primary_trace(self.world, self.p)["arms"]["scoped_probe_stop"]
        self.world["probes"]["X"] = False
        after = primary_trace(self.world, self.p)["arms"]["scoped_probe_stop"]
        self.assertNotEqual(before["inputs"], after["inputs"])
        self.assertEqual(after["decision"]["trace"][:2], [["probe", "X"], ["check", "a"]])

    def test_unpaid_acceptance_can_change_recovery_but_never_the_input(self):
        p = self.p | {"budget": 0}
        first = primary_trace(self.world, p)["arms"]
        self.world["checks"]["c"]["accepted"] = False
        second = primary_trace(self.world, p)["arms"]
        for arm, row in first.items():
            self.assertEqual(row["decision"], dict(verified=None, work=0, trace=[]))
            for key in ("observation", "decision", "inputs", "action"):
                self.assertEqual(row[key], second[arm][key])
            self.assertEqual((row["recovery"], second[arm]["recovery"]), (1, 0))

    def test_runner_rejects_unknown_repeated_and_over_budget_requests(self):
        for budget, requests in (
            (1, [("check", "c")]),
            (6, [("probe", "X"), ("probe", "X")]),
            (6, [("check", "a"), ("check", "a")]),
            (6, [("check", "outside")]),
        ):
            with self.subTest(requests=requests), patch.object(seq, "decide", side_effect=requests):
                with self.assertRaises(ValueError):
                    seq.play(self.world, self.p | {"budget": budget}, "scoped_probe_stop")

    def test_invalid_costs_do_not_authorize_a_release(self):
        for change in ({"budget": float("nan")}, {"probe_cost": 0}, {"check_cost": -1}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                seq.play(self.world, self.p | change, "scoped_probe_stop")

    def test_scope_cost_and_acceptance_parity_with_separate_work_audit(self):
        for budget, scope, missing in product(range(7), ("here", "elsewhere"), (True, False)):
            p = self.p | {"budget": budget}
            self.world["diagnostic"].update(head="Y", scope=scope)
            self.world["checks"]["c"]["scope"] = scope
            self.world["probes"]["X"] = missing
            for arm in ("cache_directed", "scoped_probe_stop"):
                _, decision = seq.play(self.world, p, arm)
                self.assertEqual(decision, op.decide(op.observe(self.world, p), p, arm))
                audited = validation.score(self.world, decision, p)
                self.assertEqual(audited["work"], decision["work"])
