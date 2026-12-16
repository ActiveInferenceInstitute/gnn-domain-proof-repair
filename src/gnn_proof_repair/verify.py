"""Process boundary for fixed Lean theorem harnesses and transitive axiom audits."""

import re
import shutil
import subprocess
from dataclasses import dataclass
from os import environ
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from .diagnostics import IDENTIFIER, classify

TARGET = "repairTarget"
TERM = re.compile(rf"(?:{IDENTIFIER}|[ ()])+")
FORBIDDEN = {"sorry", "sorryAx", "admit", "by", "axiom", "theorem", "def", "unsafe"}
LEAN_ENV = ("LEAN_PATH", "LEAN_SYSROOT", "LEAN_SRC_PATH")
AXIOMS = re.compile(r"'repairTarget' depends on axioms: \[([^\]]*)\]")


@dataclass(frozen=True, slots=True)
class Result:
    state: str
    diagnostic: str
    dependency: str | None
    axioms: tuple[str, ...] = ()
    wall_ms: float = 0.0


def command(toolchain: str, revision: str) -> tuple[str, ...]:
    elan = shutil.which("elan")
    if not elan:
        raise RuntimeError(f"Install the pinned Lean toolchain: {toolchain}")
    installed = subprocess.run(
        [elan, "toolchain", "list"], capture_output=True, text=True, check=True, timeout=5,
    )
    if toolchain not in {line.split()[0] for line in installed.stdout.splitlines() if line.strip()}:
        raise RuntimeError(f"Install the pinned Lean toolchain: {toolchain}")
    environment = dict(environ, ELAN_TOOLCHAIN=toolchain)
    lean = subprocess.run(
        [elan, "which", "lean"], capture_output=True, text=True, check=True, timeout=5,
        env=environment,
    ).stdout.strip()
    cmd = (lean, "-j1")
    version = subprocess.run(
        [*cmd, "--version"], capture_output=True, text=True, check=True, timeout=5,
    ).stdout
    if f"version {toolchain.rsplit(':v', 1)[1]}," not in version or f"commit {revision}," not in version:
        raise RuntimeError("Installed Lean version or revision differs from the frozen toolchain")
    return cmd


def check(
    cmd: tuple[str, ...],
    module: str,
    target: str,
    term: str,
    dependency: str,
    allowed_axioms: frozenset[str],
    timeout_ms: float,
) -> Result:
    """Insert an expression into a pinned theorem."""
    if timeout_ms <= 0:
        return Result("timeout", "timeout", None)
    if not TERM.fullmatch(term) or FORBIDDEN.intersection(re.findall(IDENTIFIER, term)):
        return Result("rejected", "forbidden_term", dependency)
    start = monotonic()
    with TemporaryDirectory(prefix="gnn-lean-") as folder:
        harness = Path(folder) / "Harness.lean"
        harness.write_text(
            f"{module}\n\nset_option autoImplicit false\n\ntheorem {TARGET} {target} :=\n  ({term})\n\n#print axioms {TARGET}\n",
            encoding="utf-8",
        )
        remaining = timeout_ms / 1000 - (monotonic() - start)
        try:
            proc = subprocess.run(
                [*cmd, harness.name], cwd=folder, capture_output=True, text=True,
                timeout=max(0, remaining), check=False,
                env={key: value for key, value in environ.items() if key not in LEAN_ENV},
            )
        except subprocess.TimeoutExpired:
            return Result("timeout", "timeout", None, wall_ms=(monotonic() - start) * 1000)
    elapsed = (monotonic() - start) * 1000
    if elapsed >= timeout_ms:
        return Result("timeout", "timeout", None, wall_ms=elapsed)
    output = proc.stdout + "\n" + proc.stderr
    if proc.returncode:
        reason, culprit = classify(output, dependency)
        return Result("rejected", reason, culprit, wall_ms=elapsed)
    if f"'{TARGET}' does not depend on any axioms" in output:
        axioms = ()
    elif audited := AXIOMS.search(output):
        axioms = tuple(sorted(axiom.strip() for axiom in audited[1].split(",")))
    else:
        return Result("rejected", "missing_axiom_audit", dependency, wall_ms=elapsed)
    if "sorryAx" in axioms or not set(axioms).issubset(allowed_axioms):
        return Result("rejected", "forbidden_axiom", dependency, axioms, elapsed)
    return Result("accepted", "accepted", dependency, axioms, elapsed)
