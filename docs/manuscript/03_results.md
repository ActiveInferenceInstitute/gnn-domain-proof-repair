# Results

We report the preregistered replication first, followed by independent validation, the original public studies, fixture-level mechanism checks, exploratory sensitivity analyses, and an explicit evidence boundary. Oriented gains favor the proposed policy in each study’s own units; Study I measures net audited repair units per task (higher preferred), while Study II measures reduction in recheck charge plus invalidity penalty per proof (higher oriented gain means lower penalized cost).

## Primary contrast: preregistered replication

We committed each protocol and the executable scoring rules to the public repository before drawing any labels for this replication. We used 512 fresh labels per study. Each label defines a matched comparison under the mechanism and stress settings; mechanism, stress, and restored settings reuse labels and are therefore dependent. A diagnostic run restores one factor of the stress setting to its mechanism value and shares that label, so it contributes no extra independent observation.

The primary estimate is the mean gain under stress. A positive gain favors the proposed policy in the study’s own units. Write $g_i(s)$ for the signed gain on label $i$ in setting $s$. If $r$ restores a single factor of the stress setting $s$, the paired sensitivity estimate and its Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:restoration-contrast}

The restoration effect in Equation [-@eq:restoration-contrast] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. Parentheses give paired standard errors; a tie means equal utility on one label. The last column of Tables [-@tbl:prospective-primary] and [-@tbl:prospective-secondary] counts ties on which the full reference outputs differ, including differences in reported probabilities.

### Stale probes and repair abstention

Does the value of abstention depend on how many repairs can be attempted? The registered diagnostic changes `budget` from 4 to 6 and measures gain in net audited repair units per task. Under stress, the proposed scoped-probe policy gained 0.3668 units per task over cache-directed dispatch (paired SE 0.01143) across 512 pairs, with 490 wins, 22 ties, and 0 losses.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 0.2231 (0.006424) | 416 | 96 | 0 | 0 |
| Stress | 0.3668 (0.01143) | 490 | 22 | 0 | 0 |
| Restored | 0.3 (0.004943) | 490 | 22 | 0 | 0 |

