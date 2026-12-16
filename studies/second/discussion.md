## Dependency-aware maintenance of cached proof receipts

A proof may need renewed verification after a change to imported material even when its own source text is untouched. This experiment compares direct invalidation with transitive invalidation in a synthetic build graph. A separate check audits the accepted Lean terms. Their names do not determine simulated dependencies, actions or losses. The model examines scheduling after a revision ledger is available. It assumes that a successful fresh check or repair clears the cached invalidity for a scheduled node.

The simulated proof graph is acyclic and each node can depend on earlier nodes. An edit can be compatible or incompatible with existing proof receipts. Some edits are absent from the observed manifest. The policies see declared dependencies and the observed set of changed nodes $M$. The evaluator knows the incompatible changes $B$. Let $\mathrm{cl}(S)$ include the starting nodes and every node that transitively depends on them. For a verification queue $Q$, preventive work and unresolved invalidity contribute

$$
L(Q)
=
\frac{c\,\lvert Q\rvert+\lambda\,\lvert \mathrm{cl}(B)\setminus Q\rvert}{n},

$$
where $n$ is the number of proof nodes. Direct invalidation queues $M$ and its immediate dependents. Transitive invalidation queues $\mathrm{cl}(M)$. Both arms share the same penalty per retained invalid receipt and cost per node checked.

The matched mechanism condition makes the graph denser and the revision manifest complete. The stress condition makes incompatible edits more common while omitting more manifest entries. Transitive invalidation should find additional affected nodes along longer paths, at the cost of rechecking descendants of compatible edits. An incomplete manifest can leave stale proofs unchecked in either arm. The residual fraction of invalid receipts quantifies this failure directly.

The packet establishes validity of individual terms in the separate diagnostic study, while the downstream graph, semantic changes, and recheck outcomes are stipulated. A validation study would collect immutable pairs of adjacent Lean revisions with build manifests and check all affected declarations against the newer revision. End-to-end rebuilds would provide a reference for missed invalidations, with wall-clock work and dependency depth recorded for both policies.
