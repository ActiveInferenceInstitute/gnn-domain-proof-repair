"""Run the bounded Lean repair comparison and write separate evidence traces."""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from gnn_proof_repair.domain import encode, simulate  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.strip()
    status = subprocess.run(
        ["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout
    public, evaluator = simulate(args.config, args.seed, {"revision": head, "dirty": bool(status)})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    private_path = args.output.with_suffix(".evaluator.json")
    if args.output.resolve() == private_path.resolve():
        parser.error("Choose a public output name without an evaluator suffix")
    private_path.write_bytes(encode(evaluator))
    args.output.write_bytes(encode(public))
    print(f"{len(public['episodes'])} episodes written to {args.output}; evaluator at {private_path}")


if __name__ == "__main__":
    main()
