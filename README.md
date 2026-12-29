# Stale diagnostics and dependency-aware maintenance of Lean proofs

[Read the paper](paper/gnn-domain-proof-repair.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Contribute](docs/HANDOFF.md) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-domain-proof-repair/tree/main)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25580379](https://doi.org/10.5281/zenodo.25580379) · [Concept DOI 10.5281/zenodo.25247850](https://doi.org/10.5281/zenodo.25247850) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-proof-repair/tree/v2026.12.23) · [Zenodo record 25580379](https://zenodo.org/records/25580379) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.lean-proof-maintenance-diagnostics) · [Exploratory analysis](exploratory/) · [Offline HTML](paper/gnn-domain-proof-repair.html)

For software citations, use the [GNN release index](https://github.com/ActiveInferenceInstitute/.github/blob/main/standards/gnn-releases.md) and the [core archive](https://doi.org/10.5281/zenodo.25306355). For an exact replay, follow the original engine revisions recorded with each result. The calendar date groups releases and does not override those pins.

## Stale probes and repair abstention

How do scope checks and abstention affect repair when a cached diagnostic is stale?

Match diagnostic scope before exclusion, run bounded fresh existence probes, and stop if every head is excluded. The score measures net audited repair units per task. Higher raw scores are better.

[Design](studies/primary/discussion.md) · [GNN model](studies/primary/model.gnn.md) · [Sequential operators](studies/primary/sequential.py) · [Frozen operators](studies/primary/operators.py) · [Settings](settings/primary.json) · [Earlier results](evidence/primary.json) · [Validation results](evidence/validation-primary.json)

For new policy work, run the [sequential trace](examples/README.md) with `python3.15 examples/trace.py primary`. It starts with a scoped diagnostic and candidate metadata, then charges for each probe or check before releasing its result. Each arm has its own input digest.

The frozen replay supplies the results of every possible probe and check in the initial observation. The original policies restrict which fields they use, but the shared input digest covers the whole packet. Keep the original commands for reproducing the archived results.

## Transitive proof maintenance

Does following declared dependencies reduce invalid cached proofs after revisions?

Propagate changed imports across the visible dependency graph before scheduling checks. The score measures recheck charge plus invalidity penalty per proof. Lower raw scores are better.

[Design](studies/second/discussion.md) · [GNN model](studies/second/model.gnn.md) · [Operators](studies/second/operators.py) · [Settings](settings/second.json) · [Earlier results](evidence/second.json) · [Validation results](evidence/validation-second.json)

Both studies use paired synthetic worlds. Keep their units separate. The evaluator can use hidden states when scoring choices. A tied score can arise even when the actions differ.

[Research context](studies/synthesis.md) · [Formal assumptions](formal/README.md) · [Shared methods](https://github.com/ActiveInferenceInstitute/gnn-research) · [Independent checks](https://github.com/ActiveInferenceInstitute/gnn-benchmarks)

## Run the offline checks

Use Python 3.14 or 3.15, Git and a POSIX shell. Run the commands from the repository root. Only execute trusted local study components. Install Elan and the [pinned Lean toolchain](lean-toolchain) before disconnecting. The proof fixtures use the real Lean kernel.

```sh
export PYTHON=python3.15
sh run.sh quick
sh run.sh check
PYTHON=python3.14 sh run.sh check
```

## Compare the same sample across engines

Choose `primary` or `second` and specify the sample explicitly. The `historical` ledgers contain the original study runs. The `validation` ledgers use an independent generator and evaluator. The `registered` sample belongs to the subsequent public protocol. Run its full verification after the corresponding draw and evidence have been committed.

```sh
PYTHON=python3.15 sh run.sh round verify --all
sh run.sh inference primary --sample registered --backend reference
sh run.sh inference second --sample validation --backend reference
sh run.sh inference primary --sample historical --backend reference
```

For the optional native checks, keep the same study and sample. Use a configured CPU JAX environment with 64-bit precision. RxInfer requires Julia and its pinned project dependencies. Install them before an offline run.

```sh
PYTHON=/path/to/jax/bin/python sh run.sh inference primary --sample registered --backend jax
PYTHON=python3.15 sh run.sh inference primary --sample registered --backend rxinfer
```

Compare only estimates that share the same labels, observation rules and prior. The two settings within a sample reuse worlds. Compute the change within each matched world before estimating its uncertainty. These simulations require separate empirical validation.

## Replay the earlier studies

```sh
sh run.sh study plan second
sh run.sh study verify primary
sh run.sh validate --all --quick
sh run.sh full
python3.15 examples/trace.py second
```

The earlier paired studies each use 64 development worlds and 128 worlds in each of two evaluation settings. The [validation summary](evidence/validation-summary.json) covers 512 fresh labels per study under each setting. Preserve the old ledgers when comparing new implementations.

## Earlier controls and reproduction notes

[Study protocol](docs/generative.md) · [Shared methodology](vendor/gnn_research/METHODS.md) · [Claims](docs/claims.md) · [Build the paper](docs/manuscript/README.md) · [License](LICENSE)

The original controls retain their historical model names and file identifiers. The new study protocols use separate records. The [developer guide](docs/README.md) covers the original fixtures.

**Which check rescues a broken proof?**

Six frozen Lean theorems isolate the value of a named dependency failure. Run `python3 scripts/model_study.py` to [compare every retrieval order](evidence/model-study.json) with and without the initial compiler message. The [methods](docs/methods.md) distinguish kernel checks from this replay.

[Contribute](docs/HANDOFF.md) · [GNN model](models/reference.gnn.md) · [Source binding](.github/GNN.md) · [Developer guide](docs/README.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

### Run the synthetic control

```sh
sh run.sh
python3 reference.py
```

Use Python 3.14 or newer. No dependencies or setup credentials are needed. The reference checks the GNN digest against the stored parser record and emits one `gnn-research/reference-v1` JSON object. Inspect [the expected output](tests/expected.json).

A one-step decision after a favorable observation. Compare a possibly copied report, a fresh report and stopping. Each net value equals expected information gain in nats minus the declared cost. Check the entropy difference against expected posterior KL divergence. All three projects in this group share one decision rule.

### Research boundary

Create paired before-and-after fixtures with no placeholders or new axioms. Test whether shared retrieval ancestry changes probe choice. A posterior about usefulness never establishes validity. The current numbers are hypothetical inputs. No domain benchmark or empirical result is claimed.

[Agent instructions](AGENTS.md) · [Citation](CITATION.cff) · [License](LICENSE)

### Run the Lean repair pilot

Install Lean 4.36.0 through Elan before running locally. The command uses Lean's core prelude only and runs offline.

```sh
sh run.sh
python3 experiment.py --config fixtures/small.json --seed 17 --output output/run-17.json
python3 tests/score_domain.py output/run-17.json output/run-17.evaluator.json
python3 scripts/paper_data.py
```

The experiment checks six frozen theorems with two matched policies and writes separate public and evaluator traces. The seed changes the shared problem order. See the [methods](docs/methods.md), [domain GNN specification](models/proof-repair.gnn.md), and [audited pilot record](evidence/pilot.json). These are constructed cases in a fixed Lean version.

### Follow-up analysis

How does the paired repair advantage depend on the checker call ceiling?

The largest diagnostic gain is 2 repairs over retrieval at ceilings 1, 2, and diagnostic scheduling saves 4 checks at the full ceiling. This truncates constructed traces with fixed candidates, unchanged dispatch order, and unchanged wall limits.

Regenerate just this [analysis](evidence/robustness.json) with `sh run.sh robustness`. The [calculation](scripts/robustness.py) and [tests](tests/test_robustness.py) accompany the results. Run `sh run.sh evidence` for both the original pilot and the follow-up. Use `git diff --exit-code -- evidence` to check the regenerated records.

Reproduce the model comparison with `sh run.sh model`. Use `sh run.sh robustness` for sensitivity analysis. The [extension](evidence/extension.json), [integration checks](evidence/integration.json) and [assumption checks](evidence/domain-check.json) record different parts of the audit. Read the [public baseline and citation notes](docs/release.md) before interpreting them.
