# Interpretation of the original control

Scope filtering improved held-out bounded repair in this authored packet. Its effect is a change in which candidate gets checked under a cap. The kernel and axiom requirements stay fixed. The supplementary probe arm did not increase repair count beyond filtering alone. In development it used more charged work on average. A cheaper dependency query could be of value when absent names recur in longer inventories. That possibility would need a measured cost model and newly held-out candidate lists.

The alternate namespace is a controlled mechanism for authentic but stale evidence. The packet’s two modules repeat authored mutation families, and the held-out menu probabilities and interruptions are simulated. Labels from a pre-audit do not establish how often these conditions occur in real migrations. The historical use case requires environment identities that bind imports, revision, namespace, goal and tool configuration, together with provenance for cached retrieval and compiler outcomes.

A prospective benchmark should freeze repository and version families before candidate generation, prevent access to subsequent fixes, record candidates that fail or time out, and compare retrieval and dependency-aware baselines under matched wall and query budgets. It should track both deadline-censored success and measured costs. Transitive compiler approval remains a separate result from predicting whether a repair is worth checking [@demourau2021lean4; @yang2023leandojo].

We replace authored identifiers with opaque tokens drawn separately in each world. Declaration heads remain visible to support diagnosis. A learner with access to the finite fixtures could memorize heads, menu sizes or problem labels. This test applies to the specified scheduling rules and cannot establish performance on novel declarations.

# Two linked experiments

The first experiment isolates a mechanism in the original problem. The second asks a distinct question with a new observation and decision model. Both use synthetic worlds. The development sample comprises 64 seeds. Two held-out settings reuse 128 new seeds, so estimates across these settings are dependent. Each contrast uses a single paired difference per world. A world containing multiple agents, events or factorial cells contributes one observation.

## Stale diagnostic probes and justified abstention

A missing-name message describes the environment in which it was produced. During Lean proof repair, a message from another environment can demote the current repair, even when the old diagnostic was accurate in its own scope. This experiment replays the two name-failure cases in the authored repair packet. Candidate validity and the historical missing-name messages come from the existing pinned Lean audits. Probe charges, check charges, menu coverage, and the work budget are modeled.

A task exposes the current scope, an initial diagnostic with its source scope, and a ranked candidate menu with syntactic heads. A cached diagnostic in the baseline can demote a head regardless of its source scope. The scope-aware arm treats exclusions as current only when the scope matches. If a repeated eligible head could consume multiple checks, the scope-aware arm can pay for a current existence probe before checking a candidate. It stops when all available heads are excluded or work is exhausted. Each release follows its corresponding action. Acceptance requires a successful receipt in the current scope. The simulation assigns value

