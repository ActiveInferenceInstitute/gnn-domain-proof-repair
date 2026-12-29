# Developer guide

[Project entry](../README.md) · [Proof repair API](api/index.md) · [Contribute](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

Run the offline checks from the root with `PYTHON=python3.15 sh run.sh check` and `PYTHON=python3.14 sh run.sh check`. Git and a POSIX shell are required. The reference path works from this checkout alone. See [the paper](../paper/gnn-domain-proof-repair.pdf) and [the build guide](manuscript/README.md) for the separate rendering prerequisites. The [study descriptions](../studies/synthesis.md) explain the paired comparisons. Use `--sample` to select the dataset independently of the backend. The original control and its fixtures are documented below.

The offline gate includes real Lean kernel checks. Make the toolchain pinned in `lean-toolchain` available to Elan before running the gate. There is no Python package dependency or Mathlib import. Use [the root quickstart](../README.md) to generate public and evaluator traces and score them separately. The [methods](methods.md) describe fixture mutation, trace order, visibility, costs and wall censoring. The original GNN v1 reference remains a separate regression control.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
