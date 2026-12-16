"""Policies receive only immutable public observations."""

from dataclasses import dataclass

POLICIES = ("retrieval", "diagnostic")
BEAM_WIDTH = 2


@dataclass(frozen=True, slots=True)
class Suggestion:
    id: str
    dependency: str
    signature: str


@dataclass(frozen=True, slots=True)
class Observation:
    kind: str
    dependency: str | None


@dataclass(frozen=True, slots=True)
class View:
    goal: str
    candidates: tuple[Suggestion, ...]
    observations: tuple[Observation, ...]
    tried: tuple[str, ...]
    calls_used: int
    calls_left: int
    elapsed_wall_ms: float = 0.0


def choose(policy: str, view: View) -> str | None:
    remaining = [item for item in view.candidates if item.id not in view.tried]
    if not view.calls_left or not remaining:
        return None
    if policy == "retrieval":
        return remaining[0].id
    if policy == "diagnostic":
        missing = {
            obs.dependency for obs in view.observations if obs.kind == "unknown_name"
        }
        beam = sorted(remaining, key=lambda item: item.dependency in missing)[:BEAM_WIDTH]
        return beam[0].id
    raise ValueError(f"Unknown policy: {policy}")
