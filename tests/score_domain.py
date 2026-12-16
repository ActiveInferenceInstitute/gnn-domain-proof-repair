"""Validate and score a public trace against its independent Lean audit."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


def encode(data: object) -> bytes:
    return (json.dumps(data, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode()


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def score(public: dict, evaluator: dict) -> dict:
    public = {key: value for key, value in public.items() if key != "execution"}
    require(public["schema"] == "gnn-proof-repair/public-v1", "Unknown public schema")
    require(evaluator["schema"] == "gnn-proof-repair/evaluator-v1", "Unknown evaluator schema")
    require(
        evaluator["public_sha256"] == hashlib.sha256(encode(public)).hexdigest(),
        "Public trace does not match its evaluator",
    )
    controls = evaluator["controls"]
    budget = public["budgets"]["check_budget"]
    require(budget == 8, "Unexpected check budget")
    expected_policies = {"retrieval", "diagnostic"}
    results = []
    seen: set[tuple[str, str]] = set()
    require(len(public["episodes"]) == len(evaluator["episodes"]), "Incomplete audit")
    for episode, audit in zip(public["episodes"], evaluator["episodes"], strict=True):
        problem, module, policy = (episode[key] for key in ("problem", "module", "policy"))
        require((problem, policy) not in seen and policy in expected_policies, "Duplicate episode")
        seen.add((problem, policy))
        for key in ("problem", "module", "policy", "terminal"):
            require(episode[key] == audit[key], f"Episode audit mismatch: {key}")
        control = controls[problem]
        require(control["original_check"]["state"] == "accepted", "Original was not accepted")
        require(control["original_check"]["axioms"] == [], "Original has axioms")
        require(control["broken_check"]["state"] == "rejected", "Starting proof was not rejected")
        expected_observations = [{
            "kind": control["broken_check"]["diagnostic"],
            "dependency": control["broken_check"]["dependency"],
        }]
        attempts = iter(audit["attempts"])
        tried: list[str] = []
        offered = None
        goal = None
        end = None
        for event in episode["events"]:
            view, action = event["pre_action"], event["action"]
            require(end is None, "Event after termination")
            require(view["calls_used"] == len(tried), "Incorrect elapsed call count")
            require(view["calls_left"] == budget - len(tried), "Incorrect remaining call count")
            require(view["tried"] == tried, "Incorrect attempt history")
            require(view["observations"] == expected_observations, "Incorrect observation history")
            if offered is None:
                offered, goal = view["candidates"], view["goal"]
                require(
                    hashlib.sha256(goal.encode()).hexdigest() == control["target_sha256"],
                    "Public goal differs from the pinned theorem",
                )
            require(view["candidates"] == offered and view["goal"] == goal, "The public problem changed")
            options = {candidate["id"] for candidate in offered}
            if action["kind"] == "stop":
                require(event["calls_charged"] == 0 and "observation" not in event, "Invalid stop")
                require(episode["terminal"] == "timeout" or options == set(tried), "Premature stop")
                end = episode["terminal"]
                continue
            require(action["kind"] == "check_candidate", "Unknown action")
            candidate = action["candidate"]
            require(candidate in options and candidate not in tried, "Unavailable candidate")
            require(event["calls_charged"] == 1 and len(tried) < budget, "Check budget violated")
            item = next(attempts, None)
            require(item is not None and item["candidate"] == candidate, "Missing candidate audit")
            observation = {"kind": item["diagnostic"], "dependency": item["dependency"]}
            require(event["observation"] == observation, "Public observation differs from audit")
            tried.append(candidate)
            expected_observations.append(observation)
            if item["state"] in {"accepted", "timeout"}:
                require(item["state"] == item["diagnostic"], "Invalid terminal diagnostic")
                if item["state"] == "accepted":
                    require(item["axioms"] == [], "Accepted term has an axiom")
                end = item["state"]
            else:
                require(item["state"] == "rejected", "Unknown check result")
        require(next(attempts, None) is None, "Unused audit")
        if end is None and len(tried) == budget:
            end = "budget_exhausted"
        require(end == episode["terminal"], "Terminal outcome disagrees with audit")
        results.append({
            "problem": problem, "module": module, "policy": policy,
            "failure": control["failure"], "terminal": end, "checks": len(tried),
        })
    require(seen == {(key, policy) for key in controls for policy in expected_policies}, "Unmatched set")
    results.sort(key=lambda row: (row["problem"], row["policy"]))
    policies: dict[str, list[dict]] = defaultdict(list)
    for row in results:
        policies[row["policy"]].append(row)
    summary = {
        policy: {
            "episodes": len(rows),
            "accepted": sum(row["terminal"] == "accepted" for row in rows),
            "checks": sum(row["checks"] for row in rows),
            "checks_to_accept": sum(row["checks"] for row in rows if row["terminal"] == "accepted"),
            "outcomes": dict(Counter(row["terminal"] for row in rows)),
        }
        for policy, rows in policies.items()
    }
    return {"schema": "gnn-proof-repair/score-v1", "episodes": results, "policy": summary}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public", type=Path)
    parser.add_argument("evaluator", type=Path)
    args = parser.parse_args()
    print(encode(score(json.loads(args.public.read_bytes()), json.loads(args.evaluator.read_bytes())))
          .decode(), end="")


if __name__ == "__main__":
    main()
