"""Bounded diagnostic repair using replay of audited Lean candidate terms."""

from random import Random

from scripts.generative import accepted, audit_packet

SPEC = dict(
    name="Stale probes and repair abstention",
    question="How do scope checks and abstention affect repair when a cached diagnostic is stale?",
    unit="net audited repair units per task", direction="max",
    baseline="cache_directed", proposal="scoped_probe_stop",
    latent="valid_candidate", observation="probe_and_check_messages", action="repair_schedule",
    mechanism="Match diagnostic scope before exclusion, run bounded fresh existence probes, and stop if every head is excluded.",
    stress="Raise stale-diagnostic and missing-repair frequency while reducing the work budget.",
    recovery="Incidence of a missed attainable repair across all tasks, counting unattainable tasks as zero.",
    limitation="Two authored name-failure goals, packet-bound checks, and modeled probe and check charges.",
    parameters=dict(stale_rate=0.25, valid_inventory=0.82, budget=6, probe_cost=1,
                    check_cost=2, charge=0.12, reward=1.0),
    settings=dict(development={}, mechanism=dict(stale_rate=0.75),
                  stress=dict(stale_rate=0.9, valid_inventory=0.45, budget=4)),
)


def generate(seed, p):
    rng = Random(seed)
    case = rng.choice([row for row in audit_packet() if row.stale is not None])
    stale = rng.random() < p["stale_rate"]
    valid_menu = rng.random() < p["valid_inventory"]
    diagnostic = case.stale if stale else case.initial
    candidates, checks, probes = [], {}, {}
    for index, (term, receipt) in enumerate(zip(case.inventory, case.receipts, strict=True)):
        verified = accepted(term, receipt, case.scope)
        # The scoped named term is the repair under study. The alternative
        # connective term from the parent study is outside this candidate menu.
        if term.name == "alternate" or (verified and not valid_menu):
            continue
        key = f"t{rng.getrandbits(48):012x}"
        candidates.append(dict(key=key, head=term.head))
        checks[key] = dict(accepted=verified, scope=receipt.scope, unknown=receipt.diagnostic.kind == "unknown_name")
        if receipt.diagnostic.kind == "unknown_name":
            probes[term.head] = True
        else:
            probes.setdefault(term.head, False)
    rng.shuffle(candidates)
    return dict(scope=case.scope, diagnostic=dict(head=diagnostic.head, scope=diagnostic.scope),
                candidates=candidates, checks=checks, probes=probes)


def observe(world, p):
    # Potential messages can be read inside decide only after paying for the action.
    return dict(scope=world["scope"], diagnostic=world["diagnostic"], candidates=world["candidates"],
                probe_releases=world["probes"], check_releases=world["checks"])


def decide(obs, p, arm):
    diagnostic = obs["diagnostic"]
    scoped = arm == "scoped_probe_stop"
    missing = {diagnostic["head"]} if not scoped or diagnostic["scope"] == obs["scope"] else set()
    inventory = list(obs["candidates"])
    probed, trace = set(), []
    work = 0
    verified = None
    while inventory and work + p["check_cost"] <= p["budget"]:
        eligible = [row for row in inventory if row["head"] not in missing]
        if scoped and not eligible:
            break
        row = (eligible or inventory)[0]
        head, key = row["head"], row["key"]
        if (scoped and head not in probed and sum(r["head"] == head for r in eligible) > 1
                and work + p["probe_cost"] + p["check_cost"] <= p["budget"]):
            probed.add(head)
            work += p["probe_cost"]
            trace.append(["probe", head])
            if obs["probe_releases"][head]:
                missing.add(head)
                continue
        work += p["check_cost"]
        inventory.remove(row)
        trace.append(["check", key])
        receipt = obs["check_releases"][key]
        if receipt["accepted"] and receipt["scope"] == obs["scope"]:
            verified = key
            break
        if receipt["unknown"] and receipt["scope"] == obs["scope"]:
            missing.add(head)
    return dict(verified=verified, work=work, trace=trace)


def score(world, decision, p):
    receipt = world["checks"].get(decision["verified"])
    repaired = bool(receipt and receipt["accepted"] and receipt["scope"] == world["scope"])
    attainable = any(r["accepted"] and r["scope"] == world["scope"] for r in world["checks"].values())
    return dict(score=p["reward"] * repaired - p["charge"] * decision["work"],
                recovery=int(attainable and not repaired))
