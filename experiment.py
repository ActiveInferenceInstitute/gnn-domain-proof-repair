"""Run the bounded Lean repair comparison and write separate evidence traces."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from gnn_proof_repair import domain  # noqa: E402


class _PilotConfig(Path):
    """Validate the exact bytes the registered loader reads, without reopening the file."""

    def read_bytes(self) -> bytes:
        raw = super().read_bytes()
        config = json.loads(raw)
        budget = config.get("check_budget") if isinstance(config, dict) else None
        if type(budget) is not int or budget != 8:
            raise ValueError("check_budget must be the JSON integer 8")
        return raw

    def with_segments(self, *segments) -> Path:
        # Derived paths such as the problem inventory and Lean modules are ordinary files.
        return Path(*segments)


def load(config_path: Path) -> tuple[dict, str, list[dict], dict[str, str], str]:
    """Inspect the v1 pilot with an integer check budget and no compiler calls."""
    return domain.load(_PilotConfig(config_path))


def simulate(config_path: Path, seed: int, execution: dict | None = None) -> tuple[dict, dict]:
    """Run the same validated pilot through the registered simulator."""
    return domain.simulate(_PilotConfig(config_path), seed, execution)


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
    private_path.write_bytes(domain.encode(evaluator))
    args.output.write_bytes(domain.encode(public))
    print(f"{len(public['episodes'])} episodes written to {args.output}; evaluator at {private_path}")


if __name__ == "__main__":
    main()
