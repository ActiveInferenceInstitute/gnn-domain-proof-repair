# Sequential diagnosis of frozen Lean proof failures

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Sequential proof repair

## ModelAnnotation
One fixed synthetic failure per theorem. Module, goal and candidate inventory
are observed contexts. A Lean diagnostic opens each episode. Further observed
diagnostics follow dispatched checks. The evaluator holds the mutation class,
original term, candidate expressions and transitive axiom checks.

## StateSpaceBlock
s[3,type=int]
m[2,type=int]
o[8,type=int]
a[2,type=int]
b[9,type=int]
D[3,type=float]
B[3,3,type=float]

## Connections
D>s
s>B
s>o
m>o
a>o
a>b
o>a
b>a

## InitialParameterization
D=[0.3333333333333333,0.3333333333333333,0.3333333333333333]
b=8

## Equations
s_axis=[name,type,order]
m_axis=[RepairA,RepairB]
o_axis=[unknown_name,type_mismatch,other_error,forbidden_term,forbidden_axiom,missing_axiom_audit,accepted,timeout]
a_axis=[check_candidate,stop]
b_axis=[0,1,2,3,4,5,6,7,8]
B=identity(3)
b_next=b-1 when a=check_candidate
b_next=b when a=stop
o_initial=classify(LeanCheck(m,target,broken))
o_next=classify(LeanCheck(m,target,candidate,remaining_wall_ms))
retrieval=first_untried_in_retrieval_order
diagnostic=head_of_width_two_ranked_by_absent_dependency_then_retrieval_rank
stop=accepted or timeout or exhausted_budget or exhausted_candidates

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=8

## Footer
The balanced fixture prior describes the constructed cases. The policies do
not estimate a posterior from it. The independent wall deadline is measured
in milliseconds. A charged check can include a syntax rejection or a timeout.
The frozen failure and module are linked to fixture validation in domain.py.
The action and observation axes bind to policy.py, diagnostics.py and verify.py.
The budget axis and clocks bind to load and episode dispatch in domain.py,
with wall time enforced by verify.py. The initial diagnostic is outside the
policy clock. The immutable public view binds to View in policy.py.