: Preregistered paired contrasts for Study I by setting, with 512 fresh synthetic labels sharing settings. Positive gain favors scoped probe stop over cache-directed dispatch in net audited repair units per task. {#tbl:prospective-primary}

For Study I, stress minus mechanism gain was 0.1437 (0.01131), and restoration minus stress in Equation [-@eq:restoration-contrast] was −0.0668 (0.009519). The recovery endpoint was incidence of a missed attainable repair across all tasks, counting unattainable tasks as zero; its stress difference, proposed minus baseline, was −0.08789 (0.01253). Allowing a larger repair budget narrowed the advantage of checking the diagnostic scope, because the extra attempts can also help a cache-directed policy recover from a poor first choice. This comparison prices completed tasks, including abstentions.

For an admissible trace extension, the expected reward from the increase in success probability must exceed the charge for added expected work to improve net utility, and paying for a probe that cannot change success strictly reduces utility. [@prop:decision-boundaries] in the Discussion states this boundary together with the nested-queue condition for Study II.

### Transitive proof maintenance

How much invalid cache reuse can be attributed to missing dependency links? The registered diagnostic changes `omission_rate` from 0.45 to 0.0 and measures gain in recheck charge plus invalidity penalty per proof. Under stress, transitive invalidation reduced penalized cost by 0.163 units per proof relative to direct invalidation (paired SE 0.01075) across 512 pairs, with 260 wins, 231 ties, and 21 losses.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 0.1904 (0.01295) | 268 | 125 | 119 | 0 |
| Stress | 0.163 (0.01075) | 260 | 231 | 21 | 0 |
| Restored | 0.1463 (0.008796) | 284 | 164 | 64 | 0 |

: Preregistered paired contrasts for Study II by setting, with 512 fresh synthetic labels sharing settings. Positive oriented gain favors transitive invalidation over direct invalidation in reduced recheck charge plus invalidity penalty per proof. {#tbl:prospective-secondary}

For Study II, stress minus mechanism gain was −0.02741 (0.0135), and restoration minus stress was −0.01667 (0.009029). The recovery endpoint was fraction of proof nodes left with invalid cached receipts; its stress difference, proposed minus baseline, was −0.09993 (0.006363). Restoring the missing edges reduced the relative advantage of transitive checking. A more complete graph can change both recheck charges and errors, so a deployment study should measure the two costs on the same sequence of edits.

## Independent validation

Both independent checks reduced their targeted failure costs under the simulated changes. Coverage depends on the completeness of the declared dependencies and on the menu of candidate terms. In Table [-@tbl:validation], Study I measures net audited repair units per task and Study II measures penalized recheck cost per proof; a positive gain favors the proposed policy. Each row has 512 paired comparisons, and SE denotes the Monte Carlo standard error.

| Study and setting | Gain | SE | Wins | Ties | Losses |
|:---|---:|---:|---:|---:|---:|
| Study I · mechanism | 0.2224 | 0.006493 | 414 | 98 | 0 |
| Study I · stress | 0.4178 | 0.01362 | 496 | 16 | 0 |
| Study II · mechanism | 0.1883 | 0.0129 | 271 | 132 | 109 |
| Study II · stress | 0.1959 | 0.01154 | 281 | 212 | 19 |

: Independent 512-pair validation of both studies under mechanism and stress settings. Positive gain favors the proposed policy in each study’s own units. {#tbl:validation}

### Independent validation of Study I

The APRIL dataset links generated Lean proof failures and compiler diagnostics to repair and explanation targets [@wang2026april]. Our study fixes the candidate terms in advance and varies whether the diagnostic describes their current environment. This isolates the scheduling cost of trusting an outdated message while leaving the quality of generated repairs outside the experiment.

The independent sampler treats the frozen Lean checks as a common measurement instrument. It confirms the candidate name, term digest, and scope of every receipt before constructing a menu. Separate streams govern the goal, availability of a valid repair, age of the diagnostic, and order of candidates. This separation permits stale and current histories to be compared without changing the search order or the available terms. The evaluator reconstructs check and probe cost from the action trace and rejects repeated operations, excess work, and claims of success unsupported by a paid check. It measures the change in successful repairs separately from work saved. Development comparisons cross stale and current messages with guaranteed presence or absence of a valid term; when a repair is unavailable, a method can improve utility solely by conserving effort.

In independent validation, stress changed the mean Study I gain by 0.1954 (paired SE 0.01305). Complete policy outputs differed in 414 mechanism worlds and 496 stress worlds. The recovery endpoint was incidence of a missed attainable repair across all tasks, counting unattainable tasks as zero; its proposed-minus-comparator contrast was 0 under mechanism and −0.1445 under stress. Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.9669 to 0.965.

### Independent validation of Study II

The iCoq system tracks dependencies between definitions, propositions, and proofs to select proofs for checking after revisions to Coq projects [@celik2017icoq]. Our synthetic graph separates changes recorded in a manifest from changes that break dependent receipts. A missed edit can therefore leave a failure undiscovered even when the traversal follows every recorded dependency.

The second generator draws potential edits, reporting omissions, and incompatible changes from separate streams, then intersects each relevant event with the edited set. This preserves the same dependency structure and edit history when the probability of reporting a change varies. The independent evaluator reverses the import relation and searches outward from every incompatible node. Each visited node is counted once even if several paths reach it. The unresolved set consists of visited nodes absent from the verification queue. The development comparison varies omission from complete reporting to complete concealment, crossed with either universal compatibility or universal incompatibility of edits. With a complete manifest, every invalid node is reachable from an observed edit; under the stipulated perfect repair assumption, transitive checking must then clear all invalid receipts. In the compatible condition, excess checks can add cost without avoiding any error.

In independent validation, stress changed the mean Study II gain by 0.007587 (paired SE 0.01516). Complete policy outputs differed in 380 mechanism worlds and 300 stress worlds. The recovery endpoint was fraction of proof nodes left with invalid cached receipts; its proposed-minus-comparator contrast was −0.125 under mechanism and −0.1191 under stress. Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.5478 to 0.5468.

An empirical audit would replay independently sampled revision pairs and compare selective rebuilding with clean builds under identical toolchains. It should track runtime and false reuse by project, and reserve repositories with different dependency structures for evaluation. The audited terms supply context only; the generated graph describes hypothetical breakage and cannot certify real downstream proof validity.

## Original public studies and paired uncertainty

The original public studies each use 64 development worlds and 128 worlds in each of the mechanism and stress settings. Table [-@tbl:paired-original] reports the paired contrast in raw score units. For Study I, the comparator is cache-directed dispatch and the proposed rule is scoped probe stop; the score measures net audited repair units per task, with higher scores preferred. For Study II, the comparator is direct invalidation and the proposed rule is transitive invalidation; the score measures recheck charge plus invalidity penalty per proof, with lower scores preferred. The difference subtracts the comparator from the proposed rule, and the last column counts identical scores.

| Study and setting | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|
| Study I · development | 0.46 | 0.5988 | 0.1388 | 0.02271 | 36 |
| Study I · mechanism | 0.3981 | 0.5988 | 0.2006 | 0.01291 | 31 |
| Study I · stress | −0.0725 | 0.2659 | 0.3384 | 0.02185 | 9 |
| Study II · development | 0.3863 | 0.2033 | −0.1831 | 0.03479 | 19 |
| Study II · mechanism | 0.4684 | 0.2199 | −0.2485 | 0.02694 | 25 |
| Study II · stress | 0.6432 | 0.4492 | −0.194 | 0.02307 | 59 |

: Original public paired estimates for both studies across development (64 pairs) and mechanism/stress (128 pairs each) settings. Differences are proposed minus comparator in raw score units; negative Study II differences favor the proposal. {#tbl:paired-original}

Under Study I stress, the proposed rule improved the score in 119 stress worlds and worsened it in 0; stored decision records differed in 119 worlds. The recovery measure is incidence of a missed attainable repair across all tasks, counting unattainable tasks as zero; its stress means were 0.07031 for the comparator and 0 for the proposal. Under Study II stress, the proposed rule improved the score in 66 stress worlds and worsened it in 3; stored decision records differed in 69 worlds. Recovery was fraction of proof nodes left with invalid cached receipts, with stress means 0.2678 for the comparator and 0.1497 for the proposal.

![Squares show the original 128 public pairs and circles the independent 512-pair validation. Whiskers extend 1.96 paired standard errors either side of each mean. Panels use different units.](figures/paired.png){#fig:paired width=100% fig-alt="Two-panel paired-estimate figure oriented so positive favors the proposed rule. Panel A Study I shows mechanism and stress gains for the original 128 pairs and independent 512 pairs in net audited repair units per task; panel B Study II shows the same for penalized recheck cost per proof, with squares for original pairs, circles for validation, purple for mechanism, and amber for stress, and 95 percent normal whiskers."}

In Figure [-@fig:paired], squares show the original 128 pairs and circles the 512 new pairs, and panels use different units. A positive value favors the proposed policy after orienting each outcome to its preferred direction. Intervals describe Monte Carlo uncertainty under each specified generator. Reusing a seed across settings need not preserve every draw when program branches change, and the intervals do not address model misspecification, repeated comparisons, or uncertainty about real population parameters. A tie in a finite simulation leaves open differences on other histories.

### Posterior predictive comparison

A score improvement counts as a win. We estimate the chance of a decisive pair and, conditional on a difference, the chance of a win. Both probabilities have independent symmetric beta priors with half-unit shapes. Table [-@tbl:posterior] gives the posterior predictive probability of a win in a fresh simulation under each setting; when every pair ties, the conditional win probability stays at its prior.

For the magnitude comparison we orient each score difference $g$ so positive favors the proposal. We keep the same seed label $i$ across the two settings and calculate the shift contrast in Equation [-@eq:shift-contrast]:

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:shift-contrast}

Shift is the mean of the changes $s_i$ in Equation [-@eq:shift-contrast] in each study’s own score units. SD is the posterior standard deviation of the mean under uniform simplex weights on the observed seed labels; it describes sensitivity to their relative weights and cannot capture outcomes absent from the simulations.

| Study | Mechanism | Stress | Shift | SD |
|:---|---:|---:|---:|---:|
| Probe | 0.752 | 0.9225 | 0.1378 | 0.0208 |
| Maintenance | 0.5902 | 0.5118 | -0.05451 | 0.03232 |

: Posterior predictive probability of a win in a fresh simulation under mechanism and stress settings for the original public studies, with the stress-minus-mechanism shift and its simplex-weighted posterior SD. {#tbl:posterior}

The scope probe wins more often under stress. The maintenance problem changes differently: a less complete dependency manifest hides opportunities to intervene. The same trigger may avoid a failed check on one file and miss an incompatible dependency elsewhere. A useful extension would freeze an entire revision history before replaying edits in temporal order. JAX computes the paired moments and predictive probabilities [@jaxteam]; RxInfer independently fits both probability factors [@bagaev2023]. Both use the same outcome records. Agreement checks the computations, while the simulation assumptions require separate validation.

## Fixture-level mechanism and negative controls

The fixture-level experiments inspect the mechanism behind the modeled scores. They are deterministic replays over six frozen Lean targets unless stated otherwise and therefore have no sampling standard error.

### Scope-aware dispatch on held-out menus

Module A supplies a fresh diagnostic, while module B varies the inventory. Table [-@tbl:heldout-modules] counts successful repairs under retrieval ranking, unfiltered diagnostics, scope filtering, and filtering with probes.

| Module | Worlds | Retrieval | Unfiltered | Filtered | With probes |
|:--|--:|--:|--:|--:|--:|
| A | 64 | 57 | 64 | 64 | 64 |
| B | 128 | 73 | 72 | 78 | 78 |

: Successful repairs in the generative held-out study. Module A is the 64-world development split; module B is the 128-world held-out split with variable menu coverage. {#tbl:heldout-modules}

Held-out menus contain zero, one, and two valid alternatives in 46, 42, and 40 worlds, respectively. Thirty-five of the 128 initial messages came from a mismatched scope. Pairing by world gives the filtering-with-probes rule an advantage of 4.69 percentage points over unfiltered diagnostics, with standard error 1.88 points. Mean work to audited acceptance with the unresolved penalty was 4.20 for unfiltered diagnostics, 4.06 for scope filtering, and 4.12 with probes. The arm combining probes with abstention matched filtering alone on repairs and charged more work, so this comparison cannot isolate the effect of probing.

![Mean audited repair per held-out world across 128 worlds. Higher values are preferred. The first two rows form the paired comparison.](figures/panel-7.png){#fig:panel7 width=94% fig-alt="Held-out policy means with 95 percent intervals across 128 worlds: diagnostic 0.5625, provenance 0.6094, rank 0.5703, scoped 0.6094. Paired provenance minus diagnostic contrast is 0.0469 (SE 0.0188), with 6 favorable, 122 tied, and 0 adverse worlds."}

The preassigned contrast in Figure [-@fig:panel7] subtracts the mean for `diagnostic` from the mean for `provenance` within matched worlds. The endpoints measure audited repair per world. The ordered ledgers retain ties and the scores of the alternative policies. Apparent differences across the opening plates and this comparison may reflect different environments or different outcome definitions.

In the two-candidate control, a stale missing-name mark demotes the first choice under unfiltered scheduling, whereas filtering preserves that choice. A current missing-name mark still demotes it, and a nominally successful receipt from the old scope cannot trigger an acceptance. These controls match the hand-computed microcase values in `evidence/generative.json`.

### Fixture audit and call ceiling

Lean accepted all six retained original proofs with no axioms. The intentionally broken expressions produced two unknown-name diagnostics and four type-mismatch diagnostics; mutation labels subdivide those four type mismatches into changes to result type and argument order. The normalized diagnostic alone cannot distinguish these latter classes. Table [-@tbl:pilot-summary] reports the matched execution.

| Failure | Cases | R repairs | D repairs | R checks | D checks |
|---|---:|---:|---:|---:|---:|
| Absent name | 2 | 2 | 2 | 6 | 2 |
| Result-type mismatch | 2 | 2 | 2 | 4 | 4 |
| Reversed argument order | 2 | 2 | 2 | 4 | 4 |
| Total | 6 | 6 | 6 | 14 | 10 |

: Frozen fixture audit under the eight-check limit. R denotes retrieval scheduling and D denotes diagnostic scheduling; each check is one candidate check per fixture. {#tbl:pilot-summary}

The repair difference is $0$ at the eight-check limit (Table [-@tbl:pilot-summary]). The diagnostic policy uses four fewer checks overall, saving two checks on each missing-name fixture; the other four paired call differences are zero. No run timed out or exhausted the budget. Retrieval dispatches four candidates whose dependency has already produced the same unknown-name diagnostic, while diagnostic scheduling dispatches none in these fixtures.

| Call cap | Both | D only | R only | Neither | R checks | D checks |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 2 | 0 | 4 | 6 | 6 |
| 2 | 4 | 2 | 0 | 0 | 12 | 10 |
| 3–8 | 6 | 0 | 0 | 0 | 14 | 10 |

: Paired repair frontier by checker call ceiling. “D only” counts fixtures repaired only by diagnostic scheduling, “R only” those repaired only by retrieval, and “Neither” those unrepaired by either policy at that ceiling. {#tbl:ceiling-frontier}

At one call the diagnostic policy gains two accepted repairs at equal total checks (Table [-@tbl:ceiling-frontier]). At two calls it retains that two-repair advantage and saves two checks. Both exclusive repairs at each ceiling are absent-name cases. The four remaining cases need two calls under either policy, and no ceiling favors retrieval on a paired fixture. From three calls onward the repair difference vanishes, while diagnostic scheduling still saves four checks.

![Diagnostic scheduling gains 2 extra accepted repairs at call ceilings 1–2, the repair advantage vanishes from ceiling 3, and 4 checks remain saved at the full ceiling.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="Robustness panel. Left: extra accepted repairs (diagnostic minus retrieval) across call ceilings 1 through 8 equal +2 at ceilings 1 and 2 and 0 thereafter. Right: total checks charged across 6 fixtures are retrieval versus diagnostic 6 vs 6 at cap 1, 12 vs 10 at cap 2, and 14 vs 10 at caps 3 and 8. Complete fixture census, no sampling uncertainty."}

Figure [-@fig:panel5] connects the ceiling table to the robustness analysis in `evidence/robustness.json`: the largest diagnostic gain is two repairs at ceilings 1 and 2, and diagnostic scheduling saves four checks at the full eight-check ceiling.

### Rank and information controls

Across 20 within-theorem orders, uniform ranking gives an expected total of 10 retrieval checks and 8 diagnostic checks for the six theorems. Hiding the initial message increases diagnostic cost to 9.33 checks. With the message hidden, a missing-name case succeeds immediately if the valid term ranks first; otherwise the first paid failure identifies the absent dependency and the next call succeeds. The other cases follow retrieval order in all three conditions.

### Optional sensing control

At the base fees the best fixed schedule scored 0.301826 nats and the conditional rule scored 0.301826 nats. No grid point gave a measurable reduction from conditioning the last purchase on the first outcome. These scores concern prediction of the binary state under the specified channels and cannot be converted to the domain outcome. The acquisition model uses the expected terminal loss in Equation [-@eq:terminal-value]; its exact enumeration leaves no sampling error, and its conclusions depend on the stated channels and prices.

### What each diagnostic stream contributes

The fresh check table includes 26 outcomes from six originals, six broken proofs, and 14 candidate terms. Six candidates prove their corresponding targets with empty transitive axiom sets. The remaining paths use their cached observed diagnostic class and dependency. Across both modules, the permutation census contains 20 orders. Table [-@tbl:ablation] reports the equal-weight problem average of Equation [-@eq:verified-prefix-share] under the four observation rules.

| Diagnostics | By one call | By two calls | By three calls |
|---|---:|---:|---:|
| Neither stream | $4/9$ | $8/9$ | $1$ |
| Initial only | $2/3$ | $1$ | $1$ |
| Later only | $4/9$ | $1$ | $1$ |
| Both | $2/3$ | $1$ | $1$ |

: Problem-weighted verified repair prefix shares under four diagnostic observation rules and three call budgets. Each problem is weighted equally across its full set of retrieval orders. {#tbl:ablation}

The table is identical within each module under equal weight per problem (Table [-@tbl:ablation]). Figure [-@fig:panel6] plots the same shares across call budgets. Later feedback cannot affect the first decision. At the two-call budget it closes the gap on the same orders where the initial diagnostic would have helped, so availability of both streams has no additional effect at that budget. The per-candidate outputs and per-arm attempts are retained in the verified ablation evidence (`evidence/extension.json`).

::: {#ex:missing-name-replay .example title="One rejected check reveals a shared absent name"}
In A-name with the original rank order, the first two terms use `RepairA.oldNamed` and fail with an unknown-name diagnostic. The third uses `RepairA.named` and proves the target. Showing the initial diagnostic makes the third candidate the first attempt. Showing only later feedback allows the first rejection to demote the second candidate. With both streams masked, the two-call prefix checks the two rejected terms.
:::

[@ex:missing-name-replay] illustrates why the later-only and both-stream arms coincide at two calls: one paid rejection already identifies the absent head for the following decision.

![Each problem is weighted equally across its full set of retrieval orders (20 orders across 6 problems). The original failure and later diagnostics were masked independently.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="Ablation dot plot of acceptance shares by observation arm at 1, 2, and 3 calls. At one call: neither 4/9 (44.4 percent), initial only 2/3 (66.7 percent), later only 4/9 (44.4 percent), both 2/3 (66.7 percent); at two calls: neither 8/9 (88.9 percent), initial only 1 (100.0 percent), later only 1 (100.0 percent), both 1 (100.0 percent); at three calls: neither 1 (100.0 percent), initial only 1 (100.0 percent), later only 1 (100.0 percent), both 1 (100.0 percent). Complete enumeration, no sampling error."}

### A stale initial message can harm a short search

| Call ceiling | Fresh initial message | Initial message masked | Stale initial message |
|--:|--:|--:|--:|
| 1 | 1 | $1/3$ | 0 |
| 2 | 1 | 1 | $2/3$ |
| 3 | 1 | 1 | 1 |

: First and cumulative acceptance shares across all 12 retrieval orders of the two rename inventories under fresh, masked, and stale initial diagnostics. {#tbl:stale-namespace}

The shares in Table [-@tbl:stale-namespace] cover all 12 orders across the two rename inventories. In each stale arm a current rejection exposes the unavailable dependency, so subsequent scheduling can demote the invalid candidates too. Stable rank order then determines which marked candidate comes next. At ceiling three, each arm accepts the same term with an empty transitive axiom audit. The two-call deficit reflects scheduling with stale information under the same current verification gate, consistent with [@prop:stale-demotion] and [@prop:stale-mark-inert].

## Exploratory sensitivity analyses

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the public labels. The comparisons describe what happens inside the simulators and supply no independent replication. Figure [-@fig:sensitivity] displays both exploratory two-factor sensitivity grids.

### Changing two assumptions together

Write $g_i(a,b)$ for the oriented gain on label $i$. The registered parameter moves from the stressed value $a_0$ to the restored value $a_1$. We repeat that comparison after changing a second parameter from $b_0$ to $b_1$. For each label we calculate

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in Equation [-@eq:twofactors] has the units of gain. We average it over 512 labels and calculate the standard error from the paired interactions. A small interaction can coexist with different gains throughout the grid. In a sequential simulation the same random stream can yield a different event sequence after the first parameter change.

### Audited repair yield

Do additional repair attempts still help when cached diagnostics remain current more often? The proposal `scoped_probe_stop` competes with `cache_directed`, and gain is measured in net audited repair units per task. The two gain columns of Table [-@tbl:exploratory-primary] vary `stale_rate`.

| Budget | Original 0.9, gain (SE) | Alternate 0.25, gain (SE) |
| --- | --- | --- |
| 4 | 0.3668 (0.011434) | 0.29258 (0.010721) |
| 5 | 0.3668 (0.011434) | 0.29258 (0.010721) |
| 6 | 0.3 (0.0049434) | 0.27773 (0.0094087) |

: Exploratory budget sweep for Study I at the original stress stale rate (0.9) and the alternative stale rate (0.25), on the 512 public labels. {#tbl:exploratory-primary}

The original endpoint change was −0.066797 (0.0095191), and the alternative change was −0.014844 (0.0046525). Their paired interaction in Equation [-@eq:twofactors] was 0.051953 (0.0084845) in the same units. At the original setting of the second parameter, moving between endpoints changed the released observations for 0 labels, the pair of policy outputs for 45, and the pair of scores for 45. The gain changed for 45 labels, and the winning policy switched strictly for 0. A policy output can include a probability even when the terminal action stays the same.

The extra budget unit from four to five changes no mean advantage, while six units narrow the advantage of stopping after a scoped probe, especially with stale diagnostics. A budget sweep that skips five misses this plateau. Probe and check charges should remain separate when assessing real proof workloads.

### Recheck cost saved

Does a denser dependency graph amplify sensitivity to missing links? The proposal `transitive_invalidation` competes with `direct_invalidation`, and gain is measured in recheck charge plus invalidity penalty per proof. The two gain columns of Table [-@tbl:exploratory-secondary] vary `edge_rate`.

| Omission rate | Original 0.62, gain (SE) | Alternate 0.95, gain (SE) |
| --- | --- | --- |
| 0.45 | 0.16299 (0.010754) | 0.28696 (0.013876) |
| 0.3375 | 0.16175 (0.010161) | 0.28201 (0.013144) |
| 0.225 | 0.15508 (0.0096384) | 0.25971 (0.012156) |
| 0.1125 | 0.15248 (0.009331) | 0.25218 (0.0113) |
| 0.0 | 0.14633 (0.008796) | 0.2269 (0.010588) |

: Exploratory omission-rate sweep for Study II at the original stress edge rate (0.62) and the denser alternative (0.95), on the 512 public labels. {#tbl:exploratory-secondary}

The original endpoint change was −0.016667 (0.0090288), and the alternative change was −0.060061 (0.012979). Their paired interaction in Equation [-@eq:twofactors] was −0.043394 (0.0085796) in the same units. At the original setting of the second parameter, moving between endpoints changed the released observations for 489 labels, the pair of policy outputs for 477, and the pair of scores for 477. The gain changed for 365 labels, and the winning policy switched strictly for 15. A policy output can include a probability even when the terminal action stays the same.

Restoring missing links makes the policies disagree more frequently while the value of transitive invalidation falls. The decline is larger with denser imports. Counting extra rechecks alone would fail to capture the balance between avoided invalidity and additional cost.

![Exploratory two-factor sensitivity grids for Study I (budget versus stale rate) and Study II (omission rate versus edge rate), computed on the 512 public labels per cell.](figures/figure-sensitivity.png){#fig:sensitivity width=94% fig-alt="Two-panel sensitivity figure on 512 paired public labels per cell with 95 percent normal error bars. Panel A varies Study I attempt budget 4–6 at stale rates 0.9 and 0.25, gains ranging from 0.2777 to 0.3668 net audited repair units per task, with interaction +0.05195 (SE 0.008485). Panel B varies Study II omission rate 0.45–0 at edge rates 0.62 and 0.95, gains ranging from 0.1463 to 0.2870 penalized cost units per proof, with interaction -0.04339 (SE 0.008580). Exploratory, not independent replication."}

### Recovery value and concentration of a strict lead

Let $g$ denote mean gain and $r$ the proposed policy’s mean recovery loss minus the baseline’s. A nonnegative weight $t$ converts recovery units into score units. For the hypothetical tradeoff in Equation [-@eq:recoverysign],

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in Equation [-@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score; the weight measures an additional preference and needs a separate justification before practical use.

For the concentration of a strict lead, orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded in Equation [-@eq:omitpairs]:

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

Each term in Equation [-@eq:omitpairs] is at most its capped part plus the positive excess, and sorting contributions from largest to smallest attains the worst removal. We report the smallest prefix that can erase the lead while retaining at least one label. A zero denotes an initial tie; if every pair favors one policy, no such prefix exists. The bound holds regardless of the probability that a particular pair goes missing.

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 416 | 188 |
| Stress | 490 | 245 |
| Restored | 490 | 248 |

: Smallest targeted omission counts that can erase the lead in each setting, from `exploratory/margins.json`. A count of 490 means the advantage survives any 489 pairwise omissions. {#tbl:margins}

Under stress, Study I's proposed scheduler retains its score advantage after any 489 omissions from 512 paired tasks (Table [-@tbl:margins]); the analogous guarantee for Study II's transitive-invalidation policy covers 244 omissions. The first result concerns the modeled charge for work and gives no assurance that a particular proof will pass a kernel check. The accompanying Lean development proves the conditional inequalities and checks recorded comparisons; the proofs do not establish field validity or the appropriateness of any recovery weight.

## What the evidence supports—and what it does not

**Supported within the specified simulations.** Scope-aware dispatch preserves audited repairs while reducing candidate checks on the frozen packet: 6/6 targets repaired with 10 versus 14 checks, with the check saving localized to absent-name failures and the repair-count difference vanishing at a three-call ceiling while four checks remain saved at the full ceiling. On the authored held-out module, filtering with probes raises mean audited repair per world by 4.69 percentage points over unfiltered diagnostics (SE 1.88 points), and the preregistered stress contrast is 0.3668 net audited repair units per task (SE 0.01143) with independent validation at 0.4178 (SE 0.01362). A stale initial diagnostic can reduce early acceptance on the rename fixtures (first-call share 0 versus $1/3$ masked and 1 fresh across 12 orders). In the synthetic dependency graph, transitive invalidation reduces modeled recheck charge plus invalidity penalty under stress (0.163, SE 0.01075; validation 0.1959, SE 0.01154), with ties and losses reported alongside wins. All registered and exploratory mean contrasts favor the proposed policy, and the Lean checks verify the conditional identities and boundary statements named in this paper.

**Not established.** The experiments do not show that a real Lean library can safely reuse a cached proof after historical edits, because the Lean packet is authored, the candidate menus are supplied, and the build graph, semantic breakage, probe latency, and check charges are modeled. They do not establish universal superiority: transitive invalidation loses in 21 of 512 stress pairs in the registered replication and 19 of 512 under independent validation, and its advantage shrinks when dependency links are restored. They do not isolate the contribution of probing from abstention, because the probe-and-abstention arm matched filtering alone on repairs and charged more work in the held-out comparison. They do not support extrapolating the auxiliary sensing scores to repair outcomes, nor do they quantify simulator misspecification or population variability. Finally, the exploratory sensitivity grids and omission bounds are conditional on the same public labels and simulator; they are not independent replications.
