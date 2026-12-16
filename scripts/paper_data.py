"""Regenerate all manuscript measurements from real Lean and the independent scorer."""

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]

from score_domain import score  # noqa: E402

from gnn_proof_repair.domain import encode, simulate  # noqa: E402

TITLE = "Dependency-aware checking for bounded Lean proof repair"
POLICIES = ("retrieval", "diagnostic")
POLICY_LABELS = ["Retrieval", "Diagnostic"]
CLASSES = ("name", "type", "order")
BUDGET_SLICES = (1, 2, 3, 8)


def panel(title: str, unit: str, labels: list[str], values: list[int], caption: str) -> dict:
    return dict(title=title, unit=unit, labels=labels, values=values, caption=caption)


def main() -> None:
    public, evaluator = simulate(ROOT / "fixtures" / "small.json", 17)
    scored = score(public, evaluator)
    rows = scored["episodes"]
    summary = scored["policy"]
    controls = evaluator["controls"].values()
    unknown_dispatches = Counter(
        episode["policy"]
        for episode in public["episodes"]
        for event in episode["events"]
        if event.get("observation", {}).get("kind") == "unknown_name"
        and any(
            obs == event["observation"] for obs in event["pre_action"]["observations"]
        )
    )
    class_totals = {
        kind: {
            policy: sum(
                row["checks"] for row in rows
                if row["failure"] == kind and row["policy"] == policy
            )
            for policy in POLICIES
        }
        for kind in CLASSES
    }
    coverage = [
        sum(
            row["terminal"] == "accepted" and row["checks"] <= budget
            for row in rows if row["policy"] == policy
        )
        for budget in BUDGET_SLICES for policy in POLICIES
    ]
    retrieval, diagnostic = (summary[policy] for policy in POLICIES)
    output = {
        "schema": "gnn-proof-repair/pilot-v1",
        "title": TITLE,
        "short": "Bounded Lean proof repair",
        "question": "Can a compiler diagnostic save checks when candidate Lean repairs share a missing premise?",
        "findings": (
            f"Both policies repaired all {retrieval['episodes']} constructed cases, and the "
            f"diagnostic policy used {diagnostic['checks']} checks to the retrieval policy's "
            f"{retrieval['checks']}."
        ),
        "limits": "The fixtures are small core Lean propositions with deliberately supplied candidates and no historical migrations.",
        "seed": public["seed"],
        "config_sha256": public["config_sha256"],
        "model_sha256": public["model_sha256"],
        "evaluator_public_sha256": evaluator["public_sha256"],
        "lean_revision": public["lean_revision"],
        "mathlib_revision": public["mathlib_revision"],
        "budgets": public["budgets"],
        "controls": {
            "originals_accepted": sum(item["original_check"]["state"] == "accepted" for item in controls),
            "broken_rejected": sum(item["broken_check"]["state"] == "rejected" for item in controls),
            "starting_diagnostics": dict(Counter(item["broken_check"]["diagnostic"] for item in controls)),
        },
        "policy": summary,
        "calls_by_class": class_totals,
        "repeated_absent_dependency": {policy: unknown_dispatches[policy] for policy in POLICIES},
        "coverage_by_call_budget": {
            str(budget): dict(zip(POLICIES, coverage[index:index + 2], strict=True))
            for index, budget in zip(range(0, len(coverage), 2), BUDGET_SLICES, strict=True)
        },
        "episodes": rows,
        "panels": [
            panel("Checks across matched problems", "checks", POLICY_LABELS,
                  [summary[policy]["checks"] for policy in POLICIES],
                  "The diagnostic policy completed the matched repair set with fewer candidate checks."),
            panel("Checks saved by failure class", "checks", ["Name", "Type", "Order"],
                  [class_totals[kind]["retrieval"] - class_totals[kind]["diagnostic"] for kind in CLASSES],
                  "The reduction in checks is concentrated in name failures."),
            panel("Repairs within each policy budget", "repairs",
                  [f"{label} {budget}" for budget in BUDGET_SLICES for label in POLICY_LABELS],
                  coverage,
                  "Both policies repaired every problem by the third check, and the diagnostic policy reached that total after two."),
            panel("Repeated absent-premise checks", "checks", POLICY_LABELS,
                  [unknown_dispatches[policy] for policy in POLICIES],
                  "The retrieval policy repeated an already observed unknown-name diagnostic on the same dependency."),
        ],
    }
    target = ROOT / "evidence" / "pilot.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(encode(output))
    print(f"{len(rows)} audited episodes; {retrieval['checks']} retrieval checks; {diagnostic['checks']} diagnostic checks")


if __name__ == "__main__":
    main()
