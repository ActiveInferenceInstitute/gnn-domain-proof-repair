# Results

## Scope-aware dispatch on held-out menus

Module A supplies a fresh diagnostic. Module B varies the inventory. We count successful repairs under retrieval ranking, unfiltered diagnostics, scope filtering and filtering with probes.

| Module | Worlds | Retrieval | Unfiltered | Filtered | With probes |
|:--|--:|--:|--:|--:|--:|
| A | 64 | 57 | 64 | 64 | 64 |
| B | 128 | 73 | 72 | 78 | 78 |

Held-out menus contain zero, one and two valid alternatives in 46, 42 and 40 worlds, respectively. Thirty-five of the 128 initial messages came from a mismatched scope. Pairing by world gives the filtering-with-probes rule an advantage of 4.69 percentage points over unfiltered diagnostics, with standard error 1.88 points. Mean work to audited acceptance with the unresolved penalty was 4.20 for unfiltered diagnostics, 4.06 for scope filtering, and 4.12 with probes. The arm combining probes with abstention matched filtering alone on repairs and charged more work. This comparison cannot isolate the effect of probing.

In the two-candidate control, a stale missing-name mark demotes the first choice under unfiltered scheduling. Filtering preserves that choice. A current missing-name mark still demotes it. A nominally successful receipt from the old scope cannot trigger an acceptance.

Lean accepted all six retained original proofs with no axioms. The intentionally broken expressions produced two unknown-name diagnostics and four type-mismatch diagnostics. The mutation labels subdivide those four type mismatches into changes to result type and argument order. The normalized diagnostic alone cannot distinguish these latter classes.

The tables use R for retrieval and D for diagnostic scheduling. Each call counts one candidate check per fixture.

| Failure | Cases | R repairs | D repairs | R checks | D checks |
|---|---:|---:|---:|---:|---:|
| Absent name | 2 | 2 | 2 | 6 | 2 |
| Result-type mismatch | 2 | 2 | 2 | 4 | 4 |
| Reversed argument order | 2 | 2 | 2 | 4 | 4 |
| Total | 6 | 6 | 6 | 14 | 10 |

The repair difference is $0$ at the eight-check limit. The diagnostic policy uses four fewer checks overall. It saves two checks on each missing-name fixture. The other four paired call differences are zero. No run timed out or exhausted the budget. The retrieval policy dispatches four candidates whose dependency has already produced the same unknown-name diagnostic. The diagnostic policy dispatches none in these fixtures.

| Call cap | Both | D only | R only | Neither | R checks | D checks |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 2 | 0 | 4 | 6 | 6 |
| 2 | 4 | 2 | 0 | 0 | 12 | 10 |
| 3–8 | 6 | 0 | 0 | 0 | 14 | 10 |

At one call the diagnostic policy gains two accepted repairs at equal total checks. At two calls it retains that two-repair advantage and saves two checks. Both exclusive repairs at each ceiling are absent-name cases. The four remaining cases need two calls under either policy, and no ceiling favors retrieval on a paired fixture. From three calls onward the repair difference vanishes, while diagnostic scheduling still saves four checks.

## How much did rank matter?

Across 20 within-theorem orders, uniform ranking gives an expected total of 10 retrieval checks and 8 diagnostic checks for the six theorems. Hiding the initial message increases diagnostic cost to 9.33 checks. With the message hidden, a missing-name case succeeds immediately if the valid term ranks first. Otherwise the first paid failure identifies the absent dependency and the next call succeeds. The other cases follow retrieval order in all three conditions.



## Optional sensing control

At the base fees the best fixed schedule scored 0.301826 nats and the conditional rule scored 0.301826 nats. No grid point gave a measurable reduction from conditioning the last purchase on the first outcome. These scores concern prediction of the binary state under the specified channels. They cannot be converted to the domain outcome.

![The diagnostic advantage disappears once both policies can check three candidates per fixture.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="Extra accepted repairs. 1 2, 2 2, 3 0, 4 0, 5 0, 6 0, 7 0, 8 0."}

## What each diagnostic stream contributes

The fresh check table includes 26 outcomes from six originals, six broken proofs and 14 candidate terms. Six candidates prove their corresponding targets with empty transitive axiom sets. The remaining paths use their cached observed diagnostic class and dependency. Across both modules, the permutation census contains 20 orders.

| Diagnostics | By one call | By two calls | By three calls |
|---|---:|---:|---:|
| Neither stream | $4/9$ | $8/9$ | $1$ |
| Initial only | $2/3$ | $1$ | $1$ |
| Later only | $4/9$ | $1$ | $1$ |
| Both | $2/3$ | $1$ | $1$ |

The table is identical within each module under equal weight per problem. Later feedback cannot affect the first decision. At the two-call budget it closes the gap on the same orders where the initial diagnostic would have helped, so availability of both streams has no additional effect at that budget. The per-candidate outputs and per-arm attempts are retained in the verified ablation evidence (`evidence/extension.json`).

::: {#ex:missing-name-replay .example title="One rejected check reveals a shared absent name"}
In A-name with the original rank order, the first two terms use `RepairA.oldNamed` and fail with an unknown-name diagnostic. The third uses `RepairA.named` and proves the target. Showing the initial diagnostic makes the third candidate the first attempt. Showing only later feedback allows the first rejection to demote the second candidate. With both streams masked, the two-call prefix checks the two rejected terms.
:::

![Each problem is weighted equally across its full set of retrieval orders. The original failure and later diagnostics were masked independently.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="acceptance, percent. Neither 88.889, Initial only 100, Later only 100, Both 100."}

## A stale initial message can harm a short search

| Call ceiling | Fresh initial message | Initial message masked | Stale initial message |
|--:|--:|--:|--:|
| 1 | 1 | $1/3$ | 0 |
| 2 | 1 | 1 | $2/3$ |
| 3 | 1 | 1 | 1 |

The shares cover all 12 orders across the two rename inventories. In each stale arm a current rejection exposes the unavailable dependency, so subsequent scheduling can demote the invalid candidates too. Stable rank order then determines which marked candidate comes next. At ceiling three, each arm accepts the same term, with an empty transitive axiom audit. The two-call deficit reflects scheduling with stale information under the same current verification gate.
