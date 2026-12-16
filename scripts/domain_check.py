"""Stress diagnostic scheduling with a message from a mismatched namespace."""

import json
import sys
from fractions import Fraction
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.extension import audited, replay
from gnn_proof_repair.domain import load
from gnn_proof_repair.policy import Suggestion
from gnn_proof_repair.verify import command

ARMS = {"fresh": "both", "stale": "both", "masked": "later_only"}
BUDGETS = (1, 2, 3)


def build():
    cfg, config_hash, problems, modules, _ = load(ROOT / "fixtures/small.json")
    cmd = command(cfg["lean_toolchain"], cfg["lean_revision"])
    rows = []
    for problem in problems:
        if problem["failure"] != "name":
            continue
        goal = problem["target"]
        module = modules[problem["module"]]
        fresh = audited(cmd, cfg, module, goal, problem["broken"])
        candidates = problem["candidates"]
        audits = {row["id"]: audited(cmd, cfg, module, goal, row["term"]) for row in candidates}
        accepted, = (row for row in candidates if audits[row["id"]]["state"] == "accepted")
        name = problem["module"]
        stale_module = module.replace(f"namespace {name}\n", f"namespace Historical\nnamespace {name}\n")
        stale_module = stale_module.replace(f"end {name}\n", f"end {name}\nend Historical\n")
        stale = audited(cmd, cfg, stale_module, goal, accepted["term"])
        if fresh["state"] != "rejected" or fresh["diagnostic"] != "unknown_name":
            raise ArithmeticError("Fresh control failed to identify an unavailable name")
        if (stale["state"], stale["diagnostic"], stale["dependency"]) != (
            "rejected", "unknown_name", accepted["term"].split()[0]
        ):
            raise ArithmeticError("Stale control failed to identify the currently available name")
        inventory = tuple(
            Suggestion(row["id"], row["term"].split()[0], row["signature"]) for row in candidates
        )
        orders = []
        for order in permutations(inventory):
            outcomes = {}
            for budget in BUDGETS:
                outcomes[str(budget)] = {
                    arm: replay(goal, order, stale if arm == "stale" else fresh,
                                audits, budget, replay_arm)
                    for arm, replay_arm in ARMS.items()
                }
            orders.append({"order": [item.id for item in order], "outcomes": outcomes})
        rows.append({"fixture": problem["id"], "fresh_diagnostic": fresh,
                     "stale_diagnostic": stale, "current_audits": audits, "orders": orders})
    orders = [order for row in rows for order in row["orders"]]
    shares = {
        str(budget): {
            arm: str(Fraction(sum(o["outcomes"][str(budget)][arm]["accepted"] for o in orders),
                              len(orders)))
            for arm in ARMS
        }
        for budget in BUDGETS
    }
    return {
        "schema": "gnn-proof-repair/stale-diagnostic-v1",
        "question": "What happens if a scheduler reuses an absent-name message from a mismatched namespace?",
        "finding": "Fresh, masked, and stale first-call acceptance are 1, 1/3, and 0. "
                   "With the stale message, cumulative acceptance is 2/3 after two calls and 1 after three.",
        "limitation": "The namespace mismatch is deliberately constructed for two rename fixtures. "
                      "All live candidate attempts use the pinned current environment, and the "
                      "comparison does not estimate how often stale diagnostics occur.",
        "config_sha256": config_hash,
        "lean_revision": cfg["lean_revision"],
        "measures": {"acceptance_share_by_budget": shares, "total_orders": len(orders), "rows": rows},
    }


def recompute():
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/domain-check.json").write_bytes(recompute())
