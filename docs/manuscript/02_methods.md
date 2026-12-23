# Methods

## Design at a glance

Table [-@tbl:design] summarises the two linked studies, their units, policies, information boundaries, and pairing. Study I is the repair-dispatch study over the frozen Lean packet; Study II is the proof-maintenance study over a synthetic dependency graph. Every value in the table is taken from the protocol, design, or evidence records named in the Reproducibility section, and Figure [-@fig:design] presents the same design as a protocol schematic.

| Dimension | Study I: Stale probes and repair abstention | Study II: Transitive proof maintenance |
|:--|:--|:--|
| Research question | How do scope checks and abstention affect repair when a cached diagnostic is stale? | Does following declared dependencies reduce invalid cached proofs after revisions? |
| Unit of analysis | One synthetic world (seed label) scoring a policy's task-level dispatch; unit is net audited repair units per task, higher preferred. | One synthetic world (seed label) scoring a policy's verification queue; unit is recheck charge plus invalidity penalty per proof, lower preferred. |
| Arms and comparator | Comparator `cache_directed`; proposed policy `scoped_probe_stop`. | Comparator `direct_invalidation`; proposed policy `transitive_invalidation`. |
| Information boundary | Policies see the current scope digest, the initial diagnostic with its source scope, and a ranked candidate menu with syntactic heads; each paid probe or check releases its corresponding result to the decision rule, and original terms or mutations are never inputs. The scope-aware arm may buy a current-scope existence probe for a repeated eligible head; a probe cannot accept a repair. | Policies see the declared dependency graph and the observed revision manifest $M$; the evaluator additionally knows incompatible changes $B$ and true breakage. A successful fresh check or repair is assumed to clear a scheduled node. |
| Primary outcome and recovery | Oriented paired gain in net audited repair units per task; recovery is incidence of a missed attainable repair across all tasks, counting unattainable tasks as zero. | Oriented paired gain in reduced recheck charge plus invalidity penalty per proof; recovery is fraction of proof nodes left with invalid cached receipts. |
| Pairing, sample sizes, and uncertainty | Policy outputs are paired on the same world label within each setting; mechanism, stress, and restored settings reuse labels. Registered replication uses 512 fresh labels per setting; independent validation uses a separate 512 labels per study; original public studies use 64 development and 128 mechanism/stress labels. Uncertainty is the Monte Carlo standard error of within-label paired differences. | Same pairing design and sample sizes as Study I: 512 fresh labels per setting in the registered replication, 512 in independent validation, and 64 development plus 128 mechanism/stress labels in the original public studies. |
| Settings and stress manipulation | Base parameters: budget 6, stale rate 0.25, valid inventory 0.82, check cost 2, probe cost 1, reward 1.0, charge 0.12. Mechanism sets stale rate 0.75; stress sets budget 4, stale rate 0.9, valid inventory 0.45; restored returns budget to 6. | Base parameters: 18 nodes, edge rate 0.62, edit rate 0.2, incompatible rate 0.58, omission rate 0.06, check price 0.32, invalidity penalty 2.0. Mechanism sets edge rate 0.95 and omission rate 0.0; stress sets edit rate 0.3, incompatible rate 0.78, omission rate 0.45; restored returns omission rate to 0.0. |
| Frozen audit context | Two authored name-failure cases from the pinned Lean 4 packet (2 modules, 6 target lemmas, and 26 audited expressions: 6 originals, 6 broken proofs, and 14 candidates). Candidate validity and the older-scope diagnostic come from the pre-audit; menu coverage, stale diagnostics, and work charges are modeled. The held-out menu study uses the full six-target packet with 5 work units, at most 2 proof checks, probe cost 1, check cost 2, stale probability 0.8, and interruption probability 0.1. | The same packet supplies context for term audits, but graph nodes, imports, edits, and incompatibility labels are synthetic and do not inherit Lean term names. |

