"""Provenance-aware bounded diagnosis over a frozen and audited Lean packet."""

from __future__ import annotations

from dataclasses import dataclass, replace
from functools import cache
from hashlib import sha256
from pathlib import Path

from gnn_research.runtime import rng
from src.gnn_proof_repair.domain import load
from src.gnn_proof_repair.verify import check, command

SPEC = {
    "question": "Does environment provenance preserve bounded proof-repair success under stale diagnostics?",
    "finding": "Matched schedules reuse current Lean audits and vary stale evidence, inventory coverage and modeled interruption.",
    "limitation": "The pinned Lean packet is authored. Costs and interruptions are modeled. An alternate module is a holdout within this packet, with no inference to historical migrations.",
    "unit": "audited repair per world",
    "baseline": "diagnostic",
    "proposal": "provenance",
    "direction": "max",
    "development": "module-a-fresh",
    "heldout": "module-b-variable-menu",
    "roles": {"validity": "HiddenState", "diagnostic": "Observation", "action": "Action",
              "remaining": "Time"},
    "parameters": {"probe_cost": 1, "check_cost": 2, "work_budget": 5, "check_budget": 2,
                   "heldout_stale_probability": 0.8, "heldout_interrupt_probability": 0.1},
}
P = SPEC["parameters"]
POLICIES = ("rank", "diagnostic", "scoped", "provenance")
ROOT = Path(__file__).resolve().parents[1]


def fingerprint(*fields: str) -> str:
    digest = sha256()
    for value in fields:
        encoded = value.encode()
        digest.update(len(encoded).to_bytes(8, "big"))
        digest.update(encoded)
    return digest.hexdigest()


@dataclass(frozen=True)
class Candidate:
    name: str
    head: str
    term_digest: str


@dataclass(frozen=True)
class Diagnostic:
    kind: str
    head: str | None
    scope: str


@dataclass(frozen=True)
class Receipt:
    candidate: str
    term_digest: str
    scope: str
    state: str
    axioms: tuple[str, ...]
    diagnostic: Diagnostic


@dataclass(frozen=True)
class Case:
    name: str
    module: str
    scope: str
    initial: Diagnostic
    stale: Diagnostic | None
    inventory: tuple[Candidate, ...]
    receipts: tuple[Receipt, ...]


@cache
def audit_packet() -> tuple[Case, ...]:
    """Audit only digest-pinned authored terms and their exact fixed goals once."""
    cfg, _, problems, modules, _ = load(ROOT / "fixtures/small.json")
    cmd = command(cfg["lean_toolchain"], cfg["lean_revision"])
    cases = []
    for problem in problems:
        module_name = problem["module"]
        module = modules[module_name]
        target = problem["target"]
        scope = fingerprint(cfg["lean_revision"], module, target)

        def audit(text: str, context: str = module):
            result = check(cmd, context, target, text, text.split()[0],
                           frozenset(cfg["allowed_axioms"]), cfg["call_timeout_ms"])
            if result.state == "timeout":
                raise RuntimeError(f"Frozen packet audit timed out for {problem['id']}")
            return result

        def diagnostic(result, context: str) -> Diagnostic:
            return Diagnostic(result.diagnostic, result.dependency, context)

        initial_result = audit(problem["broken"])
        if initial_result.state != "rejected":
            raise ArithmeticError("The frozen mutation must fail")
        candidates = [*problem["candidates"], {"id": "alternate", "term": problem["original"]}]
        inventory, receipts = [], []
        for row in candidates:
            term = row["term"]
            result = audit(term)
            candidate = Candidate(row["id"], term.split()[0], fingerprint(term))
            inventory.append(candidate)
            receipts.append(Receipt(candidate.name, candidate.term_digest, scope,
                                    result.state, result.axioms, diagnostic(result, scope)))
        if sum(accepted(candidate, receipt, scope)
               for candidate, receipt in zip(inventory, receipts, strict=True)) != 2:
            raise ArithmeticError("The authored packet must have two distinct valid terms")
        stale = None
        if problem["failure"] == "name":
            shifted = module.replace(f"namespace {module_name}\n", f"namespace Historical\nnamespace {module_name}\n")
            shifted = shifted.replace(f"end {module_name}\n", f"end {module_name}\nend Historical\n")
            result = audit(problem["candidates"][-1]["term"], shifted)
            if result.diagnostic != "unknown_name" or result.dependency != inventory[-2].head:
                raise ArithmeticError("The historical scope did not produce the specified absent-name diagnostic")
            stale = diagnostic(result, fingerprint(cfg["lean_revision"], shifted, target))
        cases.append(Case(problem["id"], module_name, scope, diagnostic(initial_result, scope),
                          stale, tuple(inventory), tuple(receipts)))
    return tuple(cases)


def accepted(candidate: Candidate, receipt: Receipt, scope: str) -> bool:
    """A successful check is usable only for the same scope, candidate and term."""
    return (receipt.candidate == candidate.name and receipt.term_digest == candidate.term_digest
            and receipt.scope == scope and receipt.state == "accepted" and not receipt.axioms)


def missing_heads(observations: tuple[Diagnostic, ...], policy: str, scope: str) -> frozenset:
    if policy == "rank":
        return frozenset()
    return frozenset(observation.head for observation in observations
                     if observation.kind == "unknown_name"
                     and (policy == "diagnostic" or observation.scope == scope))


