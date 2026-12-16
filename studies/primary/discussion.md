## Stale diagnostic probes and justified abstention

A missing-name message describes the environment in which it was produced. During Lean proof repair, a message from another environment can demote the current repair, even when the old diagnostic was accurate in its own scope. This experiment replays the two name-failure cases in the authored repair packet. Candidate validity and the historical missing-name messages come from the existing pinned Lean audits. Probe charges, check charges, menu coverage, and the work budget are modeled.

A task exposes the current scope, an initial diagnostic with its source scope, and a ranked candidate menu with syntactic heads. A cached diagnostic in the baseline can demote a head regardless of its source scope. The scope-aware arm treats exclusions as current only when the scope matches. If a repeated eligible head could consume multiple checks, the scope-aware arm can pay for a current existence probe before checking a candidate. It stops when all available heads are excluded or work is exhausted. Each release follows its corresponding action. Acceptance requires a successful receipt in the current scope. The simulation assigns value

$$
U=R\,\mathbf 1\{\mathrm{current\ verified\ repair}\}
-\lambda\,(c_p N_p+c_c N_c),

$$
where $R$ is the repair reward, $c_p$ and $c_c$ are the recorded charges, and $N_p$ and $N_c$ count probes and checks.

The matched comparison varies cache staleness, repair availability, and budget. Scope-aware exclusion should preserve viable candidates after misleading cached messages. Abstention should reduce work for exhausted menus, while probes incur a charge even when a later check still fails. Missed attainable repairs separate an early stop with an available repair from a stop on a menu with no repair.

Only candidate terms and historical variants already present in the pinned packet enter this study. Empirical validation would replay published Lean migration commits with exact environment and goal digests. A preregistered policy comparison could independently record real name-lookup latency, check time, candidate coverage, and verified outcomes across projects.
