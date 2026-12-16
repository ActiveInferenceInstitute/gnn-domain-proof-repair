# Scope of the Lean check

What happens if a scheduler reuses an absent-name message from a mismatched namespace?

The paper-specific module `Domain.lean` uses `FepSketches.policy_tree`. The checked declarations are `false_diagnostic_can_remove_first_call_success`.

The empirical scope of the executable check is narrower than a claim about real-world performance. The namespace mismatch is deliberately constructed for two rename fixtures. All live candidate attempts use the pinned current environment, and the comparison does not estimate how often stale diagnostics occur.

## Reproduction

Run `python3 scripts/domain_check.py` from the repository root and compare `evidence/domain-check.json` to the committed version. Run `python3 -m unittest discover -s tests -p test_domain_check.py` for independent boundary cases.

For the earlier Lean 4.36 audit, use the original versioned release and its pinned dependencies. The new decision checks below require the separate Lean 4.37 packet.

## Terminal reports

`PaidRead.lean` proves the last-reading rule under Bayes logarithmic loss and the inclusion result for fixed plans. `ReportMarket.lean` prices a postprocessed report and a decoder supported on all possible truths. Its strict purchase condition compares with both the fine experiment and the option to skip. A zero threshold requires recoverability on prior support and calibration on occupied signals.

In `scripts/report_market.py` the fixed quarter-swap channel preserves any third label. Exact integer weights witness garbling. A rational separating payoff rules out reverse simulation for the tested pairs. The binary error comparison uses a different loss and is checked independently by summing the smaller joint mass in each report column. The log scores use floating point with a direct cross-entropy check. The Lean theorems do not certify those computations or the domain simulator.

## Integrated decision checks

[Two new arguments](Integrated.lean) accompany the paired experiments. The [source record](integrated-obligations.json) binds each claim to the model, parameters, intervention, evaluator and policy code.

- For an admissible trace extension, the expected reward from the increase in success probability must exceed the charge for added expected work to improve net utility. Paying for a probe that cannot change success strictly reduces utility.
- For nested sets of checked nodes on the same broken graph, widening the check set lowers cost exactly when the penalty avoided on newly covered broken nodes exceeds the price of all additional checks.

For a standalone numerical check, run the [boundary cases](https://github.com/ActiveInferenceInstitute/gnn-research/tree/main/formal/decision-check) from a matching research checkout. With the two repositories side by side, run this from the domain directory.

~~~sh
python3.15 -I -B ../gnn-research/formal/decision-check/controls.py .
~~~

Follow the packet instructions to compile the decision bridge and all domain modules. The statements are conditional reductions. The numerical cases test particular boundaries of the executable models.
