# Stale probes and repair abstention

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Stale probes and repair abstention

## ModelAnnotation
How do scope checks and abstention affect repair when a cached diagnostic is stale? Match diagnostic scope before exclusion, run bounded fresh existence probes, and stop if every head is excluded. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
valid_candidate[1,type=float]
probe_and_check_messages[1,type=float]
repair_schedule[1,type=float]
outcome[1,type=float]

## Connections
valid_candidate>probe_and_check_messages
probe_and_check_messages>repair_schedule
repair_schedule>outcome
valid_candidate>outcome

## InitialParameterization
stale_rate=0.25
valid_inventory=0.82
budget=6
probe_cost=1
check_cost=2
charge=0.12
reward=1.0

## Equations
probe_and_check_messages=observe(valid_candidate)
repair_schedule=decide(probe_and_check_messages)
outcome=score(valid_candidate,repair_schedule)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
valid_candidate=HiddenState
probe_and_check_messages=Observation
repair_schedule=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
