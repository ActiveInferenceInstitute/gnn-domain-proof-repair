# Methods for the constructed Lean pilot

Each theorem belongs to one of two fixture modules. Each module contributes one case of an absent name, an application whose result type differs from the goal, and a reversed argument order. The originals pass and the mutations fail in the same pinned core environment. Each policy faces the same goals, ordered candidate inventories and initial normalized diagnostic. An episode starts with eight candidate checks, a 120,000 ms deadline and a per-check cap of 15,000 ms. The initial diagnostic is generated before the episode, at no charge to either policy. No installation, network access, Mathlib import or cache reuse across harnesses occurs during the run.

## Trusted inputs

The reviewed implementation pins the v1 inventory of goals, original proof terms, candidates and both modules independently of the user-selected configuration. Editing a goal and updating its configuration hash still fails. An intentional new benchmark requires a separately reviewed version. The local package includes the evaluator fixtures for reproducibility. The policy receives only its immutable view. Anyone with access to the entire repository can see the answer key, so a blind competition would require a separate evaluator.

The [pilot entry point](../experiment.py) requires the JSON integer `8` for `check_budget`. It rejects `8.0` and `8e0` before any compiler lookup. The [API guide](api/index.md) shows how to inspect the same fixture without running Lean. The [registered loader](../src/gnn_proof_repair/domain.py) retains its historical numeric comparison. Both [primary](../studies/primary/protocol.json) and [second](../studies/second/protocol.json) pin that code.

## Event and verification order

1. Validate file digests and the pinned Lean executable. Shuffle the fixed problems using the supplied seed.
2. Check all original proof expressions. Compile each broken expression and verify the expected initial diagnostic before starting any episode.
3. Record the public view for the next decision. The immutable view contains the fixed goal, candidate IDs, labels for their leading dependencies, signature summaries, prior diagnoses, tried candidates, elapsed checks, checks remaining and elapsed wall time. Wall readings appear at aligned indices under execution metadata on disk.
4. Choose a candidate using the ordered inventory. The retrieval policy takes the first untried item. The diagnostic policy assigns penalty one to items whose leading dependency has an observed unknown-name diagnostic and zero to all others, then takes the first of its two highest-ranked items. When unknown-name data are incomplete, candidates retain their retrieval ordering. The two-entry frontier yields the same decisions as taking the head of the stable reranking without a width bound.
5. If a check can start, charge one call and dispatch the private expression into a new harness containing a pinned theorem header and module source. The checker accepts only a restricted expression slot. Lean must elaborate successfully and the kernel audit must show no transitive axioms. A missing audit, a parser failure, an explicit placeholder or an axiom dependency rejects the expression. A wall exceedance is a timeout.
6. Append the public diagnostic and the separate evaluator audit. End on acceptance, timeout or exhaustion. The wall budget is an execution constraint. Measured wall times do not rank candidates. Ordering relies on retrieval rank for ties, and uniform wall changes leave candidate ranking unchanged.

An unknown-name diagnostic is specific to a missing identifier in this fixed module. Rechecking two applications of the same absent identifier produces no new information about its availability. A type mismatch is kept as an observation and does not establish that the dependency is absent. These are deliberately conservative interpretations of messages, with unknown residual errors mapped to a generic class. Goals and signatures are display summaries in v1. The policy's only diagnostic update uses the missing identifier.

Elapsed call cost is the sum of charged checks. Success is one if the episode ends in a kernel-accepted, axiom-free target and zero otherwise. Cost to success uses accepted episodes only. The score retains each failure or censored timeout. Distinct cases are the units of this constructed pilot. The two policy runs are matched within each case.

The evidence script recomputes all plots from a fresh execution, then validates and scores the traces with an implementation that imports no simulator or policy code. Replay equivalence applies after dropping public execution metadata if the same checks fit within the walls. It also applies to the evaluator trace and score in this situation. Wall-time censoring can change outcomes under machine load. The public trace is bound to its evaluator by SHA-256 over stable JSON, and the scorer checks pinned goal hashes, alignment, accounting and acceptance. A trace hash provides integrity within the generated pair. The independent scorer consumes audits and does not re-execute Lean on its own.

