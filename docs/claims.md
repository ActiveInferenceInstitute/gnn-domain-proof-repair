# Claim-to-evidence ledger

| Claim | Evidence and reproduction | Scope |
|---|---|---|
| Both policies repair six targets and use 14 versus 10 checks | [Pilot](../evidence/pilot.json) and [paper_data.py](../scripts/paper_data.py). Run sh run.sh evidence | Original candidate orders and the frozen harness |
| Fully observed diagnostic replay accepts by the first call in $2/3$ of problem-weighted orders, versus $4/9$ with the initial stream masked | One-call arm shares and matched order traces in [extension.json](../evidence/extension.json). Run python3.15 scripts/extension.py and python3.15 -m unittest discover -s tests -p test_extension.py | Fresh candidate audits through [verify.py](../src/gnn_proof_repair/verify.py), followed by replay under an equal call budget |
| Both one-stream ablations accept by two calls in every order, versus $8/9$ with both streams masked | Two-call report and module shares in [extension.json](../evidence/extension.json) | An exhaustive census of 20 orders, conditional on fixed candidates and outcomes |
| Lean provides extensible elaboration and a relatively small trusted kernel | de Moura and Ullrich (2021), abstract and p. 633, on customization and reference checkers. [Primary paper](https://lean-lang.org/papers/lean4.pdf) | Describes the system's architecture |
| LeanDojo constrains its retriever to premises accessible from the current theorem | Yang et al. (2023), §5, subsection “Retrieving from Accessible Premises”. [Primary paper](https://arxiv.org/html/2306.15626#S5) | A separate premise retrieval system, with different data and task scope |

The closed fixture list supports a proof-validity and ranking comparison. Performance on historical changes, generated candidates and resource-constrained concurrent search remains unverified. Replay assumes time to complete each candidate check within the call budget.

## Namespace provenance and stale diagnostics

- Across 12 matched orders, fresh, masked and stale messages gave first-call acceptance shares of $1$, $1/3$ and $0$. The [evidence](../evidence/domain-check.json) retains the classifications and named dependencies for both Lean messages, current audits and each prefix. The [script](../scripts/domain_check.py) runs fresh harness checks and the [tests](../tests/test_domain_check.py) verify that every full arm accepts the same axiom-free term.
- [The Lean module](../formal/Domain.lean) shows that a false mark can turn first-call success into failure for a two-candidate stable demotion rule encoded as a one-step policy tree. Candidate validity is an input to that lemma.

## Binding the formal and numerical controls

Read [the exact domain statements](../formal/Domain.lean) alongside [the domain experiment](../evidence/domain-check.json), its [implementation](../scripts/domain_check.py) and [tests](../tests/test_domain_check.py). The proof obligation and the reproducible numerical comparison have different scopes.

The [price and classification comparison](../evidence/report-market.json) comes from [the finite experiment](../scripts/report_market.py), with [negative controls](../tests/test_report_market.py). [ReportMarket.lean](../formal/ReportMarket.lean) treats supported decoders under a finite prior. [PaidRead.lean](../formal/PaidRead.lean) handles the single reading and the inclusion of fixed plans. [Blackwell (1953)](https://doi.org/10.1214/aoms/1177729032) supplies the comparison-of-experiments context. The publication metadata and DOI were cross-checked against the local benchmark bibliography and the FEP Formal bibliography. The particular swap kernel, price rule and measurements are local derivations.

## Generative study

Does environment provenance preserve bounded proof-repair success under stale diagnostics?

The [study protocol](generative.md) specifies the estimand and an independent small example. The [matched results](../evidence/generative.json) bind the settings, implementation, two ledgers and split-level summaries. The contrast is provenance minus diagnostic. The pinned Lean packet is authored. Costs and interruptions are modeled. An alternate module is a holdout within this packet, with no inference to historical migrations.
