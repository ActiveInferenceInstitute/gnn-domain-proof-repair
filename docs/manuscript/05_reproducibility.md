# Reproducibility, provenance, and disclosure

## Environment and commands

All commands run offline from the repository root with Python 3.14 or 3.15, Git, and a POSIX shell. The proof fixtures execute the real Lean kernel, so the pinned Lean 4.36.0 toolchain must be installed through Elan before running the audit. Run `PYTHON=python3.15 sh run.sh check` and `PYTHON=python3.14 sh run.sh check` to execute the full unit-test suite and the reference check. Run `sh run.sh quick` for receipt integrity and two world replays, and run `sh run.sh evidence` to regenerate the pinned Lean fixture audit and supporting controls, run the test suite and reference check, and confirm that no tracked evidence file changes.

The manuscript build requires the pinned rendering tree documented in the [manuscript build instructions](https://github.com/ActiveInferenceInstitute/gnn-domain-proof-repair/blob/main/docs/manuscript/README.md):

```sh
export TEMPLATE_ROOT="/absolute/path/to/dedicated/template"
test "$(git -C "$TEMPLATE_ROOT" rev-parse 'HEAD^{tree}')" = "30248e8722ff73227b3c090829a57e913ef517f6"
export PYTHON=python3.15
sh run.sh paper
```

The build verifies the committed evidence, regenerates figures and registry entries with the renderer environment, checks display-equation numbering, composes the PDF and web HTML through the pinned Template, validates the outputs, and produces the script-free offline edition with `scripts/offline.py`. The tracked artefacts are `paper/gnn-domain-proof-repair.pdf`, `paper/gnn-domain-proof-repair.html`, and `paper/receipt.json`; the receipt records the manuscript source digest, formal-block numbering, equation numbering, figure count, PDF page count, and input digests. The offline audit checks that PDF, web HTML, and offline HTML agree on display-equation order and formal-block numbers and that no unresolved reference remains.

## Evidence map

Table [-@tbl:evidence-map] maps the main evidence files to their contents and reproduction entry points.

| Evidence | Contents | Regeneration or verification |
|:--|:--|:--|
| `evidence/pilot.json` | Six-target Lean fixture audit, per-class calls, budget coverage, repeated absent-dependency counts, and plate data. | `sh run.sh evidence` (`scripts/paper_data.py`); `sh run.sh quick`. |
| `evidence/robustness.json` | Paired repair frontier and check totals over call ceilings 1–8. | `sh run.sh robustness`; also run by `sh run.sh evidence`. |
| `evidence/model-study.json` | Exhaustive 20-order rank and information control for the six targets. | `python3 scripts/model_study.py` (imported by `sh run.sh evidence`). |
| `evidence/extension.json` | Fresh candidate audits and four-stream diagnostic ablation over 20 orders. | `python3 scripts/extension.py` (`sh run.sh evidence`). |
| `evidence/domain-check.json` | Stale-namespace intervention over 12 retrieval orders and three call budgets. | `python3 scripts/domain_check.py` (`sh run.sh evidence`). |
| `evidence/acquisition.json` | Exact enumeration of the auxiliary binary sensing model over fee multipliers and 10 plans. | `python3 scripts/acquisition.py` (`sh run.sh evidence`). |
| `evidence/report-market.json` | Priced-report and decoder comparison in nats with negative controls. | `python3 -I -S scripts/report_market.py` (`sh run.sh evidence`). |
| `evidence/generative.json`, `evidence/trials.jsonl`, `evidence/evaluator.jsonl` | Development (64 worlds) and held-out (128 worlds) generative study with separate public and evaluator ledgers. | `sh run.sh simulate` verifies; `sh run.sh simulate --record` writes after review. |
| `evidence/primary.json`, `evidence/second.json` | Original public paired studies: 64 development and 128 mechanism/stress worlds. | `sh run.sh full` replays the controls and both studies. |
| `evidence/public-primary.json`, `evidence/public-second.json`, `evidence/public-summary.json` | Preregistered 512-label replication and single-factor restoration for both studies. | `sh run.sh round verify --all`. |
| `evidence/validation-primary.json`, `evidence/validation-second.json`, `evidence/validation-summary.json` | Independent 512-pair generator, policy reference, and evaluator reproduction. | `sh run.sh validate --all`. |
| `evidence/inference.json`, `evidence/jax-primary.json`, `evidence/jax-second.json`, `evidence/rx-*.json` | Posterior predictive summaries, engine versions, and cross-check receipts. | `sh run.sh inference primary --sample historical --backend reference` and corresponding `second`, `validation`, `registered`, `jax`, or `rxinfer` selections. |
| `exploratory/primary.json`, `exploratory/second.json`, `exploratory/margins.json` | Exploratory two-factor sensitivity grids and omission bounds on the public labels. | `exploratory/sensitivity.py` in a trusted domain checkout; summaries are bound in `data/measurements.json`. |
| `formal/Domain.lean`, `formal/Paired.lean`, `formal/Integrated.lean`, `formal/PaidRead.lean`, `formal/ReportMarket.lean` | Conditional Lean statements and obligation indexes. | Pinned Lean packet described in the [formal packet instructions](https://github.com/ActiveInferenceInstitute/gnn-domain-proof-repair/blob/main/formal/README.md). |
| `data/measurements.json` | Input digests, derived display tables, exploratory sources, and paired ledgers for the evidence registry. | `python3 scripts/register.py`. |

: Evidence map for the manuscript. The `sh run.sh evidence` target regenerates the pilot and supporting records and must leave tracked evidence unchanged. {#tbl:evidence-map}

## Evidence and proof scope

The paired contrasts and their denominators are stored in `evidence/generative.json`; join the two trial files on phase and seed. Each scenario defines a controlled population, and the results cannot estimate variability across choices of simulator. The independent examples and proposed field checks are documented in `docs/generative.md`.

The versioned GNN reader [@gnnsoftware], ontology export [@ontologyvfive], and finite-law routines [@fepsoftware] are authenticated locally. The round-trip check binds the numerical settings and declared roles in `models/v2.gnn.md` to the experiment. A valid graph can still omit a causal dependency. The Lean module `formal/Domain.lean` states the assumptions of the mathematical results; its proofs cover the stated identities and implications. Simulation accuracy, implementation fidelity, and correspondence with observations require separate checks.

The separate comparison of experiments [@blackwell1953] prices a degraded report for logarithmic prediction in nats. Policy rankings under other losses require their own evaluation. The formal notes in `formal/README.md` document the derivations and separate proofs, and the implementation of each control remains in this repository. A local rendering environment and the separate proof environment are required only for those additional checks.

## Replaying the paired studies

The GNN graph binds parameters and routes observations, while Python operators implement the dynamics. For potential future readings, the policy enforces timed access; a valid graph alone cannot establish that the timing is correct. Run `sh run.sh full` to replay the controls and both studies. The identities in `formal/Paired.lean` have a separate Lean check, and implementation fidelity and empirical validity require additional evidence.

The paired inference record (`evidence/inference.json`) preserves the arm order, phase counts, predictive probabilities, and seed-level shift summaries. The shared implementation uses the Python standard library. The distribution includes separately audited JAX and RxInfer runs together with their software versions and numerical tolerances. Run `sh run.sh inference primary --sample historical` and repeat with `second` to replay the posterior summaries.

## Reproducing the independent comparison

Run the two independent experiments with `sh run.sh validate --all`. Use `sh run.sh study primary --backend jax` for a batched policy replay, or `sh run.sh inference second --sample validation --backend rxinfer` for a fresh factor-graph fit. The study folders contain the protocol and random draw. The two validation ledgers and development diagnostics are stored separately. Mathematical obligations and their assumptions are indexed in `formal/obligations.json`; the additional Lean checks address reserve check and complete manifest. The ontology bridge resolves the hidden-state, observation, and action roles, while the outcome role denotes the evaluator output in the executable study graph and is left undeclared by the bridge.

## Public protocol and versioned sources

The [public repository](https://github.com/ActiveInferenceInstitute/gnn-domain-proof-repair) contains the paper sources and simulated observations. The original controls, independent validation, and prospective replication have different draw records and must be analysed separately; results include ties and adverse comparisons. The DOI on the cover identifies this preprint, and the public repository retains a dated copy of the original reservation. The [registration commit](https://github.com/ActiveInferenceInstitute/gnn-domain-proof-repair/tree/4b3cf909b9df332388bc24f528bad6dd2f1bd495) fixes both protocols. Run `sh run.sh round verify --all` to regenerate the public paired ledgers; select `--sample registered` for posterior inference. A separate JAX replay checks actions against the reference policy, and RxInfer fits the decisive and conditional rates for each setting. A conditional rate with no decisive outcomes retains its prior.

Use [the versioned source](https://github.com/ActiveInferenceInstitute/gnn-domain-proof-repair/tree/v2026.12.23) to reproduce the figures. The `exploratory` directory records the additional analyses, and the [formal checks](https://github.com/ActiveInferenceInstitute/gnn-research/tree/v2026.12.23.1/formal/recovery-check) separate calculations on recorded scores from conditional statements proved in Lean. The earlier experiments retain their own labels, protocols, and numerical checks.

## Authorship and AI assistance

Daniel Ari Friedman is the named author. Codex and Sol assisted with code, numerical analysis, formalization, literature review, figures, and writing. This is a preprint. The computational checks do not constitute independent peer review.
