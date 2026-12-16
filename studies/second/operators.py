"""Dependency-aware invalidation of cached Lean proof receipts."""

from random import Random

from scripts.generative import accepted, audit_packet

SPEC = dict(
    name="Transitive proof maintenance",
    question="Does following declared dependencies reduce invalid cached proofs after revisions?",
    unit="recheck charge plus invalidity penalty per proof", direction="min",
    baseline="direct_invalidation", proposal="transitive_invalidation",
    latent="semantic_breakage", observation="revision_manifest", action="verification_queue",
    mechanism="Propagate changed imports across the visible dependency graph before scheduling checks.",
    stress="Make the manifest less complete and increase the chance that an edited dependency is incompatible.",
    recovery="Fraction of proof nodes left with invalid cached receipts.",
    limitation="Audited Lean terms serve as context only. A synthetic acyclic build graph and repair oracle model downstream effects.",
    parameters=dict(nodes=18, edge_rate=0.62, edit_rate=0.20, incompatible_rate=0.58,
                    omission_rate=0.06, check_price=0.32, invalid_penalty=2.0),
    settings=dict(development={}, mechanism=dict(omission_rate=0.0, edge_rate=0.95),
                  stress=dict(omission_rate=0.45, incompatible_rate=0.78, edit_rate=0.30)),
)


def generate(seed, p):
    rng = Random(seed)
    anchors = [(case.name, candidate.name) for case in audit_packet()
               for candidate, receipt in zip(case.inventory, case.receipts, strict=True)
               if accepted(candidate, receipt, case.scope)]
    rng.shuffle(anchors)
    imports, manifest, incompatible = [], [], []
    # Lower node indices are older dependencies, making the synthetic graph acyclic.
    for node in range(p["nodes"]):
        choices = rng.sample(range(node), min(node, 2))
        imports.append([dep for dep in choices if rng.random() < p["edge_rate"]])
        edited = rng.random() < p["edit_rate"]
        if edited and rng.random() >= p["omission_rate"]:
            manifest.append(node)
        if edited and rng.random() < p["incompatible_rate"]:
            incompatible.append(node)
    return dict(imports=imports, manifest=manifest, incompatible=incompatible, anchors=anchors)


def observe(world, p):
    return dict(imports=world["imports"], manifest=world["manifest"])


def closure(imports, starts):
    affected = set(starts)
    for node, dependencies in enumerate(imports):
        if affected.intersection(dependencies):
            affected.add(node)
    return affected


def decide(obs, p, arm):
    manifest = set(obs["manifest"])
    if arm == "direct_invalidation":
        checks = manifest | {node for node, deps in enumerate(obs["imports"]) if manifest.intersection(deps)}
    else:
        checks = closure(obs["imports"], manifest)
    return dict(checks=sorted(checks))


def score(world, decision, p):
    invalid = closure(world["imports"], world["incompatible"])
    unresolved = invalid.difference(decision["checks"])
    denominator = len(world["imports"])
    return dict(score=(p["check_price"] * len(decision["checks"]) + p["invalid_penalty"] * len(unresolved)) / denominator,
                recovery=len(unresolved) / denominator)
