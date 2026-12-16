# Lean proof repair

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Lean proof repair

## ModelAnnotation
A suggested replacement lemma is sufficient for this proof step, or it is not. A retrieval signal favored it. R is another ranking with shared premises. F is an isolated partial elaboration probe with possible timeout. The full theorem still requires kernel checking. No theorem is executed here.
One decision conditioned on a previous positive. State order is yes, no.
Report order is positive, negative, unavailable. Action order is repeat (R), fresh (F), stop.
The state prior is already conditional on the first report. Do not count that report again.
All numbers are synthetic. The Python reference implements this bounded procedural likelihood.

## StateSpaceBlock
s[2,type=float]
u[3,type=int]
o[3,type=int]
A[3,2,3,type=float]
B[2,2,type=float]
C[3,type=float]
D[2,type=float]
E[3,type=float]
K[3,type=float]
G[3,type=float]
q_pi[3,type=float]

## Connections
s>A
u>A
A>o
D>s
s>B
C>G
K>G
A>G
D>G
G>q_pi
E>q_pi
q_pi>u

## InitialParameterization
prior_yes=0.56
repeat_yes=0.76
repeat_no=0.24
repeat_missing=0.13
fresh_yes=0.97
fresh_no=0.03
fresh_missing=0.21
copy_probability=0.8
repeat_cost=0.014
fresh_cost=0.052
precision=12.0

## Equations
D = [prior_yes, 1-prior_yes]
B = identity(2)
C = log([1/3,1/3,1/3])
E = [1/3,1/3,1/3]
K = [repeat_cost, fresh_cost, 0]
channel(p,m) = [(1-m)*p,(1-m)*(1-p),m]
A[:,s,R] = copy_probability*[1,0,0]+(1-copy_probability)*channel(repeat_s,repeat_missing)
A[:,s,F] = channel(fresh_s,fresh_missing)
A[:,s,stop] = [0,0,1]
Q(o|u) = sum_s D(s)*A[o,s,u]
I(u) = H[Q(o|u)]-sum_s D(s)*H[A[:,s,u]]
G(u) = K(u)-I(u)
q_pi = softmax(log(E)-precision*G)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
s=HiddenState
u=Action
o=Observation
A=LikelihoodMatrix
B=TransitionMatrix
C=LogPreferenceVector
D=PriorOverHiddenStates
E=Habit
K=ActionCost
G=ExpectedFreeEnergy
q_pi=PolicyPosterior

## Footer
One-step information seeking with explicit sampling costs in nats. A common log(3) preference cost cancels. The report is conditional on the chosen action. This file requires the supplied binding.
