"""Direct Lean controls, a hand calculation and an independent trace replay."""

import json
import sys
import unittest
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from score_domain import encode as score_bytes
from score_domain import score

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import experiment  # noqa: E402
from gnn_proof_repair.domain import encode, fingerprint, load, simulate  # noqa: E402
from gnn_proof_repair.policy import Observation, Suggestion, View, choose  # noqa: E402
from gnn_proof_repair.verify import check, command  # noqa: E402

CONFIG = ROOT / "fixtures" / "small.json"
PRELUDE = "prelude\nimport Init.Prelude"
GOAL = "(p : Prop) (h : p) : p"


class TestPilotConfiguration(unittest.TestCase):
    def test_valid_input_retains_the_registered_fixture_and_digest(self) -> None:
        with patch("gnn_proof_repair.domain.command", side_effect=AssertionError):
            self.assertEqual(experiment.load(CONFIG), load(CONFIG))

    def test_valid_simulation_reaches_the_pinned_toolchain_lookup(self) -> None:
        fixture = json.loads(CONFIG.read_bytes())
        with patch("gnn_proof_repair.domain.command", side_effect=RuntimeError("lookup")) as lookup:
            with self.assertRaisesRegex(RuntimeError, "lookup"):
                experiment.simulate(CONFIG, 17)
            lookup.assert_called_once_with(fixture["lean_toolchain"], fixture["lean_revision"])

    def test_invalid_budgets_fail_before_fixture_reads_or_compiler_lookup(self) -> None:
        literals = ("8.0", "8e0", "8.1", "7", "9", "true", "false", '"8"', "null", "[]", "{}")
        message = "check_budget must be the JSON integer 8"
        with TemporaryDirectory() as scratch, patch("gnn_proof_repair.domain.command") as lookup:
            config = Path(scratch) / CONFIG.name
            for literal in literals:
                with self.subTest(literal=literal):
                    config.write_text(
                        '{"schema":"gnn-proof-repair/experiment-v1","check_budget":' + literal + "}"
                    )
                    with self.assertRaisesRegex(ValueError, message):
                        experiment.load(config)
                    with self.assertRaisesRegex(ValueError, message):
                        experiment.simulate(config, 17)
            lookup.assert_not_called()

    def test_missing_budget_is_rejected(self) -> None:
        with TemporaryDirectory() as scratch:
            config = Path(scratch) / CONFIG.name
            fixture = json.loads(CONFIG.read_bytes())
            del fixture["check_budget"]
            config.write_bytes(encode(fixture))
            with self.assertRaisesRegex(ValueError, "check_budget must be the JSON integer 8"):
                experiment.load(config)

    def test_pinned_inventory_still_required(self) -> None:
        with TemporaryDirectory() as scratch:
            config = Path(scratch) / CONFIG.name
            fixture = json.loads(CONFIG.read_bytes())
            fixture["problems_sha256"] = "0" * 64
            config.write_bytes(encode(fixture))
            with self.assertRaisesRegex(ValueError, "Unreviewed v1"):
                experiment.load(config)