## Scope

The two modules are small, lexical dependency labels name the leading constants, and successful candidates are supplied in advance. The experiment tests a particular check-scheduling decision under known aliasing. Equal call budgets do not imply equal wall-time use. The checked project effects are limited to core Lean proofs with empty axiom allowlists. The Mathlib revision is recorded for later experiments. There is no evidence here on historical migration, general tactic generation, statistical significance or policy transfer.

## Independent GNN reader check

For the source check, set `GNN` to the standalone Generalized Notation Notation checkout at `574a43ed25670d52e1e6c0a8418ab25cb2f47041`. Run `python3 -I bind.py "$GNN"` for the original v1 control and `python3 -I scripts/verify_model.py "$GNN"` for the new domain declaration. Each command authenticates the parser files against the repository pin before loading them. The domain record in `models/domain-reader.json` captures source digest, declared axes, parameter names and connection count. Parsing establishes the declared graph structure. Tests and independent calculations separately exercise the executable semantics.

## What a second observation can change

The generic [binary control](../models/reference.gnn.md) asks whether an extra, possibly copied report reduces uncertainty about a lemma enough to pay its cost in nats. The [domain model](../models/proof-repair.gnn.md) observes a named compiler failure and spends indivisible checks. In a frozen namespace the same absent name blocks both applications. A type mismatch need not block another application of the same name. Neither a generic posterior nor a synthetic copy probability enters the scheduler.

Run `python3 scripts/model_study.py` for the exhaustive order check. Every retrieval run must have accepted on its final candidate, otherwise the table of potential outcomes is incomplete and the replay refuses it. The script changes only the public ordering and the availability of the first diagnostic, using the same policy function for both diagnostic arms. Each theorem receives equal weight, even when its candidate count differs. The resulting [record](../evidence/model-study.json) lists calls for each order and the evaluator's accepted ID. Compiler time is excluded from this replay.

## Optional sensing and the domain experiment

The state denotes whether one candidate lemma suffices. Shared retrieval evidence may repeat. The domain experiment instead charges calls to an actual kernel and observes specific failure classes. The first opportunity uses the repeat channel conditional on the original positive signal. The last uses the fresh channel. The state persists. An unavailable report is observed, whereas skipping yields no signal.

[The model](../models/acquisition.gnn.md) extends the [frozen control](../models/reference.gnn.md). Its reader receipt records the graph variables and edges. [The executable solver](../scripts/acquisition.py) evaluates all 10 deterministic policies, including schedules that ignore the first outcome. It checks the optimum against a separate recursion. The input prior and observation parameters come from the source-bound reference record. Each loss combines terminal log loss and read fees in nats. A positive saving measures the value of waiting for information before committing to a second purchase.

| Multiplier | Early fee | Late fee | Fixed loss | Conditional loss | Saving |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.0000 | 0.0000 | 0.245698 | 0.245698 | 0.000000 |
| 0.5 | 0.0070 | 0.0260 | 0.275826 | 0.275826 | 0.000000 |
| 1 | 0.0140 | 0.0520 | 0.301826 | 0.301826 | 0.000000 |
| 2 | 0.0280 | 0.1040 | 0.353826 | 0.353826 | 0.000000 |
| 4 | 0.0560 | 0.2080 | 0.457826 | 0.457826 | 0.000000 |
| 8 | 0.1120 | 0.4160 | 0.665826 | 0.665826 | 0.000000 |

At the base fees the best fixed schedule scored 0.301826 nats and the conditional rule scored 0.301826 nats. No grid point gave a measurable reduction from conditioning the last purchase on the first outcome. The [branch probabilities and latent-path scores](../evidence/acquisition.json) are reproducible with `python3 scripts/acquisition.py`. Check the regression against the v1 likelihoods in [the reduction test](../tests/test_acquisition.py). The model comparison uses exact enumeration, so the fee grid has no sampling error. Its conclusions depend on the stated channels and prices.
