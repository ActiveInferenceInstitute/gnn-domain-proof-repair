# Developer guide

[Project entry](../README.md) · [Codex handoff](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

Run the offline gate with `sh run.sh` on Python 3.12 or later. Use `uv run --frozen --offline python -m unittest discover -s tests` for a locked environment. No credentials, network or sibling clone are required. The initial scope is an offline research control. No public release or independent replication has been certified.

The offline gate includes real Lean kernel checks. Make the toolchain pinned in `lean-toolchain` available to Elan before running the gate. There is no Python package dependency or Mathlib import. Use [the root quickstart](../README.md) to generate public and evaluator traces and score them separately. The [methods](methods.md) describe fixture mutation, trace order, visibility, costs and wall censoring. The original GNN v1 reference remains a separate regression control.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