class TestChecker(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        config, *_ = load(CONFIG)
        cls.cmd = command(config["lean_toolchain"], config["lean_revision"])
        cls.timeout = config["call_timeout_ms"]

    def run_term(self, term: str, module: str = PRELUDE):
        return check(self.cmd, module, GOAL, term, "premise", frozenset(), self.timeout)

    def test_fixed_statement(self) -> None:
        self.assertEqual(self.run_term("h").state, "accepted")
        self.assertEqual(self.run_term("True.intro").state, "rejected")
        forged = "h)\ntheorem repairTarget : True := True.intro\n("
        self.assertEqual(self.run_term(forged).diagnostic, "forbidden_term")

    def test_axiom_audit(self) -> None:
        module = PRELUDE + "\naxiom injected {p : Prop} : p\ntheorem wrapper {p : Prop} : p := injected"
        result = self.run_term("wrapper")
        self.assertEqual((result.state, result.diagnostic), ("rejected", "unknown_name"))
        result = self.run_term("wrapper", module)
        self.assertEqual((result.state, result.diagnostic), ("rejected", "forbidden_axiom"))
        self.assertEqual(result.axioms, ("injected",))

    def test_explicit_and_transitive_placeholders(self) -> None:
        self.assertEqual(self.run_term("sorry").diagnostic, "forbidden_term")
        self.assertEqual(self.run_term("admit").diagnostic, "forbidden_term")
        module = PRELUDE + "\ntheorem incomplete {p : Prop} : p := sorry"
        result = self.run_term("incomplete", module)
        self.assertEqual(result.diagnostic, "forbidden_axiom")
        self.assertIn("sorryAx", result.axioms)

    def test_process_timeout(self) -> None:
        # The trusted test process cannot finish before the timeout. No real proof is fabricated.
        sleeper = (sys.executable, "-c", "import time; time.sleep(1)")
        result = check(sleeper, PRELUDE, GOAL, "h", "h", frozenset(), 30)
        self.assertEqual((result.state, result.diagnostic, result.dependency), ("timeout", "timeout", None))


class TestPolicy(unittest.TestCase):
    def setUp(self) -> None:
        self.view = View(
            GOAL,
            (
                Suggestion("a", "old", "p → p"),
                Suggestion("b", "old", "p → p"),
                Suggestion("c", "new", "p → p"),
            ),
            (Observation("unknown_name", "old"),),
            (), 0, 8,
        )

    def test_hand_computed_microcase(self) -> None:
        # Known absent premise gives dependency penalties (1, 1, 0).
        self.assertEqual(choose("retrieval", self.view), "a")
        self.assertEqual(choose("diagnostic", self.view), "c")
        after_a = replace(self.view, tried=("a",), calls_used=1, calls_left=7)
        self.assertEqual(choose("retrieval", after_a), "b")
        self.assertEqual(choose("diagnostic", after_a), "c")

    def test_one_changed_observation_and_missing_data(self) -> None:
        changed = replace(self.view, observations=(Observation("type_mismatch", "old"),))
        missing = replace(self.view, observations=(Observation("unknown_name", None),))
        self.assertEqual(choose("diagnostic", changed), "a")
        self.assertEqual(choose("diagnostic", missing), "a")
        self.assertEqual(choose("diagnostic", replace(self.view, elapsed_wall_ms=20)), "c")

    def test_forbidden_hidden_field(self) -> None:
        with self.assertRaises(TypeError):
            View(self.view.goal, self.view.candidates, (), (), 0, 8, original_term="secret")
        with self.assertRaises(AttributeError):
            _ = self.view.original_term


class TestExperiment(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.public, cls.evaluator = simulate(CONFIG, 17, {"revision": "test"})
        cls.scored = score(cls.public, cls.evaluator)

    def test_constructed_matched_totals(self) -> None:
        self.assertEqual(len(self.evaluator["controls"]), 6)
        self.assertEqual(
            {policy: (item["accepted"], item["checks"]) for policy, item in self.scored["policy"].items()},
            {"retrieval": (6, 14), "diagnostic": (6, 10)},
        )
        self.assertEqual(len(self.public["execution"]["timings"]), 12)
        self.assertNotIn(b"original_term", encode(self.public))
        self.assertNotIn(b"broken_term", encode(self.public))

    def test_replay_event_and_score_bytes(self) -> None:
        replay, evaluator = simulate(CONFIG, 17, {"revision": "another-metadata-value"})
        def stable(item: dict) -> bytes:
            return encode({key: value for key, value in item.items() if key != "execution"})

        self.assertEqual(stable(self.public), stable(replay))
        self.assertEqual(score_bytes(self.scored), score_bytes(score(replay, evaluator)))
        self.assertEqual(encode(self.evaluator), encode(evaluator))

    def test_failing_audit_is_detected(self) -> None:
        invalid = deepcopy(self.evaluator)
        invalid["episodes"][0]["attempts"][-1]["axioms"] = ["sorryAx"]
        with self.assertRaisesRegex(ValueError, "Accepted term has an axiom"):
            score(self.public, invalid)

    def test_changed_goal_is_detected_even_with_updated_pair_digest(self) -> None:
        altered = deepcopy(self.public)
        altered.pop("execution")
        episode = altered["episodes"][0]
        for event in episode["events"]:
            event["pre_action"]["goal"] = ": True"
        evaluator = self.evaluator | {"public_sha256": fingerprint(encode(altered))}
        with self.assertRaisesRegex(ValueError, "pinned theorem"):
            score(altered, evaluator)

    def test_caller_cannot_replace_target_and_supply_a_matching_digest(self) -> None:
        with TemporaryDirectory() as scratch:
            config = Path(scratch) / "small.json"
            copy = json.loads(CONFIG.read_bytes())
            problems = json.loads(CONFIG.with_name("problems.json").read_bytes())
            problems[0]["target"] = ": True"
            raw = encode(problems)
            config.with_name("problems.json").write_bytes(raw)
            copy["problems_sha256"] = fingerprint(raw)
            config.write_bytes(encode(copy))
            with self.assertRaisesRegex(ValueError, "Unreviewed v1"):
                load(config)
            copy = json.loads(CONFIG.read_bytes())
            copy["module_sha256"]["RepairA"] = fingerprint(b"changed module")
            config.write_bytes(encode(copy))
            with self.assertRaisesRegex(ValueError, "Unreviewed v1"):
                load(config)

    def test_fixture_digest_rejects_altered_target(self) -> None:
        with TemporaryDirectory() as scratch:
            config = Path(scratch) / "small.json"
            config.write_bytes(CONFIG.read_bytes())
            path = config.parent / "problems.json"
            source = CONFIG.with_name("problems.json").read_text()
            path.write_text(source.replace(": Or p q", ": True", 1))
            with self.assertRaisesRegex(ValueError, "Digest mismatch"):
                load(config)


if __name__ == "__main__":
    unittest.main()
