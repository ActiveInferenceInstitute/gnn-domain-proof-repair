"""Replay diagnostic ablations from independently checked Lean outcomes."""

import json
import sys
from dataclasses import asdict
from fractions import Fraction
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from gnn_proof_repair.domain import fingerprint, load
from gnn_proof_repair.policy import Observation, Suggestion, View, choose
from gnn_proof_repair.verify import check, command

ARMS = {
    "neither": (False, False),
    "initial_only": (True, False),
    "later_only": (False, True),
    "both": (True, True),
}
BUDGETS = (1, 2, 3)


def audited(cmd, cfg, module, goal, term):
    result = check(cmd, module, goal, term, term.split()[0],
                   frozenset(cfg["allowed_axioms"]), cfg["call_timeout_ms"])
    if result.state == "timeout":
        raise RuntimeError(f"Candidate verification timed out: {term}")
    record = asdict(result)
    del record["wall_ms"]
    record["axioms"] = list(record["axioms"])
    return record


def replay(goal, order, initial, outcomes, budget, arm):
    first, later = ARMS[arm]
    observed = [Observation(initial["diagnostic"], initial["dependency"])] if first else []
    attempts = []
    for step in range(min(budget, len(order))):
        view = View(goal, order, tuple(observed), tuple(attempts), step, budget - step)
        candidate = choose("diagnostic", view)
        attempts.append(candidate)
        result = outcomes[candidate]
        if result["state"] == "accepted":
            return {"accepted": True, "attempts": attempts}
        if later:
            observed.append(Observation(result["diagnostic"], result["dependency"]))
    return {"accepted": False, "attempts": attempts}


def summarize(problems, budget, arm):
    shares = []
    for row in problems:
        orders = row["orders"]
        successes = sum(order["outcomes"][str(budget)][arm]["accepted"] for order in orders)
        shares.append(Fraction(successes, len(orders)))
    return sum(shares, Fraction(0)) / len(shares)


def build():
    cfg, config_hash, problems, modules, model_hash = load(ROOT / "fixtures/small.json")
    cmd = command(cfg["lean_toolchain"], cfg["lean_revision"])
    rows = []
    for problem in problems:
        goal = problem["target"]
        args = (cmd, cfg, modules[problem["module"]], goal)
        original = audited(*args, problem["original"])
        broken = audited(*args, problem["broken"])
        if original["state"] != "accepted" or broken["state"] != "rejected":
            raise ValueError(f"Unusable paired controls: {problem['id']}")
        candidates = {row["id"]: row for row in problem["candidates"]}
        results = {key: audited(*args, row["term"]) for key, row in candidates.items()}
        inventory = tuple(Suggestion(key, row["term"].split()[0], row["signature"])
                          for key, row in candidates.items())
        orders = [
            {
                "order": [item.id for item in order],
                "outcomes": {str(budget): {
                    arm: replay(goal, order, broken, results, budget, arm) for arm in ARMS
                } for budget in BUDGETS},
            }
            for order in permutations(inventory)
        ]
        rows.append({
            "problem": problem["id"], "module": problem["module"], "failure": problem["failure"],
            "target_sha256": fingerprint(goal.encode()),
            "original": original, "broken": broken, "candidates": candidates,
            "audits": results, "orders": orders,
        })
    shares = {
        str(budget): {
            arm: {
                "all": str(summarize(rows, budget, arm)),
                "by_module": {
                    module: str(summarize([r for r in rows if r["module"] == module], budget, arm))
                    for module in modules
                },
            } for arm in ARMS
        } for budget in BUDGETS
    }
    return {
        "config_sha256": config_hash, "model_sha256": model_hash, "lean_revision": cfg["lean_revision"],
        "problems": rows, "acceptance_share": shares,
        "plot": {
            "title": "Verified repair within two calls",
            "unit": "acceptance, percent",
            "labels": ["Neither", "Initial only", "Later only", "Both"],
            "values": [100 * float(Fraction(shares["2"][arm]["all"])) for arm in ARMS],
            "caption": "Each problem is weighted equally across its full set of retrieval orders. "
                       "The original failure and later diagnostics were masked independently.",
        },
    }


def recompute():
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/extension.json").write_bytes(recompute())
