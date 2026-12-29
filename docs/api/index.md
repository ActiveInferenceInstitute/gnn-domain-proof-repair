# Proof repair API

Use these entry points from the repository root on Python 3.14 or 3.15. They cover the six-theorem Lean pilot described in the [methods](../methods.md). The [paired studies](../../studies/synthesis.md) have their own protocols and scores.

## Inspect the fixture without Lean

[`experiment.load(config_path: Path)`](../../experiment.py) returns `(config, config_sha256, problems, modules, model_sha256)`. The configuration is a dictionary. The two digests cover the original configuration bytes and the GNN model source respectively. The problem list includes proof terms for the evaluator. The module dictionary maps names to Lean source text. Keep both out of policy inputs.

The pilot requires the JSON integer `8` for `check_budget`. Values such as `8.0`, `8e0` and `"8"` raise `ValueError` before any compiler lookup. The CLI and `experiment.simulate` enforce the same rule. The [registered implementation](../../src/gnn_proof_repair/domain.py) remains frozen. Its lower-level `gnn_proof_repair.domain.load` compares the budget numerically and accepts `8.0`. Calling `domain.simulate` directly with a float can fail later when it tries to iterate over the budget.

Run this standard-library example with the checked-in [small configuration](../../fixtures/small.json).

```python
from pathlib import Path

from experiment import load

config, _, problems, modules, _ = load(Path("fixtures/small.json"))
assert set(modules) == {"RepairA", "RepairB"}
assert len(problems) == 6 and {(p["module"], p["failure"]) for p in problems} == {
    (module, failure) for module in modules for failure in ("name", "type", "order")
}
print(f"{len(problems)} problems, {config['check_budget']} checks per episode")
```

The output is `6 problems, 8 checks per episode`. It describes the inventory and budget. No proof has run.

The v1 loader checks the schema, `0 < call_timeout_ms <= wall_ms`, declared toolchain and revision pins, and an empty axiom allowlist. Put `problems.json`, `RepairA.lean` and `RepairB.lean` beside the configuration. Their digests are pinned independently. Each module has one problem per failure class, problem IDs are unique, and every problem has a nonempty list of candidates with distinct IDs.

The loader checks the GNN source digest against the [local binding](../../models/proof-repair.binding.json) and compares its runtime metadata with `domain.BINDING`. It does not run an independent GNN reader or verify a Lean installation.

## Run and observe the pilot

[`experiment.simulate(config_path: Path, seed: int, execution: dict | None = None)`](../../experiment.py) returns two dictionaries, `(public, evaluator)`. The [checker](../../src/gnn_proof_repair/verify.py) uses Elan to find the installed toolchain and checks the Lean version and commit. It checks restricted expressions in temporary theorem harnesses. Acceptance requires successful Lean checking and a transitive audit with no axiom dependencies. The pilot records a Mathlib revision without importing Mathlib.

The seed shuffles the problem order. Both policies start with the same case and diagnostic. The simulator checks originals and broken controls before the episodes, at no cost to either policy. Each episode has up to eight charged checks. The small fixture allows 120,000 ms per episode. Each call gets at most 15,000 ms or the remaining time, whichever is smaller. A dispatched timeout costs one check. Stopping before dispatch costs zero. Terminal outcomes are `accepted`, `timeout`, `candidates_exhausted` and `budget_exhausted`.

[`gnn_proof_repair.policy.choose(policy: str, view: View)`](../../src/gnn_proof_repair/policy.py) returns an untried candidate ID or `None` when no calls or candidates remain. Use `PYTHONPATH=src` to import this module directly. The immutable view contains the goal, ordered candidate IDs with leading dependencies and signatures, previous observations, tried IDs, calls used and left, and elapsed wall time. The `retrieval` policy takes the first untried item. The `diagnostic` policy moves dependencies observed as `unknown_name` behind the others, keeps retrieval order within ties and takes the first of the top two. Type mismatches and elapsed time do not change this ranking.

The `public-v1` trace records pre-action views, actions, charged calls, observations and outcomes. Wall readings are stored separately under `public["execution"]["timings"]`. Generated timings replace any caller-supplied `timings` value. Other execution metadata survives. The `evaluator-v1` trace contains controls, attempted terms and check audits. Anyone with checkout access can inspect these fixtures.

## Score the matching traces

[`score(public: dict, evaluator: dict)`](../../tests/score_domain.py) returns a `gnn-proof-repair/score-v1` dictionary. Its `episodes` list is sorted by problem and policy. Each row records the problem, module, policy, failure class, terminal outcome and charged checks. The `policy` totals include `episodes`, `accepted`, `checks`, `checks_to_accept` and `outcomes`. Failures and timeouts count toward total checks. Only accepted episodes contribute to `checks_to_accept`.

The scorer compares the recorded budget numerically, so a matching trace pair can still carry `8.0`. Use `experiment.load` for strict configuration validation. The scorer excludes `execution` from the public digest. It checks trace alignment, goal hashes against the supplied controls, call accounting and recorded axiom-free acceptance. It neither verifies wall measurements nor runs Lean. The digest links the submitted pair and cannot establish that a kernel ran independently.
