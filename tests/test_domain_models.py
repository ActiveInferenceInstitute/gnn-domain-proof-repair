import unittest

from studies.primary import operators as repair
from studies.second import operators as maintenance


class RepairTests(unittest.TestCase):
    def test_stale_scope_and_charge(self):
        p = repair.SPEC["parameters"] | {"budget": 2}
        world = dict(scope="now", diagnostic=dict(head="new", scope="then"),
                     candidates=[{"key": "a", "head": "new"}, {"key": "b", "head": "old"}],
                     checks={"a": dict(scope="now", accepted=True, unknown=False),
                             "b": dict(scope="now", accepted=False, unknown=True)},
                     probes={"new": False, "old": True})
        obs = repair.observe(world, p)
        guarded = repair.decide(obs, p, "scoped_probe_stop")
        baseline = repair.decide(obs, p, "cache_directed")
        self.assertEqual(guarded["trace"], [["check", "a"]])
        self.assertAlmostEqual(repair.score(world, guarded, p)["score"], 0.76)
        self.assertEqual(repair.score(world, baseline, p), {"score": -0.24, "recovery": 1})

    def test_probe_cost_and_abstention(self):
        p = repair.SPEC["parameters"]
        obs = dict(scope="now", diagnostic=dict(head="different", scope="then"),
                   candidates=[{"key": "a", "head": "same"}, {"key": "b", "head": "same"}],
                   check_releases={}, probe_releases={"same": True})
        result = repair.decide(obs, p, "scoped_probe_stop")
        self.assertEqual(result, dict(verified=None, work=1, trace=[["probe", "same"]]))
        self.assertIsNone(repair.decide(obs | {"candidates": []}, p, "scoped_probe_stop")["verified"])


class MaintenanceTests(unittest.TestCase):
    def test_transitive_chain_and_score(self):
        p = maintenance.SPEC["parameters"]
        world = dict(imports=[[], [0], [1], []], manifest=[0], incompatible=[0])
        obs = maintenance.observe(world, p)
        self.assertEqual(maintenance.observe(world | {"incompatible": []}, p), obs)
        direct = maintenance.decide(obs, p, "direct_invalidation")
        transitive = maintenance.decide(obs, p, "transitive_invalidation")
        self.assertEqual(direct, {"checks": [0, 1]})
        self.assertEqual(transitive, {"checks": [0, 1, 2]})
        self.assertAlmostEqual(maintenance.score(world, direct, p)["score"], 0.66)
        self.assertAlmostEqual(maintenance.score(world, transitive, p)["score"], 0.24)

    def test_unlogged_break_and_isolated_node(self):
        p = maintenance.SPEC["parameters"]
        world = dict(imports=[[], [0], []], manifest=[], incompatible=[0])
        decision = maintenance.decide(maintenance.observe(world, p), p, "transitive_invalidation")
        self.assertEqual(decision, {"checks": []})
        self.assertEqual(maintenance.score(world, decision, p)["recovery"], 2 / 3)
