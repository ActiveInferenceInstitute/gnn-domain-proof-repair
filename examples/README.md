# Inspect a single world

Run `python3.15 examples/trace.py primary` from the root. The default trace uses the stress setting and seed 60000. It starts with a scoped diagnostic and candidate metadata, then charges for each probe or check before releasing its result.

In [the sequential implementation](../studies/primary/sequential.py), `observe(world, p)` constructs the initial public view. The evaluator calls `play(world, p, arm)` separately for each arm. Each invocation of `decide` receives an independent copy of the public history so far. Each entry in `messages` identifies an action, its head or candidate key and the result released after payment. The evaluator tracks work and stops on a successful check in the current scope. Recovery can depend on an unchecked repair even when the observation and decision do not change. Running the trace uses the same pinned Lean prerequisites as the original study.

The `primary-trace/v2` output includes each arm's observation, decision, score and recovery. Each arm's `inputs` is the SHA-256 digest of its own canonical observation transcript. Its `action` digest uses the original decision encoding. Keep the simulator seed and evaluator outputs outside the policy interface.

## Replay the original ledgers

Use `python3.15 examples/trace.py primary --historical` or `python3.15 examples/trace.py second` to compare the original stress row with the corresponding ledger. The frozen primary observation includes the results of every possible probe and check. Its single shared input hash has a different meaning from the sequential hashes.

The sequential trace is a diagnostic on an existing synthetic world. Registered and native replays still use the frozen implementation. A new prospective result requires a separate dated protocol and draw.
