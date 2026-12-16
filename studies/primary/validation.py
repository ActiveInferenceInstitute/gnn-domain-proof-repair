"""Independent menu sampling and work audit on the same Lean receipt packet."""
from random import Random
from statistics import fmean

from scripts.generative import audit_packet


def generate(seed, p):
    choice, presence, stale, labels, rank = (Random(f"terms/{i}/{seed}") for i in range(5))
    population = tuple(x for x in audit_packet() if x.stale is not None)
    case = population[choice.randrange(len(population))]
    diagnostic = case.initial if stale.random() >= p["stale_rate"] else case.stale
    present = presence.random() < p["valid_inventory"]
    eligible, checks = [], {}
    for term, receipt in zip(case.inventory,case.receipts,strict=True):
        if term.name == "alternate":
            continue
        bound = (term.name, term.term_digest, case.scope) == (
            receipt.candidate, receipt.term_digest, receipt.scope)
        if not bound:
            raise ValueError("unbound audit input")
        accepted = receipt.state == "accepted" and not receipt.axioms
        if accepted and not present:
            continue
        label = "t%012x" % labels.randrange(1 << 48)
        if label in checks:
            raise ValueError("duplicate alias")
        eligible.append(dict(head=term.head, key=label))
        checks[label] = dict(accepted=accepted, scope=receipt.scope, unknown=receipt.diagnostic.kind=="unknown_name")
    order = rank.sample(eligible,len(eligible))
    probes = {row["head"]:any(checks[c["key"]]["unknown"] for c in eligible if c["head"]==row["head"])
              for row in eligible}
    return dict(diagnostic=dict(scope=diagnostic.scope,head=diagnostic.head),
                scope=case.scope,checks=checks,probes=probes,candidates=order)


def score(world, decision, p):
    seen, probed = set(),set()
    usable = {k for k,x in world["checks"].items() if x["scope"]==world["scope"] and x["accepted"]}
    verified = None
    for event,label in decision["trace"]:
        if verified is not None:
            raise ValueError("operation after success")
        if event == "probe" and label in world["probes"] and label not in probed:
            probed.add(label)
        elif event == "check" and label in world["checks"] and label not in seen:
            seen.add(label)
            if label in usable:
                verified = label
        else:
            raise ValueError("unissued or repeated operation")
    work = len(seen)*p["check_cost"] + len(probed)*p["probe_cost"]
    if decision["work"] != work or work > p["budget"] or verified != decision["verified"]:
        raise ValueError("unreconciled effort or acceptance")
    success = int(verified is not None)
    return dict(score=success*p["reward"] - work*p["charge"], recovery=int(bool(usable))-success,
                success=success, work=work, attainable=int(bool(usable)))


def diagnostics(op):
    out = {}
    for present in (0,1):
        for stale in (0,1):
            p = op.SPEC["parameters"] | dict(valid_inventory=present,stale_rate=stale)
            gains = []
            for seed in range(10000,10032):
                w = generate(seed,p)
                obs = op.observe(w,p)
                a,b = [score(w,op.decide(obs,p,op.SPEC[k]),p) for k in ("baseline","proposal")]
                if a["attainable"] != present or b["attainable"] != present:
                    raise ArithmeticError("packet inventory mismatch")
                gains.append((b["success"]-a["success"],a["work"]-b["work"]))
            label = f"present{present}_stale{stale}"
            out[f"additional_success_{label}"],out[f"work_saved_{label}"] = map(fmean,zip(*gains))
    return out
