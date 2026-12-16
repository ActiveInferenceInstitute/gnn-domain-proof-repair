"""Match bounded proof-repair policies on verified, digest-pinned fixtures."""

import json
import random
from collections import Counter
from dataclasses import asdict, fields
from hashlib import sha256
from pathlib import Path
from time import monotonic
from typing import Any

from .policy import BEAM_WIDTH, POLICIES, Observation, Suggestion, View, choose
from .verify import Result, check, command

ROOT = Path(__file__).resolve().parents[2]
CLASSES = ("name", "type", "order")
MODULES = ("RepairA", "RepairB")
# Reviewed and versioned independently of the caller-selected configuration.
PROBLEMS_SHA256 = "5ec79a1fdce6ab7c67d5cc03f8dbda9fec472c98232ddff35c3f3bba27540845"
MODULE_SHA256 = {
    "RepairA": "d0daf370b865c5e19d8b5756b0cbc1136b6a2b6a3ce50598e3c280c5fc24aac1",
    "RepairB": "b284d2d5e9e0b3b9dbdcb5f51325a27fbc8137769898dba857dd220c216990ea",
}
DIAGNOSTICS = (
    "unknown_name", "type_mismatch", "other_error", "forbidden_term",
    "forbidden_axiom", "missing_axiom_audit", "accepted", "timeout",
)
BINDING = {
    "axes": {"failure": list(CLASSES), "module": list(MODULES), "observation": list(DIAGNOSTICS)},
    "state_transition": "fixed failure and module throughout each episode",
    "prior": [1 / 3] * len(CLASSES),
    "clock": "one charged check per candidate dispatch, independent episode wall budget in milliseconds",
    "budget_axis": list(range(9)),
    "view": [field.name for field in fields(View)],
    "actions": ["check_candidate", "stop"],
    "policies": list(POLICIES),
    "beam_width": BEAM_WIDTH,
}