def choose(inventory: tuple[Candidate, ...], observations: tuple[Diagnostic, ...], policy: str,
           scope: str, work: int, checks: int, probed: frozenset[str]) -> tuple[str, Candidate | str | None]:
    if not inventory or checks == 0 or work < P["check_cost"]:
        return "stop", None
    missing = missing_heads(observations, policy, scope)
    first = next((row for row in inventory if row.head not in missing), inventory[0])
    if policy == "provenance":
        if all(row.head in missing for row in inventory):
            return "stop", None
        # A bounded current-scope existence lookup can screen a repeated head.
        if (work >= P["probe_cost"] + P["check_cost"] and first.head not in probed
                and sum(row.head == first.head for row in inventory) > 1
                and "." in first.head):
            return "probe", first.head
    return "check", first


def run(case: Case, ordered: tuple[Candidate, ...], initial: Diagnostic,
        interrupted: frozenset[str], policy: str) -> tuple[float, int, list]:
    receipts = {receipt.candidate: receipt for receipt in case.receipts}
    absent = frozenset(row.diagnostic.head for row in case.receipts
                       if row.diagnostic.kind == "unknown_name")
    work, checks = P["work_budget"], P["check_budget"]
    probed = frozenset()
    observed = (initial,)
    trace = []
    inventory = ordered
    while True:
        action, subject = choose(inventory, observed, policy, case.scope, work, checks, probed)
        if action == "stop":
            trace.append({"action": "stop", "work_left": work, "checks_left": checks})
            return 0.0, P["work_budget"] + 1, trace
        if action == "probe":
            work -= P["probe_cost"]
            probed = probed | {subject}
            kind = "unknown_name" if subject in absent else "name_present"
            observed += (Diagnostic(kind, subject, case.scope),)
            trace.append({"action": "probe", "head": subject, "result": kind,
                          "work_left": work, "checks_left": checks})
            continue
        work -= P["check_cost"]
        checks -= 1
        inventory = tuple(candidate for candidate in inventory if candidate != subject)
        receipt = receipts[subject.name]
        if subject.name in interrupted:
            kind = "timeout"
            verified = False
        else:
            verified = accepted(subject, receipt, case.scope)
            kind = "accepted" if verified else receipt.diagnostic.kind
            if kind == "accepted" and not verified:
                raise ArithmeticError("An unbound acceptance was presented")
            observed += (receipt.diagnostic,)
        trace.append({"action": "check", "candidate": subject.name, "result": kind,
                      "work_left": work, "checks_left": checks})
        if verified:
            return 1.0, P["work_budget"] - work, trace


def world(seed: int, scenario: str) -> dict:
    if scenario not in (SPEC["development"], SPEC["heldout"]):
        raise ValueError(f"Unknown scenario: {scenario}")
    heldout = scenario == SPEC["heldout"]
    module = "RepairB" if heldout else "RepairA"
    cases = tuple(case for case in audit_packet() if case.module == module)
    case = rng(seed, "case").choice(cases)
    receipts = dict(zip((candidate.name for candidate in case.inventory), case.receipts, strict=True))
    valid = tuple(candidate for candidate in case.inventory
                  if accepted(candidate, receipts[candidate.name], case.scope))
    capacity = rng(seed, "menu-coverage").randrange(3) if heldout else 1
    inventory = [candidate for candidate in case.inventory
                 if candidate not in valid or candidate in valid[:capacity]]
    rng(seed, "retrieval-order").shuffle(inventory)
    ordered = tuple(inventory)
    initial = case.initial
    if (heldout and case.stale is not None
            and rng(seed, "cache-age").random() < P["heldout_stale_probability"]):
        initial = case.stale
    interrupted = frozenset(candidate.name for candidate in ordered
                            if heldout and rng(seed, "interruption", candidate.name).random()
                            < P["heldout_interrupt_probability"])
    # Mask authored names before dispatch, preserving the candidate–receipt bijection.
    aliases = {c.name: f"t{rng(seed, 'alias', c.name).getrandbits(64):016x}"
               for c in case.inventory}
    if len(set(aliases.values())) != len(aliases):
        raise ArithmeticError("duplicate candidate tokens")
    def masked(c):
        return replace(c, name=aliases[c.name])
    case = replace(case, inventory=tuple(map(masked, case.inventory)),
                   receipts=tuple(replace(r, candidate=aliases[r.candidate]) for r in case.receipts))
    valid = tuple(map(masked, valid))
    ordered = tuple(map(masked, ordered))
    interrupted = frozenset(aliases[k] for k in interrupted)
    rows = {policy: run(case, ordered, initial, interrupted, policy) for policy in POLICIES}
    return {"scores": {key: row[0] for key, row in rows.items()},
            "recovery": {key: row[1] for key, row in rows.items()},
            "public": {"case": case.name, "scope": case.scope,
                       "initial": {"kind": initial.kind, "head": initial.head, "scope": initial.scope},
                       "order": [{"name": c.name, "head": c.head} for c in ordered],
                       "policies": {key: row[2] for key, row in rows.items()}},
            "truth": {"valid": [candidate.name for candidate in ordered if candidate in valid],
                      "interrupted": sorted(interrupted)}}


def microcase() -> dict[str, int]:
    first = Candidate("A", "Old.available", "a")
    second = Candidate("B", "New.repair", "b")
    stale = Diagnostic("unknown_name", first.head, "previous")
    current = Diagnostic("unknown_name", first.head, "current")
    def selected(observation: Diagnostic, policy: str) -> str:
        _, candidate = choose((first, second), (observation,), policy, "current", 4, 2, frozenset())
        return candidate.name
    forged = Receipt(first.name, first.term_digest, "previous", "accepted", (), stale)
    return {"stale_filtered_preserves_first": int(selected(stale, "provenance") == first.name),
            "stale_unfiltered_demotes_first": int(selected(stale, "diagnostic") != first.name),
            "fresh_demotes_first": int(selected(current, "provenance") != first.name),
            "foreign_receipt_accepted": int(accepted(first, forged, "current"))}
