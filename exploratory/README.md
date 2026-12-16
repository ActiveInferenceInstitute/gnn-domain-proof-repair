# Exploratory sensitivity to a second assumption

This exercise reuses the 512 recorded labels for each study. We chose the alternative settings after the original analyses. These comparisons give no new independent replication or empirical validation. All parameters outside the two named controls remain at their registered stress values. Each row reports the average paired gain and its standard error. Positive gain favors the proposal. The interaction is the change in gain from the first row to the last under the alternative assumption minus the same change under the original assumption. We form both differences within each label before taking their mean and standard error.

Run from a trusted domain checkout with Python 3.14 or 3.15. Each command replays both contexts, compares the two original endpoint ledgers exactly and checks the complete exploratory output.

```sh
python3.15 -I -B exploratory/sensitivity.py . primary --check exploratory/primary.json
python3.15 -I -B exploratory/sensitivity.py . second --check exploratory/second.json
python3.15 -I -B exploratory/test_sensitivity.py
```

The diagnostic counts exact changes in generated state, released observation, the pair of complete policy outputs, the pair of scores and the oriented gain. A policy output may include probabilities, timing or an internal record alongside a physical decision. A matched label reuses the random stream, while a changed generator parameter can change which events consume it. The two contexts share labels, so subtracting marginal standard errors is invalid. The tables are descriptive. We made no correction for inspecting multiple cells.

## Study I

Do additional repair attempts still help when cached diagnostics remain current more often?

The proposal `scoped_probe_stop` competes with `cache_directed`. Gain is measured in net audited repair units per task. The two columns vary `stale_rate`.

| `budget` | Original 0.9, gain (SE) | Alternative 0.25, gain (SE) |
| --- | --- | --- |
| 4 | 0.3668 (0.011434) | 0.29258 (0.010721) |
| 5 | 0.3668 (0.011434) | 0.29258 (0.010721) |
| 6 | 0.3 (0.0049434) | 0.27773 (0.0094087) |

The original endpoint change was -0.066797 (0.0095191). The alternative change was -0.014844 (0.0046525). Their paired interaction was **0.051953 (0.0084845)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 0 | 0 | 45 | 45 | 45 | 0 |

The extra budget unit from four to five changes no mean advantage. Six units narrow the advantage of stopping after a scoped probe, especially with stale diagnostics. A budget sweep that skips five misses this plateau. Keep probe and check charges separate when assessing real proof workloads.

[Machine-readable grid](primary.json) · [Original protocol](../studies/primary/protocol.json) · [Source model](../studies/primary/operators.py) · [Independent generator and scoring](../studies/primary/validation.py)

## Study II

Does a denser dependency graph amplify sensitivity to missing links?

The proposal `transitive_invalidation` competes with `direct_invalidation`. Gain is measured in recheck charge plus invalidity penalty per proof. The two columns vary `edge_rate`.

| `omission_rate` | Original 0.62, gain (SE) | Alternative 0.95, gain (SE) |
| --- | --- | --- |
| 0.45 | 0.16299 (0.010754) | 0.28696 (0.013876) |
| 0.3375 | 0.16175 (0.010161) | 0.28201 (0.013144) |
| 0.225 | 0.15508 (0.0096384) | 0.25971 (0.012156) |
| 0.1125 | 0.15248 (0.009331) | 0.25218 (0.0113) |
| 0.0 | 0.14633 (0.008796) | 0.2269 (0.010588) |

The original endpoint change was -0.016667 (0.0090288). The alternative change was -0.060061 (0.012979). Their paired interaction was **-0.043394 (0.0085796)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 489 | 489 | 477 | 477 | 365 | 15 |

Restoring missing links makes the policies disagree more frequently, while the value of transitive invalidation falls. The decline is larger with denser imports. Counting extra rechecks alone would fail to capture the balance between avoided invalidity and additional cost.

[Machine-readable grid](second.json) · [Original protocol](../studies/second/protocol.json) · [Source model](../studies/second/operators.py) · [Independent generator and scoring](../studies/second/validation.py)