$$
U=R\,\mathbf 1\{\mathrm{current\ verified\ repair}\}
-\lambda\,(c_p N_p+c_c N_c),
$$ {#eq:m126f4192195b}
where $R$ is the repair reward, $c_p$ and $c_c$ are the recorded charges, and $N_p$ and $N_c$ count probes and checks.

The matched comparison varies cache staleness, repair availability, and budget. Scope-aware exclusion should preserve viable candidates after misleading cached messages. Abstention should reduce work for exhausted menus, while probes incur a charge even when a later check still fails. Missed attainable repairs separate an early stop with an available repair from a stop on a menu with no repair.

Only candidate terms and historical variants already present in the pinned packet enter this study. Empirical validation would replay published Lean migration commits with exact environment and goal digests. A preregistered policy comparison could independently record real name-lookup latency, check time, candidate coverage, and verified outcomes across projects.

### Paired estimates

The comparator is cache directed. The proposed rule is scoped probe stop. The score measures net audited repair units per task, with higher scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.46 | 0.5988 | 0.1388 | 0.02271 | 36 |
| Mechanism | 128 | 0.3981 | 0.5988 | 0.2006 | 0.01291 | 31 |
| Stress | 128 | -0.0725 | 0.2659 | 0.3384 | 0.02185 | 9 |

Under stress the mean favors the proposed rule. The proposed rule improves the score in 119 stress worlds and worsens it in 0. Stored decision records differ in 119 worlds. The recovery measure is defined as follows. Incidence of a missed attainable repair across all tasks, counting unattainable tasks as zero. Its stress means are 0.07031 for the comparator and 0 for the proposal.

Two authored name-failure goals, packet-bound checks, and modeled probe and check charges.

## Dependency-aware maintenance of cached proof receipts

A proof may need renewed verification after a change to imported material even when its own source text is untouched. This experiment compares direct invalidation with transitive invalidation in a synthetic build graph. A separate check audits the accepted Lean terms. Their names do not determine simulated dependencies, actions or losses. The model examines scheduling after a revision ledger is available. It assumes that a successful fresh check or repair clears the cached invalidity for a scheduled node.

The simulated proof graph is acyclic and each node can depend on earlier nodes. An edit can be compatible or incompatible with existing proof receipts. Some edits are absent from the observed manifest. The policies see declared dependencies and the observed set of changed nodes $M$. The evaluator knows the incompatible changes $B$. Let $\mathrm{cl}(S)$ include the starting nodes and every node that transitively depends on them. For a verification queue $Q$, preventive work and unresolved invalidity contribute

$$
L(Q)
=
\frac{c\,\lvert Q\rvert+\lambda\,\lvert \mathrm{cl}(B)\setminus Q\rvert}{n},
$$ {#eq:m71b6f2b0783e}
where $n$ is the number of proof nodes. Direct invalidation queues $M$ and its immediate dependents. Transitive invalidation queues $\mathrm{cl}(M)$. Both arms share the same penalty per retained invalid receipt and cost per node checked.

The matched mechanism condition makes the graph denser and the revision manifest complete. The stress condition makes incompatible edits more common while omitting more manifest entries. Transitive invalidation should find additional affected nodes along longer paths, at the cost of rechecking descendants of compatible edits. An incomplete manifest can leave stale proofs unchecked in either arm. The residual fraction of invalid receipts quantifies this failure directly.

The packet establishes validity of individual terms in the separate diagnostic study, while the downstream graph, semantic changes, and recheck outcomes are stipulated. A validation study would collect immutable pairs of adjacent Lean revisions with build manifests and check all affected declarations against the newer revision. End-to-end rebuilds would provide a reference for missed invalidations, with wall-clock work and dependency depth recorded for both policies.

### Paired estimates

The comparator is direct invalidation. The proposed rule is transitive invalidation. The score measures recheck charge plus invalidity penalty per proof, with lower scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.3863 | 0.2033 | -0.1831 | 0.03479 | 19 |
| Mechanism | 128 | 0.4684 | 0.2199 | -0.2485 | 0.02694 | 25 |
| Stress | 128 | 0.6432 | 0.4492 | -0.194 | 0.02307 | 59 |

Under stress the mean favors the proposed rule. The proposed rule improves the score in 66 stress worlds and worsens it in 3. Stored decision records differ in 69 worlds. The recovery measure is defined as follows. Fraction of proof nodes left with invalid cached receipts. Its stress means are 0.2678 for the comparator and 0.1497 for the proposal.

Audited Lean terms serve as context only. A synthetic acyclic build graph and repair oracle model downstream effects.

## Interpreting the contrasts

In [@fig:paired], a positive value favors the proposed policy after orienting each outcome to its preferred direction. Intervals describe Monte Carlo uncertainty under each specified generator. Reusing a seed across settings need not preserve every draw when program branches change. The intervals do not address model misspecification, repeated comparisons or uncertainty about real population parameters. A tie in a finite simulation leaves open differences on other histories.

![Squares show the original 128 pairs and circles the 512 new pairs. Whiskers extend 1.96 paired standard errors either side of each mean. Panels use different units.](figures/paired.png){#fig:paired width=100% fig-alt="Original and independently generated estimates under mechanism and stress. Positive differences favor the proposed rule."}

## How the advantage changes under stress

A score improvement counts as a win. We estimate the chance of a decisive pair and, conditional on a difference, the chance of a win. Both probabilities have independent symmetric beta priors with half-unit shapes. The table gives the posterior predictive probability of a win in a fresh simulation under each setting. When every pair ties, the conditional win probability stays at its prior.

For the magnitude comparison we orient each score difference $g$ so positive favors the proposal. We keep the same seed label $i$ across the two settings and calculate

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:md0883ca386be}

Shift is the mean of these changes in each study’s own score units. SD is the posterior standard deviation of the mean under uniform simplex weights on the observed seed labels. It describes sensitivity to their relative weights and cannot capture outcomes absent from the simulations.

| Study | Mechanism | Stress | Shift | SD |
|:---|---:|---:|---:|---:|
| Probe | 0.752 | 0.9225 | 0.1378 | 0.0208 |
| Maintenance | 0.5902 | 0.5118 | −0.05451 | 0.03232 |

The scope probe wins more often under stress. The maintenance problem changes differently. A less complete dependency manifest hides opportunities to intervene. The same trigger may avoid a failed check on one file and miss an incompatible dependency elsewhere. A useful extension would freeze an entire revision history before replaying edits in temporal order.

JAX computes the paired moments and predictive probabilities [@jaxteam]. RxInfer independently fits both probability factors [@bagaev2023]. Both use the same outcome records. Agreement checks the computations, while the simulation assumptions require separate validation.

# Independent validation

Both checks reduced their targeted failure costs under the simulated changes. Coverage depends on the completeness of the declared dependencies and the menu of candidate terms. In the following table, study I measures net audited repair units and study II measures penalized recheck cost. A positive gain favors the proposed policy. Each row has 512 paired comparisons. SE denotes the Monte Carlo standard error.

| Study and setting | Gain | SE | Wins | Ties | Losses |
|:---|---:|---:|---:|---:|---:|
| I · mechanism | 0.2224 | 0.006493 | 414 | 98 | 0 |
| I · stress | 0.4178 | 0.01362 | 496 | 16 | 0 |
| II · mechanism | 0.1883 | 0.0129 | 271 | 132 | 109 |
| II · stress | 0.1959 | 0.01154 | 281 | 212 | 19 |

## Study I. Stale probes and repair abstention

The APRIL dataset links generated Lean proof failures and compiler diagnostics to repair and explanation targets [@wang2026april]. Our study fixes the candidate terms in advance and varies whether the diagnostic describes their current environment. This isolates the scheduling cost of trusting an outdated message while leaving the quality of generated repairs outside the experiment.

The independent sampler treats the frozen Lean checks as a common measurement instrument. It confirms the candidate name, the term digest and the scope of every receipt before constructing a menu. Separate streams govern the goal, the availability of a valid repair, the age of the diagnostic and the order of candidates. This separation permits stale and current histories to be compared without changing the search order or the available terms.

The evaluator reconstructs the cost of checks and probes from the action trace and rejects repeated operations, excess work and claims of success unsupported by a paid check. It measures the change in successful repairs separately from work saved. Development comparisons cross stale and current messages with guaranteed presence or absence of a valid term. When a repair is unavailable, a method can improve utility solely by conserving effort.

A prospective comparison would record immutable Lean environments and diagnostic origins for successive revisions. Hold out whole projects and score repair, abstention and measured computation time separately. Changes in elaboration cost or correlated omissions in candidate retrieval could undermine extrapolation from the fixed charges used here.

Stress changed the mean gain by 0.1954 (paired SE 0.01305). The complete policy outputs differed in 414 mechanism worlds and 496 stress worlds. The recovery endpoint was incidence of a missed attainable repair across all tasks, counting unattainable tasks as zero. Its proposed-minus-comparator contrast was 0 under the mechanism and -0.1445 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.9669 to 0.965.

## Study II. Transitive proof maintenance

The iCoq system tracks dependencies between definitions, propositions and proofs to select proofs for checking after revisions to Coq projects [@celik2017icoq]. Our synthetic graph separates changes recorded in a manifest from changes that break dependent receipts. A missed edit can therefore leave a failure undiscovered even when the traversal follows every recorded dependency.

The second generator draws potential edits, reporting omissions and incompatible changes from separate streams, then intersects each relevant event with the edited set. This preserves the same dependency structure and edit history when the probability of reporting a change varies. The independent evaluator reverses the import relation and searches outward from every incompatible node. Each visited node is counted once even if several paths reach it. The unresolved set consists of visited nodes absent from the verification queue.

The development comparison varies omission from complete reporting to complete concealment, crossed with either universal compatibility or universal incompatibility of edits. With a complete manifest, every invalid node is reachable from an observed edit. Under the stipulated perfect repair assumption, transitive checking must then clear all invalid receipts. In the compatible condition, excess checks can add cost without avoiding any error.

An empirical audit would replay independently sampled revision pairs and compare selective rebuilding with clean builds under identical toolchains. Track runtime and false reuse by project, and reserve repositories with different dependency structures for evaluation. The audited terms supply context only. The generated graph describes hypothetical breakage and cannot certify real downstream proof validity.

Stress changed the mean gain by 0.007587 (paired SE 0.01516). The complete policy outputs differed in 380 mechanism worlds and 300 stress worlds. The recovery endpoint was fraction of proof nodes left with invalid cached receipts. Its proposed-minus-comparator contrast was -0.125 under the mechanism and -0.1191 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.5478 to 0.5468.

# Prospective replication and sensitivity

We committed each protocol and the executable scoring rules to the public repository before drawing any labels for this replication. We used 512 fresh labels per study. Each label defines a matched comparison under the mechanism and stress settings. A diagnostic run restores one factor in the stress setting to its mechanism value. It shares that label and contributes no extra independent observation.

The primary estimate is the mean gain under stress. A positive gain favors the proposed policy in the study’s own units. Write $g_i(s)$ for the signed gain on label $i$ in setting $s$. If $r$ restores a single factor of the stress setting $s$, the paired sensitivity estimate and its Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The effect in [@eq:pairedrestore] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. Parentheses below give paired standard errors. A tie means equal utility on one label. The last column counts ties on which the full reference outputs differ, including differences in reported probabilities.

## Stale probes and repair abstention

Does the value of abstention depend on how many repairs can be attempted? The diagnostic changes `budget` from 4 to 6. We measure gain in net audited repair units per task.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 0.2231 (0.006424) | 416 | 96 | 0 | 0 |
| Stress | 0.3668 (0.01143) | 490 | 22 | 0 | 0 |
| Restored | 0.3 (0.004943) | 490 | 22 | 0 | 0 |

Stress minus mechanism was 0.1437 (0.01131). Restoration minus stress was −0.0668 (0.009519). The recovery endpoint was incidence of a missed attainable repair across all tasks, counting unattainable tasks as zero. Its stress difference, proposed minus baseline, was −0.08789 (0.01253).

Allowing a larger repair budget narrowed the advantage of checking the diagnostic scope. The extra attempts can also help a cache-directed policy recover from a poor first choice. This comparison prices completed tasks, including abstentions.

**Decision boundary.** For an admissible trace extension, the expected reward from the increase in success probability must exceed the charge for added expected work to improve net utility. Paying for a probe that cannot change success strictly reduces utility.

## Transitive proof maintenance

How much invalid cache reuse can be attributed to missing dependency links? The diagnostic changes `omission_rate` from 0.45 to 0.0. We measure gain in recheck charge plus invalidity penalty per proof.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 0.1904 (0.01295) | 268 | 125 | 119 | 0 |
| Stress | 0.163 (0.01075) | 260 | 231 | 21 | 0 |
| Restored | 0.1463 (0.008796) | 284 | 164 | 64 | 0 |

Stress minus mechanism was −0.02741 (0.0135). Restoration minus stress was −0.01667 (0.009029). The recovery endpoint was fraction of proof nodes left with invalid cached receipts. Its stress difference, proposed minus baseline, was −0.09993 (0.006363).

Restoring the missing edges reduced the relative advantage of transitive checking. A more complete graph can change both recheck charges and errors. A deployment study should measure the two costs on the same sequence of edits.

**Decision boundary.** For nested sets of checked nodes on the same broken graph, widening the check set lowers cost exactly when the penalty avoided on newly covered broken nodes exceeds the price of all additional checks.

## Limits of the comparison

The two studies use different labels. The three settings within a study reuse labels, and the paired errors preserve this dependence. The restoration changes one parameter at the stressed values of all others. Its effect can differ at another point in the model. The Lean results establish conditional statements. The matching executable checks test their boundaries on constructed examples. Neither step establishes that the assumed data-generating process holds in the field.


# Exploratory sensitivity of the comparisons

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the public labels. The comparisons describe what happens inside the simulators and supply no independent replication.

## Changing two assumptions together

Write $g_i(a,b)$ for the oriented gain on label $i$. The registered parameter moves from the stressed value $a_0$ to the restored value $a_1$. We repeat that comparison after changing a second parameter from $b_0$ to $b_1$. For each label we calculate

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in [@eq:twofactors] has the units of gain. We average it over 512 labels and calculate the standard error from the paired interactions. A small interaction can coexist with different gains throughout the grid. In a sequential simulation the same random stream can yield a different event sequence after the first parameter change.

## Audited repair yield

Do additional repair attempts still help when cached diagnostics remain current more often?

The proposal `scoped_probe_stop` competes with `cache_directed`. Gain is measured in net audited repair units per task. The two gain columns vary `stale_rate`.

| Budget | Original 0.9, gain (SE) | Alternate 0.25, gain (SE) |
| --- | --- | --- |
| 4 | 0.3668 (0.011434) | 0.29258 (0.010721) |
| 5 | 0.3668 (0.011434) | 0.29258 (0.010721) |
| 6 | 0.3 (0.0049434) | 0.27773 (0.0094087) |

The original endpoint change was -0.066797 (0.0095191). The alternative change was -0.014844 (0.0046525). Their paired interaction was **0.051953 (0.0084845)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 0 labels, the pair of policy outputs for 45 and the pair of scores for 45. The gain changed for 45 labels. The winning policy switched strictly for 0. A policy output can include a probability even when the terminal action stays the same.

The extra budget unit from four to five changes no mean advantage. Six units narrow the advantage of stopping after a scoped probe, especially with stale diagnostics. A budget sweep that skips five misses this plateau. Keep probe and check charges separate when assessing real proof workloads.

## Recheck cost saved

Does a denser dependency graph amplify sensitivity to missing links?

The proposal `transitive_invalidation` competes with `direct_invalidation`. Gain is measured in recheck charge plus invalidity penalty per proof. The two gain columns vary `edge_rate`.

| Omission rate | Original 0.62, gain (SE) | Alternate 0.95, gain (SE) |
| --- | --- | --- |
| 0.45 | 0.16299 (0.010754) | 0.28696 (0.013876) |
| 0.3375 | 0.16175 (0.010161) | 0.28201 (0.013144) |
| 0.225 | 0.15508 (0.0096384) | 0.25971 (0.012156) |
| 0.1125 | 0.15248 (0.009331) | 0.25218 (0.0113) |
| 0.0 | 0.14633 (0.008796) | 0.2269 (0.010588) |

The original endpoint change was -0.016667 (0.0090288). The alternative change was -0.060061 (0.012979). Their paired interaction was **-0.043394 (0.0085796)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 489 labels, the pair of policy outputs for 477 and the pair of scores for 477. The gain changed for 365 labels. The winning policy switched strictly for 15. A policy output can include a probability even when the terminal action stays the same.

Restoring missing links makes the policies disagree more frequently, while the value of transitive invalidation falls. The decline is larger with denser imports. Counting extra rechecks alone would fail to capture the balance between avoided invalidity and additional cost.

The two cover panels show these gains in their respective units. Bars represent one paired standard error within a cell. A line joins evaluated settings to guide the eye. It does not specify an interpolation law.

## What is recovery worth?

Let $g$ denote mean gain and $r$ the proposed policy’s mean recovery loss minus the baseline’s. A nonnegative weight $t$ converts recovery units into score units. For this hypothetical tradeoff,

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in [@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score. The weight measures an additional preference and needs a separate justification before practical use.

## How concentrated is a strict lead?

Orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded by

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

Each term is at most its capped part plus the positive excess. Sorting contributions from largest to smallest attains the worst removal. We report the smallest prefix that can erase the lead while retaining at least one label. A zero denotes an initial tie. If every pair favors one policy, no such prefix exists. The bound in [@eq:omitpairs] holds regardless of the probability that a particular pair goes missing.

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 416 | 188 |
| Stress | 490 | 245 |
| Restored | 490 | 248 |

Under stress, the proposed scheduler retains its score advantage after any 489 omissions from 512 paired tasks. The corresponding guarantee for the cache policy covers 244 omissions. The first result concerns the modeled charge for work. It gives no assurance that a particular proof will pass a kernel check.

The accompanying Lean development proves the conditional inequalities and checks recorded comparisons. The proofs do not establish field validity or the appropriateness of any recovery weight.

## Separating useful diagnostics from cheap abstention

The scoped repair policy can gain by removing an unsuitable candidate or by declining a costly attempt. Those mechanisms have different implications for a maintainer who must eventually discharge every obligation. A fair comparison would match the number of attempts across policies, report the fraction of outstanding goals, and charge deferred work when a later build returns to it. If the gain disappears at equal completion rates, the experiment supports a scheduling advantage and leaves the quality of the diagnostic unresolved.

LeanDojo supplies fine-grained premise annotations and programmatic access to proof states [@yang2023leandojo]. A recorded premise provides a starting point for a dependency study. The effect of a library edit can also travel through notation, elaboration or instance resolution. A graph built only from named premises can miss such changes.

For a prospective test, order library revisions by ancestry and reserve later revisions in entire modules. Pin the toolchain and import environment. Apply the same edits to a clean checkout and to a checkout with cached results, then run an exhaustive clean build as the reference. Log the first failing declaration, the dependencies selected for rebuilding, unnecessary checks and failures missed by the cache. Include harmless edits and changes to an indirectly imported instance. A single accepted stale proof that fails the clean check defeats any claim of sound reuse for that edit class, even if the average cost falls. Repeat with complete recorded edges to separate an incomplete graph from an inadequate propagation rule.
