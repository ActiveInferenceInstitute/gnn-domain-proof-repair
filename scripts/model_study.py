"""Replay a complete permutation census with and without the initial compiler message."""

import json
import sys
from fractions import Fraction
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gnn_proof_repair.policy import Observation, Suggestion, View, choose  # noqa: E402

ARMS = ("retrieval", "diagnostic", "masked")


def replay(problem, terminal, budget):
    """Infer acceptance only when the original retrieval trace checked every entry."""
    inventory = tuple(Suggestion(c["id"], c["term"].split()[0], c["signature"])
                      for c in problem["candidates"])
    if (not inventory or len(set(c.id for c in inventory)) != len(inventory)
            or terminal["terminal"] != "accepted" or terminal["checks"] != len(inventory)
            or budget < len(inventory)):
        raise ValueError("need exhaustive accepted retrieval coverage and adequate budget")
    accepted = inventory[-1].id
    if problem["failure"] == "name":
        head = problem["broken"].split()[0]
        if any((c.dependency == head) == (c.id == accepted) for c in inventory):
            raise ValueError("missing name cannot explain this inventory")
        failure = Observation("unknown_name", head)
    elif problem["failure"] in {"type", "order"}:
        failure = Observation("type_mismatch", None)
    else:
        raise ValueError("unsupported failure class")

    def dispatch(order, arm):
        observations = [] if arm == "masked" else [failure]
        public = tuple(Suggestion(f"slot-{i}", entry.dependency, entry.signature)
                       for i, entry in enumerate(order))
        identities = {token.id: item.id for token, item in zip(public, order, strict=True)}
        tried = []
        for i in range(len(order)):
            view = View(problem["target"], public, tuple(observations), tuple(tried), i, budget - i)
            action = choose("diagnostic" if arm == "masked" else arm, view)
            if identities[action] == accepted:
                return i + 1
            tried.append(action)
            observations.append(failure)
        raise ValueError("failed to reach an accepted candidate")

    orders = [{"rank": [c.id for c in order], **{a: dispatch(order, a) for a in ARMS}}
              for order in permutations(inventory)]
    return {"problem": problem["id"], "failure": problem["failure"],
            "accepted": accepted, "orders": orders}


def study():
    pilot = json.loads((ROOT / "evidence/pilot.json").read_bytes())
    cases = json.loads((ROOT / "fixtures/problems.json").read_bytes())
    episodes = {r["problem"]: r for r in pilot["episodes"] if r["policy"] == "retrieval"}
    rows = [replay(case, episodes[case["id"]], pilot["budgets"]["check_budget"]) for case in cases]
    means = {arm: float(sum(Fraction(sum(o[arm] for o in row["orders"]), len(row["orders"]))
                            for row in rows)) for arm in ARMS}
    return {
        "question": "Does the initial diagnostic still save calls after randomizing retrieval rank?",
        "finding": (f"Under uniform ordering, retrieval costs {means['retrieval']:g} checks in expectation, "
                    f"diagnostic ranking costs {means['diagnostic']:g}, and masking the initial message "
                    f"raises diagnostic cost to {means['masked']:.2f}."),
        "limitation": "The replay fixes Lean outcomes, modeled failure messages and sufficient wall time.",
        "order_count": sum(len(row["orders"]) for row in rows),
        "expected_checks": means, "problems": rows,
    }


def recompute() -> bytes:
    return (json.dumps(study(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    (ROOT / "evidence/model-study.json").write_bytes(recompute())
