"""Budgeted diagnostic messages for new primary-study traces."""

from copy import deepcopy
from math import isfinite

from .operators import SPEC


def observe(world, p):
    """Expose syntactic metadata and the cached diagnostic only."""
    diagnostic = world["diagnostic"]
    return dict(
        scope=world["scope"],
        diagnostic=dict(head=diagnostic["head"], scope=diagnostic["scope"]),
        candidates=[dict(key=row["key"], head=row["head"]) for row in world["candidates"]],
        messages=[],
        work=0,
    )


def decide(obs, p, arm):
    """Return one request, or stop if no check is justified."""
    diagnostic = obs["diagnostic"]
    scoped = arm == "scoped_probe_stop"
    missing = set()
    if not scoped or diagnostic["scope"] == obs["scope"]:
        missing.add(diagnostic["head"])
    inventory = {row["key"]: row for row in obs["candidates"]}
    probed = set()
    for kind, label, result in obs["messages"]:
        if kind == "probe":
            probed.add(label)
            if result:
                missing.add(label)
        else:
            row = inventory.pop(label)
            if result["scope"] == obs["scope"]:
                if result["accepted"]:
                    return None
                if result["unknown"]:
                    missing.add(row["head"])

    eligible = [row for row in inventory.values() if row["head"] not in missing]
    if not inventory or (scoped and not eligible) or obs["work"] + p["check_cost"] > p["budget"]:
        return None
    row = (eligible or list(inventory.values()))[0]
    head = row["head"]
    if (
        scoped
        and head not in probed
        and sum(r["head"] == head for r in eligible) > 1
        and obs["work"] + p["probe_cost"] + p["check_cost"] <= p["budget"]
    ):
        return "probe", head
    return "check", row["key"]


def play(world, p, arm):
    """The evaluator owns the budget, receives requests and issues paid results."""
    if arm not in (SPEC["baseline"], SPEC["proposal"]):
        raise ValueError("unknown arm")
    costs = {"probe": p["probe_cost"], "check": p["check_cost"]}
    if (
        not all(map(isfinite, (p["budget"], *costs.values())))
        or p["budget"] < 0
        or min(costs.values()) <= 0
    ):
        raise ValueError("invalid work budget or cost")
    obs = observe(world, p)
    available = {
        "check": {row["key"] for row in obs["candidates"]},
        "probe": {row["head"] for row in obs["candidates"]},
    }
    if len(available["check"]) != len(obs["candidates"]):
        raise ValueError("ambiguous candidate key")
    verified = None
    trace = []
    while available["check"]:
        request = decide(deepcopy(obs), p.copy(), arm)
        if request is None:
            break
        kind, label = request
        if kind not in available or label not in available[kind]:
            raise ValueError("unavailable or repeated request")
        if obs["work"] + costs[kind] > p["budget"]:
            raise ValueError("request exceeds work budget")
        available[kind].remove(label)
        obs["work"] += costs[kind]
        trace.append([kind, label])
        if kind == "probe":
            result = world["probes"][label]
        else:
            receipt = world["checks"][label]
            result = {key: receipt[key] for key in ("accepted", "scope", "unknown")}
        obs["messages"].append([kind, label, result])
        if kind == "check" and result["accepted"] and result["scope"] == obs["scope"]:
            verified = label
            break
    return obs, dict(verified=verified, work=obs["work"], trace=trace)
