# Transitive proof maintenance

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Transitive proof maintenance

## ModelAnnotation
Does following declared dependencies reduce invalid cached proofs after revisions? Propagate changed imports across the visible dependency graph before scheduling checks. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
semantic_breakage[1,type=float]
revision_manifest[1,type=float]
verification_queue[1,type=float]
outcome[1,type=float]

## Connections
semantic_breakage>revision_manifest
revision_manifest>verification_queue
verification_queue>outcome
semantic_breakage>outcome

## InitialParameterization
nodes=18
edge_rate=0.62
edit_rate=0.2
incompatible_rate=0.58
omission_rate=0.06
check_price=0.32
invalid_penalty=2.0

## Equations
revision_manifest=observe(semantic_breakage)
verification_queue=decide(revision_manifest)
outcome=score(semantic_breakage,verification_queue)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
semantic_breakage=HiddenState
revision_manifest=Observation
verification_queue=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
