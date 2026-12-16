# Scope of the Lean check

What happens if a scheduler reuses an absent-name message from a mismatched namespace?

The paper-specific module `Domain.lean` uses `FepSketches.policy_tree`. The checked declarations are `false_diagnostic_can_remove_first_call_success`.

The empirical scope of the executable check is narrower than a claim about real-world performance. The namespace mismatch is deliberately constructed for two rename fixtures. All live candidate attempts use the pinned current environment, and the comparison does not estimate how often stale diagnostics occur.

## Reproduction

Run `python3 scripts/domain_check.py` from the repository root and compare `evidence/domain-check.json` to the committed version. Run `python3 -m unittest discover -s tests -p test_domain_check.py` for independent boundary cases.

For the separate proof audit, extract `Program/Proofs/PaidRead.zip` from the local restart and follow its README. Use a local copy of the dependencies pinned in `lean/lake-manifest.json`. Compare `formal/Domain.lean` to `PaidRead/lean/Domains/gnn-proof-repair.lean` byte for byte. Run `sh check.sh` from the extracted `PaidRead` folder. The verifier reports the axioms used by every theorem. No Mathlib installation is required for the standard numerical comparisons.

## Terminal reports

`PaidRead.lean` proves the last-reading rule under Bayes logarithmic loss and the inclusion result for fixed plans. `ReportMarket.lean` prices a postprocessed report and a decoder supported on all possible truths. Its strict purchase condition compares with both the fine experiment and the option to skip. A zero threshold requires recoverability on prior support and calibration on occupied signals.

In `scripts/report_market.py` the fixed quarter-swap channel preserves any third label. Exact integer weights witness garbling. A rational separating payoff rules out reverse simulation for the tested pairs. The binary error comparison uses a different loss and is checked independently by summing the smaller joint mass in each report column. The log scores use floating point with a direct cross-entropy check. The Lean theorems do not certify those computations or the domain simulator.
