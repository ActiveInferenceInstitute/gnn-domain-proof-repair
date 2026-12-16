"""Independent edit streams and reverse traversal of invalidated caches."""
from collections import deque
from random import Random
from statistics import fmean

from scripts.generative import audit_packet


def generate(seed, p):
    choices, edges, edits, omissions, faults, labels = (
        Random(f"revisions/{i}/{seed}") for i in range(6))
    anchors = []
    for task in audit_packet():
        for candidate,r in zip(task.inventory,task.receipts,strict=True):
            if (r.candidate,r.term_digest,r.scope) != (candidate.name,candidate.term_digest,task.scope):
                raise ValueError("unbound receipt")
            if r.state == "accepted" and not r.axioms:
                anchors.append((task.name,candidate.name))
    imports, changed, missing, broken = [], set(), set(), set()
    for i in range(p["nodes"]):
        pool = list(range(i))
        choices.shuffle(pool)
        imports.append([j for j in pool[:2] if edges.random() < p["edge_rate"]])
        if edits.random() < p["edit_rate"]:
            changed.add(i)
        if omissions.random() < p["omission_rate"]:
            missing.add(i)
        if faults.random() < p["incompatible_rate"]:
            broken.add(i)
    return dict(imports=imports,manifest=sorted(changed-missing),incompatible=sorted(changed & broken),
                anchors=labels.sample(anchors,len(anchors)))


def score(world, decision, p):
    n = len(world["imports"])
    reverse = [set() for _ in range(n)]
    for node,deps in enumerate(world["imports"]):
        for earlier in deps:
            if not 0 <= earlier < node:
                raise ValueError("invalid predecessor")
            reverse[earlier].add(node)
    pending = deque(world["incompatible"])
    broken = set()
    while pending:
        node = pending.popleft()
        if node not in broken:
            broken.add(node)
            pending.extend(reverse[node])
    checks = set(decision["checks"])
    if len(checks) != len(decision["checks"]) or checks - set(range(n)):
        raise ValueError("bad check list")
    missed = len(broken - checks)
    return dict(score=(p["invalid_penalty"]*missed + p["check_price"]*len(checks))/n,
                recovery=missed/n, checked=len(checks), broken=len(broken))


def diagnostics(op):
    out = {}
    for omission in (0., .45, 1.):
        for incompatible in (0., 1.):
            p = op.SPEC["parameters"] | dict(omission_rate=omission, incompatible_rate=incompatible)
            gains = []
            for seed in range(10000,10032):
                w = generate(seed,p)
                obs = op.observe(w,p)
                a,b = [score(w,op.decide(obs,p,op.SPEC[k]),p) for k in ("baseline","proposal")]
                if b["recovery"] > a["recovery"] or (omission == 0 and b["recovery"]):
                    raise ArithmeticError("uncovered dependency")
                gains.append((a["recovery"]-b["recovery"],a["score"]-b["score"]))
            tag = f"omission{round(100*omission)}_incompatible{round(100*incompatible)}"
            out[f"fraction_saved_{tag}"],out[f"gain_{tag}"] = map(fmean,zip(*gains))
    return out