: Design at a glance for the two linked synthetic studies. Parameter values are taken from the protocol and design files; sample sizes count synthetic worlds (labels), not individual proof checks. {#tbl:design}

![Design and evidence-flow schematic for the two linked synthetic studies on the frozen authored Lean packet.](figures/figure-design.png){#fig:design width=94% fig-alt="Protocol schematic. A top box describes the frozen authored Lean 4 packet with 2 modules, 6 target lemmas, and 26 audited expressions. Two middle boxes summarise Study I (cache_directed versus scoped_probe_stop, 512 paired registered labels per setting) and Study II (direct_invalidation versus transitive_invalidation, 18-node synthetic graph), each with its unit, settings, and modeled costs. A bottom box describes the evaluator and paired estimand, the evidence chain, and the simulation boundary."}

## Frozen Lean packet, visibility, and audit gate

The fixture audits, diagnostic ablation, and held-out menu study share the pinned Lean packet described in this section; the paired protocols for Study I and Study II follow below. The extended experiment pre-audits the authored candidate list and an alternative valid expression for each of six goals. The existing loader verifies the fixed corpus and compiler revision. Each candidate audit runs the exact goal in the pinned Lean harness. A scope binds the compiler revision, module bytes, and goal; term identity is separate from scope. An older-scope diagnostic for each rename case is generated by wrapping that module in an extra namespace and checking the unchanged valid expression, so its scope digest is intentionally different. Each scope is length-delimited before hashing.

In the held-out menu study, the development worlds draw from module A and retain one known valid term per menu. The held-out worlds draw from the separately authored module B and assign each menu zero, one, or two audited valid alternatives before shuffling it. In rename worlds, a seeded arm can replace the initial diagnostic with the older-scope diagnostic. Independently addressed draws can interrupt a candidate check; interruption consumes its charge and supplies no proof. The audit packet is cached once per process, and replay exposes an audit only for a charged completed check. The cheap existence probe queries a frozen dependency table derived from the same packet and supplies a current-scope observation. Its unit cost and interruptions are model inputs rather than measured compiler latency.

In the held-out menu study, every scheduler has five work units and at most two proof checks. A check costs two units, and the full scope-aware scheduler can spend one unit to probe a qualified head shared by at least two remaining candidates, but the probe cannot accept a repair. We compare rank-only, unfiltered diagnostic demotion, scope filtering alone, and scope filtering with probes and abstention on known-absent menus. For candidate $c$, the replay gate requires

$$
\begin{aligned}
\mathrm{Accept}(c) &= \mathrm{CompletedCheck}(c)
\ \wedge\ \mathrm{ScopeMatch}(c)
\ \wedge\ \mathrm{TermMatch}(c) \\
&\quad \wedge\ \mathrm{KernelSuccess}(c)
\ \wedge\ \mathrm{EmptyAxiomAudit}(c).
\end{aligned}
$$ {#eq:audited-acceptance}

In Equation [-@eq:audited-acceptance], the receipt identifies the candidate and the exact term, and a probe result does not serve as a receipt. In this held-out study, primary scores count audited repairs within both caps, and the secondary measure is work to acceptance with six assigned to an unresolved world; paired differences are averaged across development seeds 1000–1063 and held-out seeds 50000–50127.

::: {#prop:proof-v2-provenance .proposition title="Current-scope evidence and audited acceptance"}
Filtering foreign-scope marks leaves only current-scope exclusions, which is equivalent to masking those foreign marks. An accepting trace contains an exact current-scope verified receipt with the required term identity and an empty axiom list.
:::

The Lean proof of [@prop:proof-v2-provenance] treats equality of declared identities and verifies the dispatch and acceptance rules. It does not prove that hashes are injective or replace the compiler check.

Two core-only Lean modules each supply an absent-name case, a type mismatch, and a reversed application. Targets are propositional sequents written as Lean theorem headers. The same environment checks the retained original, the controlled mutation, and every candidate. For example, one missing-name case has target `(p q : Prop) (h : p) : Or p q`. An application of an absent head name produces the first diagnosis. Two ranked candidates retain that head name, and a third uses the declared introduction lemma.

The evaluator reads the inputs for the selected problem and keeps the original term, mutation, and candidate expressions private. Policies receive only the goal header, candidate IDs with dependency labels and signature summaries, observations, consumed and remaining calls, and elapsed wall time. The candidate labels are supplied by the fixture inventory. The absence of a field in the immutable public view can be tested by injecting a private name into its constructor. The check dispatcher looks up a selected candidate ID after the policy returns.

Let $r(c)$ be the initial rank of candidate $c$, $d(c)$ its declared leading dependency, and $H_t$ the set of absent names identified through step $t$. The retrieval policy minimizes $r(c)$ among untried candidates. For diagnostic reranking, we define

$$
k_t(c) = \left(\mathbf{1}\{d(c) \in H_t\}, r(c)\right).
$$ {#eq:diagnostic-rank}

The diagnostic policy retains the first two untried candidates ordered lexicographically by $k_t(c)$ in Equation [-@eq:diagnostic-rank] and checks the head. Both policies preserve retrieval rank for ties and have identical access to candidate signatures. Unknown messages with no named dependency add no usable evidence, and type errors do not alter the penalty. The two-entry frontier affects the representation of candidate ordering, and choosing its head yields the same decision as greedy selection over the full ordering.

Each episode starts with $b_0=8$ checks and evolves as $b_{t+1}=b_t-1$ for a dispatched check. The independent wall deadline is 120,000 ms and each check is capped at 15,000 ms, limited further by the episode time remaining. Both policies receive the compiled initial diagnostic before the metered episode. A wall abort is a terminal timeout.

The checker inserts the candidate expression into a fresh source harness containing the pinned theorem declaration. The expression grammar prevents the candidate from rewriting the surrounding declaration. After a successful Lean invocation, the transitive axiom audit of the fixed theorem must be empty. A missing audit, unauthorized axiom, or occurrence of a placeholder in the audited dependency closure rejects the candidate. A secret original expression is unnecessary for deciding acceptance.

For policy $\pi$ and fixture $i$, let $Y_{i,\pi}=1$ denote acceptance and $N_{i,\pi}$ denote charged checks through the episode terminal result. The reported repair count and check total in Equation [-@eq:aggregate-counts] are

$$
R_\pi=\sum_i Y_{i,\pi},
\qquad
C_\pi=\sum_i N_{i,\pi}.
$$ {#eq:aggregate-counts}

Cost to success sums $N_{i,\pi}$ over accepted cases only. The paired comparison counts differences $N_{i,\mathrm{retrieval}}-N_{i,\mathrm{diagnostic}}$ for each case and retains terminal outcomes for both policies. The scorer independently validates public and evaluator alignment and reconstructs check and acceptance counts.

For each integer call ceiling from one through eight, we charge the smaller of the ceiling and the recorded number of calls. A repair counts only if Lean accepted the candidate on or before the ceiling; timeouts and other terminal failures remain non-repairs with their charged calls included. Each fixture contributes one paired outcome, classified as repaired by both policies, only one policy, or neither. This prefix calculation keeps the wall limits and observed dispatch order fixed. Both schedulers rank candidates by fixed inputs and the observed diagnostics, so a smaller positive call allowance changes the stopping point without changing the next candidate.

We separate two further features of the design. The rank control enumerates every permutation of the candidate list within each theorem, and the information control masks the initial compiler message while still revealing the result of every paid check. Let $P_i$ be the permutations for theorem $i$ and $N_{i,\pi}(p)$ the calls to its accepted term under order $p$. We average within theorem before adding costs, as in Equation [-@eq:permutation-average].

$$
\bar C_\pi = \sum_i \frac{1}{\lvert P_i\rvert} \sum_{p\in P_i} N_{i,\pi}(p).
$$ {#eq:permutation-average}

Retrieval reached the end of every original list before acceptance, so every earlier term failed and the final term passed. The replay uses these known outcomes and calls the actual scheduler with reordered public labels. It models failures on the shared absent head as unknown names and other failures as type errors, assuming no timeout and no change of environment. Original identifiers encode retrieval rank, and the last candidate always succeeds in this inventory. The permutation replay replaces identifiers with positions in the displayed order before each call; only the evaluator maps a returned position to its original candidate. Neither policy ranks by candidate suffixes. These checks compare two fixed schedulers on known examples and cannot establish blind generalization.

### Stale namespace, rank, and observation controls

A diagnostic can be accurate for a namespace that no longer matches the checker. We restrict this stress test to the two missing-name inventories, with one accepted term in each. Fresh and masked arms use either the original diagnostic or a withheld initial message. To obtain the stale initial message, we enclose the current fixture declarations in an extra namespace and check the otherwise valid term using its original namespace path. This produces an authentic unknown-name diagnostic for a currently available dependency. We inject it only as the initial observation; all later diagnostics and all candidate success labels come from the unchanged current module and frozen goal. The matched comparison enumerates each retrieval permutation at budgets of one, two, and three checks. The namespace intervention neither changes the proposals nor supplies a repair to the scheduler.

::: {#prop:stale-demotion .proposition title="A false missing-name mark can lose the first call"}
For a two-candidate list with an accepted term ranked first and a rejected term second, the stable demotion rule selects the rejected term if only the accepted dependency is marked missing. With no such mark the rule selects the first term.
:::

In [@prop:stale-demotion], the candidates stay fixed and the diagnostic changes only their order. The Lean statement checks the first action of the corresponding depth-one policy tree. The live audit supplies the candidate acceptance labels separately, which lets the multi-candidate replay expose a budget penalty without changing which terms the kernel accepts.

::: {#prop:stale-mark-inert .proposition title="Stale-only marks leave first dispatch unchanged"}
Suppose the stable demotion rule ranks candidates by retrieval order, moving a candidate behind its peers only when its leading dependency is marked missing. If every cached missing-name message carries a scope other than the current one, then filtering those marks removes all exclusions and the first dispatched candidate equals the candidate selected when every initial mark is withheld.
:::

[@prop:stale-mark-inert] is the dispatch-side counterpart of [@prop:stale-demotion]: stale marks may be inert when they are filtered, but a false current mark is not. Both statements concern ordering only; neither certifies that the selected candidate will pass verification.

::: {#def:verified-prefix .definition title="Verified repair prefix"}
Given a pinned goal, a candidate list, and budget $b$, a search prefix is successful if the first $b$ candidate checks contain a term accepted in the fixed Lean harness with the allowed transitive axioms. The checker rejects modified goal inputs before replay, and the arm sees the public diagnostics only when its observation rules allow them.
:::

We compile the original, the broken expression, and every candidate separately through the existing harness. The resulting table records approval or rejection, classified diagnostics, dependencies, and the transitive axiom audit. An outcome that times out during this construction invalidates the replay. The checker runs with the pinned Lean revision in a clean directory. Runtime measurements are omitted because the extension estimates performance at fixed numbers of calls.

For every permutation of each candidate list, the same diagnostic ranking policy runs under four observation rules. It may see neither diagnostic stream, only the initial diagnostic, only later feedback, or both. The first ablation acts as a retrieval-order control because the ranking function, with no missing dependency marked, preserves the input order. Later feedback comes from the audited result of the candidate actually selected by that arm. Histories reset for each run. For arm $a$, let $V_{q,\sigma,a}(b)$ be the indicator of a successful prefix under [@def:verified-prefix] for problem $q$ and order $\sigma$. The equally weighted problem average is

$$
S_a(b) = \frac{1}{Q}\sum_{q=1}^{Q}
           \frac{1}{|\Pi_q|}\sum_{\sigma\in\Pi_q}V_{q,\sigma,a}(b),
$$ {#eq:verified-prefix-share}

where $\Pi_q$ is the set of permutations for that problem in Equation [-@eq:verified-prefix-share]. Thus a three-candidate problem receives the same aggregate weight as a two-candidate problem. We report both module-specific values of Equation [-@eq:verified-prefix-share] and the pooled result. This is a complete enumeration within fixtures, with no stochastic standard error over orders.

An auxiliary binary model separates the value of deciding *when* to read from the value of a particular domain policy. The first opportunity uses the repeat channel conditional on the original positive signal, and the last uses the fresh channel. The state persists. An unavailable report is observed, whereas skipping yields no signal. Let $b$ be the predicted probability of the first state at the final opportunity, $H$ binary entropy in nats, and $c$ the price of the final reading. If $b_y$ denotes the posterior after observing $y$, the minimum expected terminal loss in Equation [-@eq:terminal-value] is

$$
V(b)=\min\left\{H(b),\ c+\sum_{y:\,p(y)>0}p(y)H(b_y)\right\}.
$$ {#eq:terminal-value}

The acquisition sweep compares buying the first reading with skipping it, adding the first fee only on purchase. It integrates over all possible reports and propagates each posterior through the transition before evaluating $V(b)$ in Equation [-@eq:terminal-value]. A fixed schedule commits to both decisions at the outset. Independent enumeration of hidden paths checks the solution for every fee pair. Both fees scale together over multipliers from zero to eight times their base values.

## Study I: Stale probes and repair abstention protocol

Study I compares cache-directed dispatch with scope-aware exclusion, bounded probing, and abstention on synthetic worlds drawn from the two authored name-failure cases, one in each module. Each task exposes the current scope, an initial diagnostic with its source scope, and a ranked candidate menu with syntactic heads; candidate validity and the older-scope diagnostic come from the frozen Lean audit. The comparator `cache_directed` applies the initial missing-name mark without checking its source scope, while `scoped_probe_stop` uses that mark only when its scope matches the current scope. Both policies treat later paid unknown-name observations from the current scope as exclusions. If a repeated eligible head could consume multiple checks, the proposed policy can spend one work unit on a current-scope existence probe before checking a candidate; the probe cannot accept a repair. It abstains when every available head is excluded or the work budget is exhausted. Each action releases only its corresponding observation, and acceptance requires a successful receipt in the current scope.

For a policy decision, the per-task outcome is the net utility

$$
U=R\,\mathbf 1\{\mathrm{current\ verified\ repair}\}
-\lambda\,(c_p N_p+c_c N_c),
$$ {#eq:repair-utility}

where $R$ is the repair reward, $\lambda$ is the per-work-unit charge, $c_p$ and $c_c$ are the work costs of a probe and a check, and $N_p$ and $N_c$ count probes and checks. The score in Equation [-@eq:repair-utility] therefore separates successful repairs from the modeled cost of obtaining them. The recovery endpoint is incidence of a missed attainable repair across all tasks, counting unattainable tasks as zero. Mechanism raises the stale rate to 0.75; stress sets the budget to 4, the stale rate to 0.9, and the valid inventory to 0.45; the restored setting returns the budget to 6.

## Study II: Dependency-aware maintenance protocol

A proof may need renewed verification after a change to imported material even when its own source text is untouched. Study II compares direct invalidation with transitive invalidation in a synthetic build graph. A separate check audits the accepted Lean terms, and their names do not determine simulated dependencies, actions, or losses. The model examines scheduling after a revision ledger is available and assumes that a successful fresh check or repair clears cached invalidity for a scheduled node.

::: {#def:dependency-maintenance .definition title="Dependency closure and invalidation queues"}
Let $G=(V,E)$ be a finite acyclic directed proof graph with $n=\lvert V\rvert$ nodes, where $(u,v)\in E$ means that proof $v$ imports $u$. For $S\subseteq V$, let $\mathrm{cl}(S)$ be the least set containing $S$ and closed under reverse edges, so that $\mathrm{cl}(S)=S\cup\{v\in V:\text{some }s\in S\text{ has a directed path to }v\}$. Let $M$ be the set of changes recorded in the visible revision manifest and $B$ the set of incompatible changes known to the evaluator; $B$ need not be a subset of $M$ when manifest omissions occur. Direct invalidation queues $M$ and its immediate dependents, while transitive invalidation queues $\mathrm{cl}(M)$. Both policies observe only $G$ and $M$.
:::

The simulated proof graph is acyclic, so each node can depend on earlier nodes. An edit can be compatible or incompatible with existing proof receipts, and some edits are absent from the observed manifest. The policies see declared dependencies and the observed set of changed nodes $M$, whereas the evaluator knows the incompatible changes $B$. For a verification queue $Q$, preventive work and unresolved invalidity contribute the per-proof loss in Equation [-@eq:maintenance-loss], where $c$ is the check price and $\lambda$ the penalty per retained invalid receipt:

$$
L(Q)
=
\frac{c\,\lvert Q\rvert+\lambda\,\lvert \mathrm{cl}(B)\setminus Q\rvert}{n}.
$$ {#eq:maintenance-loss}

Equation [-@eq:maintenance-loss] gives the per-proof loss for the verification queue $Q$ produced by either rule in [@def:dependency-maintenance]. Both arms share the same penalty per retained invalid receipt and cost per node checked.

The matched mechanism condition makes the graph denser and the revision manifest complete. The stress condition makes incompatible edits more common while omitting more manifest entries. Transitive invalidation should find additional affected nodes along longer paths, at the cost of rechecking descendants of compatible edits. An incomplete manifest can leave stale proofs unchecked in either arm. The residual fraction of invalid receipts quantifies this failure directly.

The packet establishes validity of individual terms in the separate diagnostic study, while the downstream graph, semantic changes, and recheck outcomes are stipulated. A validation study would collect immutable pairs of adjacent Lean revisions with build manifests and check all affected declarations against the newer revision. End-to-end rebuilds would provide a reference for missed invalidations, with wall-clock work and dependency depth recorded for both policies.

## Shared paired estimation and independent validation protocol

The validation protocol separates aims, data-generating mechanisms, estimands, methods, and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the earlier study.

::: {#def:paired-estimand .definition title="Paired simulation estimand"}
For each synthetic world $i$ and condition $c\in\{\mathrm{mechanism},\mathrm{stress},\mathrm{restored}\}$, let $g_{ic}$ denote the study-specific paired difference between the proposed and comparator policies, oriented so that positive values favor the proposed policy. In a fixed condition the estimand is the mean of $g_{ic}$; for a contrast between conditions it is the mean within-label change. Monte Carlo standard errors are computed from the empirical variance of the corresponding within-label differences. Settings reuse labels, so comparisons across settings are dependent and are not treated as independent samples; these estimands describe the specified simulator rather than a population of real repositories.
:::

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so that a positive benefit is positive. Each label is reused across the mechanism, stress, and restored conditions. The unit of uncertainty is the paired world. For $n=512$ labels, we estimate the change in effect and its Monte Carlo variance in Equation [-@eq:paired-estimand], consistent with [@def:paired-estimand]:

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:paired-estimand}

This estimator retains within-label dependence. Differences between settings can combine several changes to the world law. Sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation.

## Article and software controls

The versioned GNN reader [@gnnsoftware], ontology export [@ontologyvfive], and finite-law routines [@fepsoftware] are authenticated locally. A valid graph can still omit a causal dependency. The Lean module `formal/Domain.lean` states the assumptions of the mathematical results, including the receipt audit, stale-scope filtering, and queue-invariance identities. Its proofs cover the stated identities and implications. Simulation accuracy, implementation fidelity, and correspondence with observations require separate checks.

The separate comparison of experiments [@blackwell1953] prices a degraded report for logarithmic prediction in nats. Policy rankings under other losses require their own evaluation. The formal notes in `formal/README.md` document the derivations and separate proofs. The implementation of each control remains in this repository. A local rendering environment and the separate proof environment are required only for those additional checks.