def encode(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode()


def fingerprint(raw: bytes) -> str:
    return sha256(raw).hexdigest()


def _read_pinned(path: Path, digest: str) -> bytes:
    raw = path.read_bytes()
    if fingerprint(raw) != digest:
        raise ValueError(f"Digest mismatch: {path.name}")
    return raw


def load(config_path: Path) -> tuple[dict, str, list[dict], dict[str, str], str]:
    raw = config_path.read_bytes()
    cfg = json.loads(raw)
    root = config_path.parent
    if cfg["schema"] != "gnn-proof-repair/experiment-v1" or cfg["check_budget"] != 8:
        raise ValueError("Expected v1 configuration and eight checks per policy")
    if not 0 < cfg["call_timeout_ms"] <= cfg["wall_ms"]:
        raise ValueError("Invalid wall budget")
    if (
        cfg["lean_toolchain"] != (ROOT / "lean-toolchain").read_text().strip()
        or cfg["lean_revision"] != "611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9"
        or cfg["mathlib_revision"] != "fc4f59e577feb1a4956671bc04ac18aaaf8cd842"
        or cfg["allowed_axioms"] != []
    ):
        raise ValueError("Compiler, library revision or empty axiom policy differs from v1")
    if set(cfg["module_sha256"]) != set(MODULES):
        raise ValueError("Unexpected fixture modules")
    if cfg["problems_sha256"] != PROBLEMS_SHA256 or cfg["module_sha256"] != MODULE_SHA256:
        raise ValueError("Unreviewed v1 theorem inventory or module digest")
    problems = json.loads(_read_pinned(root / "problems.json", cfg["problems_sha256"]))
    expected = Counter((module, kind) for module in MODULES for kind in CLASSES)
    if Counter((p["module"], p["failure"]) for p in problems) != expected:
        raise ValueError("Expected every failure in both modules")
    if len({p["id"] for p in problems}) != len(problems):
        raise ValueError("Duplicate problem ID")
    for problem in problems:
        ids = [candidate["id"] for candidate in problem["candidates"]]
        if len(ids) != len(set(ids)) or not ids:
            raise ValueError("Candidate IDs must be nonempty and unique")
    modules = {
        module: _read_pinned(root / f"{module}.lean", cfg["module_sha256"][module]).decode()
        for module in MODULES
    }
    binding = json.loads((ROOT / "models" / "proof-repair.binding.json").read_bytes())
    source = _read_pinned(ROOT / "models" / "proof-repair.gnn.md", binding["source_sha256"])
    if binding["runtime"] != BINDING:
        raise ValueError("GNN runtime axes, actions, prior, or clock differ from the binding")
    return cfg, fingerprint(raw), problems, modules, fingerprint(source)


def _public_view(view: View) -> dict:
    record = asdict(view)
    record.pop("elapsed_wall_ms")
    for field in ("candidates", "observations", "tried"):
        record[field] = list(record[field])
    return record


def _result(result: Result) -> dict:
    record = asdict(result)
    record.pop("wall_ms")
    record["axioms"] = list(result.axioms)
    return record


def _try(
    cmd: tuple[str, ...], cfg: dict, module: str, target: str, term: str, deadline: float,
) -> Result:
    remaining = (deadline - monotonic()) * 1000
    return check(
        cmd, module, target, term, term.split()[0], frozenset(cfg["allowed_axioms"]),
        min(remaining, cfg["call_timeout_ms"]),
    )


def _episode(
    cmd: tuple[str, ...], cfg: dict, modules: dict[str, str], problem: dict,
    starting: Result, policy: str,
) -> tuple[dict, dict, dict]:
    candidates = problem["candidates"]
    options = tuple(Suggestion(c["id"], c["term"].split()[0], c["signature"]) for c in candidates)
    terms = {c["id"]: c["term"] for c in candidates}
    observations = [Observation(starting.diagnostic, starting.dependency)]
    events = []
    audits = []
    measured = []
    pre_action_wall = []
    tried = []
    start = monotonic()
    deadline = start + cfg["wall_ms"] / 1000
    for index in range(cfg["check_budget"]):
        view = View(problem["target"], options, tuple(observations), tuple(tried),
                    index, cfg["check_budget"] - index, (monotonic() - start) * 1000)
        pre_action_wall.append(view.elapsed_wall_ms)
        candidate = choose(policy, view)
        action = {"kind": "check_candidate", "candidate": candidate}
        if candidate is None:
            events.append({
                "pre_action": _public_view(view), "action": {"kind": "stop"}, "calls_charged": 0,
            })
            terminal = "candidates_exhausted"
            break
        if monotonic() >= deadline:
            events.append({
                "pre_action": _public_view(view),
                "action": {"kind": "stop"}, "calls_charged": 0,
            })
            terminal = "timeout"
            break
        result = _try(cmd, cfg, modules[problem["module"]], problem["target"],
                      terms[candidate], deadline)
        events.append({
            "pre_action": _public_view(view), "action": action, "calls_charged": 1,
            "observation": asdict(Observation(result.diagnostic, result.dependency)),
        })
        audits.append({"candidate": candidate, "term": terms[candidate], **_result(result)})
        measured.append(result.wall_ms)
        tried.append(candidate)
        observations.append(Observation(result.diagnostic, result.dependency))
        if result.state in {"accepted", "timeout"}:
            terminal = result.state
            break
    else:
        terminal = "budget_exhausted"
    identity = {"problem": problem["id"], "module": problem["module"], "policy": policy}
    return (
        identity | {"events": events, "terminal": terminal},
        identity | {"attempts": audits, "terminal": terminal},
        identity | {"pre_action_wall_ms": pre_action_wall, "call_wall_ms": measured},
    )


def simulate(config_path: Path, seed: int, execution: dict | None = None) -> tuple[dict, dict]:
    cfg, config_hash, problems, modules, model_hash = load(config_path)
    cmd = command(cfg["lean_toolchain"], cfg["lean_revision"])
    random.Random(seed).shuffle(problems)

    # Verify all originals before compiling any controlled failure.
    original_checks = {}
    for problem in problems:
        args = (cmd, cfg, modules[problem["module"]], problem["target"])
        original = _try(*args, problem["original"], monotonic() + cfg["call_timeout_ms"] / 1000)
        if original.state != "accepted":
            raise ValueError(f"Original failed validation for {problem['id']}: {original}")
        original_checks[problem["id"]] = _result(original)

    controls = {}
    starting = {}
    for problem in problems:
        args = (cmd, cfg, modules[problem["module"]], problem["target"])
        broken = _try(*args, problem["broken"], monotonic() + cfg["call_timeout_ms"] / 1000)
        expected = "unknown_name" if problem["failure"] == "name" else "type_mismatch"
        if broken.state != "rejected" or broken.diagnostic != expected:
            raise ValueError(
                f"Starting failure differs from pin for {problem['id']}: {broken}",
            )
        controls[problem["id"]] = {
            "failure": problem["failure"], "original_term": problem["original"],
            "original_check": original_checks[problem["id"]], "broken_term": problem["broken"],
            "broken_check": _result(broken), "target_sha256": fingerprint(problem["target"].encode()),
        }
        starting[problem["id"]] = broken

    episodes = []
    audits = []
    timings = []
    for problem in problems:
        for policy in POLICIES:
            public, private, measured = _episode(
                cmd, cfg, modules, problem, starting[problem["id"]], policy,
            )
            episodes.append(public)
            audits.append(private)
            timings.append(measured)
    public = {
        "schema": "gnn-proof-repair/public-v1", "seed": seed, "config_sha256": config_hash,
        "model_sha256": model_hash, "cost_unit": "checking_calls", "wall_unit": "milliseconds",
        "budgets": {key: cfg[key] for key in ("check_budget", "wall_ms", "call_timeout_ms")},
        "lean_revision": cfg["lean_revision"], "mathlib_revision": cfg["mathlib_revision"],
        "episodes": episodes,
    }
    evaluator = {
        "schema": "gnn-proof-repair/evaluator-v1", "public_sha256": fingerprint(encode(public)),
        "controls": controls, "episodes": audits,
    }
    public["execution"] = (execution or {}) | {"timings": timings}
    return public, evaluator
