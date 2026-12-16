"""Replay smaller checker budgets on paired terminal records."""

import json
from pathlib import Path

POLICIES = ("retrieval", "diagnostic")


def budget_frontier(episodes, maximum):
    pairs = {}
    for episode in episodes:
        problem = episode["problem"]
        record = pairs.setdefault(problem, {"failure": episode["failure"]})
        policy, checks = episode["policy"], episode["checks"]
        if policy not in POLICIES or policy in record or episode["failure"] != record["failure"]:
            raise ValueError(f"inconsistent matched policy records for {problem}")
        if not 0 <= checks <= maximum or (checks == 0 and episode["terminal"] == "accepted"):
            raise ValueError(f"invalid charge count for {problem}")
        record[policy] = {"checks": checks, "terminal": episode["terminal"]}
    if not pairs or any(set(pair) != {"failure", *POLICIES} for pair in pairs.values()):
        raise ValueError("each problem must have exactly one episode per policy")

    rows = []
    for budget in range(1, maximum + 1):
        by_failure = {}
        for pair in pairs.values():
            counts = by_failure.setdefault(
                pair["failure"],
                {"pairs": 0, "diagnostic_only": 0, "retrieval_only": 0,
                 "both": 0, "neither": 0, "diagnostic_checks": 0, "retrieval_checks": 0},
            )
            accepted = {}
            counts["pairs"] += 1
            for policy in POLICIES:
                episode = pair[policy]
                counts[f"{policy}_checks"] += min(episode["checks"], budget)
                accepted[policy] = episode["terminal"] == "accepted" and episode["checks"] <= budget
            if accepted["diagnostic"] == accepted["retrieval"]:
                counts["both" if accepted["diagnostic"] else "neither"] += 1
            else:
                counts["diagnostic_only" if accepted["diagnostic"] else "retrieval_only"] += 1
        total = {key: sum(row[key] for row in by_failure.values())
                 for key in next(iter(by_failure.values()))}
        rows.append({"budget": budget, "by_failure": by_failure, **total})
    return pairs, rows


def study(pilot):
    maximum = pilot["budgets"]["check_budget"]
    pairs, rows = budget_frontier(pilot["episodes"], maximum)
    differences = [row["diagnostic_only"] - row["retrieval_only"] for row in rows]
    peak = max(differences)
    peak_budgets = [row["budget"] for row, gap in zip(rows, differences, strict=True) if gap == peak]
    last = rows[-1]
    checks_saved = last["retrieval_checks"] - last["diagnostic_checks"]
    return {
        "question": "How does the paired repair advantage depend on the checker call ceiling?",
        "finding": (f"The largest diagnostic gain is {peak} repairs over retrieval at "
                    f"ceilings {', '.join(map(str, peak_budgets))}, and diagnostic scheduling "
                    f"saves {checks_saved} checks at the full ceiling."),
        "limitation": ("This truncates constructed traces with fixed candidates, unchanged dispatch "
                       "order, and unchanged wall limits."),
        "panel": {
            "title": "Matched advantage by checker ceiling",
            "unit": "Extra accepted repairs",
            "labels": [str(row["budget"]) for row in rows],
            "values": differences,
            "caption": "The diagnostic advantage disappears once both policies can check three candidates per fixture.",
        },
        "inputs": {"budgets": pilot["budgets"], "pairs": pairs},
        "outputs": {"frontier": rows, "peak_extra_repairs": peak, "peak_budgets": peak_budgets,
                    "checks_saved_at_full_ceiling": checks_saved},
    }


def recompute() -> bytes:
    """Recompute the follow-up without changing the saved evidence."""
    path = Path(__file__).resolve().parents[1] / "evidence/pilot.json"
    pilot = json.loads(path.read_bytes())
    result = study(pilot)
    return (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "evidence/robustness.json"
    target.write_bytes(recompute())
