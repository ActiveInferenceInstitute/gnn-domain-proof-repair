"""Render the graphical abstract, evidence plates, and registered figures from JSON."""

from __future__ import annotations

from fractions import Fraction
import json
from pathlib import Path
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from PIL import Image
import yaml

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/manuscript"
FIG = PAPER / "figures"

INK = "#102d42"
MUTED = "#465d70"
RULE = "#ccd7de"
PURPLE = "#613AA0"
PURPLE_LIGHT = "#E9DDF7"
TEAL = "#0E7490"
TEAL_LIGHT = "#DDF1F5"
AMBER = "#B45309"
AMBER_LIGHT = "#FBEFD9"
GRAY = "#5b6f80"
WHITE = "#ffffff"


def load(rel: str):
    return json.loads((ROOT / rel).read_bytes())


def setup():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": RULE,
            "axes.linewidth": 0.9,
            "figure.facecolor": WHITE,
            "axes.facecolor": WHITE,
            "savefig.facecolor": WHITE,
            "legend.frameon": False,
            "grid.color": "#dbe4e8",
            "grid.linewidth": 0.8,
        }
    )


def save(fig, name: str):
    path = FIG / name
    fig.savefig(path, dpi=fig.get_dpi(), facecolor=WHITE)
    plt.close(fig)
    with Image.open(path) as im:
        im.convert("RGB").save(path)


def clean_alt(s: str) -> str:
    return s.replace('"', "'").replace("\n", " ")


def image_line(caption: str, filename: str, label: str, alt: str, width: str) -> str:
    return f'![{caption}](figures/{filename}){{#{label} width={width} fig-alt="{clean_alt(alt)}"}}'


def header(fig, left: str, right: str, title: str, subtitle: str, accent: str = PURPLE):
    fig.add_artist(
        Line2D([0.04, 0.96], [0.974, 0.974], color=accent, lw=3.2, transform=fig.transFigure)
    )
    fig.text(0.042, 0.942, left, color=accent, fontsize=10.5, weight="bold")
    fig.text(0.958, 0.942, right, ha="right", fontsize=9.8, family="DejaVu Sans Mono", color=INK)
    fig.text(0.042, 0.878, title, fontsize=19.5, weight="bold", color=INK)
    fig.text(0.042, 0.828, subtitle, fontsize=10.2, color=accent)


def footnote(fig, text: str, y: float = 0.045):
    fig.text(0.042, y, text, fontsize=8.8, color=MUTED, va="bottom")


def takeaway(fig, label: str, text: str, y_line: float, y_label: float, y_text: float, color=PURPLE):
    fig.add_artist(Line2D([0.04, 0.96], [y_line, y_line], color=RULE, lw=1.0, transform=fig.transFigure))
    fig.text(0.042, y_label, label, color=color, fontsize=8.8, weight="bold")
    fig.text(0.042, y_text, textwrap.fill(text, 108), fontsize=9.8, color=INK, va="top", linespacing=1.45)


def paired_episodes(pilot):
    rows = {}
    for ep in pilot["episodes"]:
        rows.setdefault(ep["problem"], {})[ep["policy"]] = ep
    return rows


def coverage_from_episodes(pilot):
    n = len(pilot["episodes"]) // 2
    out = {}
    for budget in range(1, pilot["budgets"]["check_budget"] + 1):
        out[budget] = {
            policy: sum(
                ep["terminal"] == "accepted" and ep["checks"] <= budget
                for ep in pilot["episodes"]
                if ep["policy"] == policy
            )
            for policy in ("retrieval", "diagnostic")
        }
    return out


# ---------------------------------------------------------------------------
# Four frontmatter plates


def plate1(pilot, spec):
    fig = plt.figure(figsize=(9, 7.25), dpi=200)
    panel = pilot["panels"][0]
    n_targets = len(pilot["policy"]) and pilot["policy"]["retrieval"]["episodes"]
    cap = pilot["budgets"]["check_budget"]
    episodes = paired_episodes(pilot)
    names = sorted(episodes, key=lambda x: (x.split("-")[0], {"name": 0, "type": 1, "order": 2}[x.split("-")[1]]))
    header(
        fig,
        "BOUNDED LEAN PROOF REPAIR",
        "PLATE 01 / 04",
        panel["title"],
        f"Paired candidate checks per target · {n_targets} matched Lean targets · {cap}-check cap",
    )
    ax = fig.add_axes([0.115, 0.315, 0.48, 0.445])
    ys = list(range(len(names)))[::-1]
    for y, name in zip(ys, names, strict=True):
        r = episodes[name]["retrieval"]["checks"]
        d = episodes[name]["diagnostic"]["checks"]
        if r == d:
            ax.plot([r, r], [y, y], color="#d5dfe5", lw=2.0, zorder=1)
            ax.scatter(r, y + 0.13, marker="v", s=70, facecolor=WHITE, edgecolor=AMBER, linewidth=1.8, zorder=3)
            ax.scatter(d, y - 0.13, marker="s", s=58, facecolor=PURPLE, edgecolor=PURPLE, zorder=4)
            ax.text(r, y + 0.34, f"{r} = {d}", ha="center", va="bottom", fontsize=8.3, color=INK)
        else:
            ax.plot([r, d], [y, y], color="#d5dfe5", lw=2.0, zorder=1)
            ax.scatter(r, y, marker="v", s=70, facecolor=WHITE, edgecolor=AMBER, linewidth=1.8, zorder=3)
            ax.scatter(d, y, marker="s", s=58, facecolor=PURPLE, edgecolor=PURPLE, zorder=4)
            ax.text(r, y + 0.30, str(r), ha="center", va="bottom", fontsize=8.3, color=AMBER)
            ax.text(d, y - 0.32, str(d), ha="center", va="top", fontsize=8.3, color=PURPLE)
            ax.text((r + d) / 2, y + 0.30, f"−{r - d}", ha="center", va="bottom", fontsize=8.0, color=MUTED)
    ax.set_yticks(ys, [n.replace("-", " ") for n in names])
    ax.tick_params(axis="y", labelsize=9.2)
    ax.set_xlim(0, 3.75)
    ax.set_ylim(-0.75, len(names) - 0.45)
    ax.set_xticks([0, 1, 2, 3])
    ax.tick_params(axis="x", labelsize=8.5)
    ax.set_xlabel("Candidate checks on that target (paired)", fontsize=9.2)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, pad=4)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(RULE)
    ax.set_title("Per-target paired counts", loc="left", fontsize=10.6, weight="bold", pad=8)

    handles = [
        Line2D([], [], marker="v", linestyle="", markerfacecolor=WHITE, markeredgecolor=AMBER,
               markeredgewidth=1.6, markersize=7, label="Retrieval"),
        Line2D([], [], marker="s", linestyle="", markerfacecolor=PURPLE, markeredgecolor=PURPLE,
               markersize=6.5, label="Diagnostic"),
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=8.2, ncol=2, handletextpad=0.4,
              columnspacing=1.0, borderaxespad=0.2)

    axr = fig.add_axes([0.675, 0.385, 0.295, 0.29])
    r_total = pilot["policy"]["retrieval"]["checks"]
    d_total = pilot["policy"]["diagnostic"]["checks"]
    accepted = pilot["policy"]["diagnostic"]["accepted"]
    axr.barh([1], [r_total], height=0.42, color=WHITE, edgecolor=AMBER, hatch="///", linewidth=1.4)
    axr.barh([0], [d_total], height=0.42, color=PURPLE, edgecolor=PURPLE)
    axr.text(r_total + 0.4, 1, str(r_total), va="center", fontsize=11.5, color=AMBER, weight="bold")
    axr.text(d_total + 0.4, 0, str(d_total), va="center", fontsize=11.5, color=PURPLE, weight="bold")
    axr.set_yticks([1, 0], ["Retrieval", "Diagnostic"])
    axr.tick_params(axis="y", labelsize=9.2)
    axr.set_xlim(0, 20)
    axr.set_xticks([0, 5, 10, 15])
    axr.tick_params(axis="x", labelsize=8.3)
    axr.grid(axis="x")
    axr.set_axisbelow(True)
    axr.tick_params(length=0, pad=4)
    axr.set_xlabel("Total checks", fontsize=9.0)
    axr.set_title(f"Totals · {accepted}/{n_targets} repaired", loc="left", fontsize=10.6, weight="bold", pad=8)
    saving = r_total - d_total
    pct = 100.0 * saving / r_total
    axr.text(11.2, 0.5, f"−{saving} checks\n{pct:.1f}% fewer", ha="left", va="center",
             fontsize=9.6, color=PURPLE, weight="bold", linespacing=1.3)

    takeaway(fig, "INTERPRETATION", spec["interpretation"][0], 0.255, 0.224, 0.194)
    footnote(
        fig,
        f"Deterministic fixture replay · {n_targets} targets · {pilot['controls']['originals_accepted']} originals accepted · "
        f"{pilot['controls']['broken_rejected']} mutations rejected · no sampling uncertainty · source: evidence/pilot.json",
        0.055,
    )
    save(fig, "panel-1.png")
    changed = [n for n in names if episodes[n]["retrieval"]["checks"] != episodes[n]["diagnostic"]["checks"]]
    unchanged = len(names) - len(changed)
    if changed and all("name" in n for n in changed) and all(
        episodes[n]["retrieval"]["checks"] > episodes[n]["diagnostic"]["checks"] for n in changed
    ):
        moved = (
            f"{len(changed)} absent-name targets each fall from "
            f"{episodes[changed[0]]['retrieval']['checks']} to {episodes[changed[0]]['diagnostic']['checks']} "
            f"checks while the other {unchanged} stay matched"
        )
    elif changed:
        detail = "; ".join(
            f"{n.replace('-', ' ')} {episodes[n]['retrieval']['checks']} to {episodes[n]['diagnostic']['checks']}"
            for n in changed
        )
        moved = f"{len(changed)} targets change ({detail}) while the other {unchanged} stay matched"
    else:
        moved = f"all {unchanged} targets stay matched"
    return (
        f"Diagnostic scheduling reduced total candidate checks from {r_total} to {d_total} across {n_targets} "
        f"matched Lean targets ({accepted}/{n_targets} repaired; {pilot['budgets']['check_budget']}-check cap).",
        f"Checks plate. Left: paired slope chart per target with retrieval triangles and diagnostic squares; "
        f"{moved}. Right: totals of {r_total} retrieval versus {d_total} diagnostic checks, a saving of {saving} checks "
        f"({pct:.1f}% fewer), with {accepted}/{n_targets} targets repaired. Deterministic fixture replay, no sampling uncertainty.",
    )


def plate2(pilot, spec):
    fig = plt.figure(figsize=(9, 7.25), dpi=200)
    panel = pilot["panels"][1]
    n_targets = len(pilot["episodes"]) // 2
    calls = pilot["calls_by_class"]
    cases_by_class = {k: sum(1 for e in pilot["episodes"] if e["policy"] == "diagnostic" and e["failure"] == k) for k in calls}
    header(
        fig,
        "BOUNDED LEAN PROOF REPAIR",
        "PLATE 02 / 04",
        panel["title"],
        f"Checks per failure class · {n_targets} matched targets · {len(calls)} classes · deterministic fixture replay",
    )
    classes = list(calls)
    labels = panel["labels"]
    ax = fig.add_axes([0.16, 0.325, 0.50, 0.43])
    ys = list(range(len(classes)))[::-1]
    for y, key, lab in zip(ys, classes, labels, strict=True):
        r = calls[key]["retrieval"]
        d = calls[key]["diagnostic"]
        ax.plot([r, d] if r != d else [r, r], [y, y], color="#d5dfe5", lw=2.0, zorder=1)
        if r == d:
            ax.scatter(r, y + 0.12, marker="v", s=66, facecolor=WHITE, edgecolor=AMBER, linewidth=1.7, zorder=3)
            ax.scatter(d, y - 0.12, marker="s", s=54, facecolor=PURPLE, edgecolor=PURPLE, zorder=4)
            ax.text(r, y + 0.31, f"{r} = {d}", ha="center", va="bottom", fontsize=8.8, color=INK)
        else:
            ax.scatter(r, y, marker="v", s=66, facecolor=WHITE, edgecolor=AMBER, linewidth=1.7, zorder=3)
            ax.scatter(d, y, marker="s", s=54, facecolor=PURPLE, edgecolor=PURPLE, zorder=4)
            ax.text((r + d) / 2, y + 0.28, f"−{r - d}", ha="center", va="bottom", fontsize=8.8, color=PURPLE, weight="bold")
            ax.text(r, y + 0.28, str(r), ha="center", va="bottom", fontsize=8.1, color=AMBER)
            ax.text(d, y - 0.28, str(d), ha="center", va="top", fontsize=8.1, color=PURPLE)
    ax.set_yticks(ys, [f"{lab} (n={cases_by_class[key]})" for key, lab in zip(classes, labels, strict=True)])
    ax.tick_params(axis="y", labelsize=9.3)
    ax.set_xlim(0, 7.2)
    ax.set_ylim(-0.65, len(classes) - 0.35)
    ax.set_xticks(range(7))
    ax.tick_params(axis="x", labelsize=8.5)
    ax.set_xlabel("Total candidate checks in that class", fontsize=9.2)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=4)
    ax.set_title("Retrieval versus diagnostic checks", loc="left", fontsize=10.6, weight="bold", pad=8)
    handles = [
        Line2D([], [], marker="v", linestyle="", markerfacecolor=WHITE, markeredgecolor=AMBER,
               markeredgewidth=1.6, markersize=7, label="Retrieval"),
        Line2D([], [], marker="s", linestyle="", markerfacecolor=PURPLE, markeredgecolor=PURPLE,
               markersize=6.5, label="Diagnostic"),
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=8.1, ncol=2, handletextpad=0.4,
              columnspacing=1.0, borderaxespad=0.2)

    axr = fig.add_axes([0.725, 0.37, 0.235, 0.35])
    diffs = [calls[k]["retrieval"] - calls[k]["diagnostic"] for k in classes]
    ys2 = list(range(len(classes)))[::-1]
    colors = [PURPLE if v > 0 else "#c7d2da" for v in diffs]
    axr.barh(ys2, diffs, color=colors, height=0.42)
    for y, v in zip(ys2, diffs, strict=True):
        axr.text(max(v, 0) + 0.18, y, f"+{v}" if v > 0 else "0", va="center", fontsize=9.5,
                 color=PURPLE if v > 0 else MUTED, weight="bold" if v > 0 else "normal")
    axr.axvline(0, color=INK, lw=0.9)
    axr.set_yticks(ys2, labels)
    axr.tick_params(axis="y", labelsize=8.8)
    axr.set_xlim(-0.2, 5.6)
    axr.set_xticks([0, 2, 4])
    axr.tick_params(axis="x", labelsize=8.2)
    axr.tick_params(length=0, pad=4)
    axr.set_xlabel("Checks saved (R − D)", fontsize=8.9)
    axr.set_title("Savings by class", loc="left", fontsize=10.2, weight="bold", pad=8)
    axr.grid(axis="x")
    axr.set_axisbelow(True)

    takeaway(fig, "INTERPRETATION", spec["interpretation"][1], 0.255, 0.224, 0.194)
    footnote(
        fig,
        f"Deterministic fixture replay · {n_targets} targets · equal class sizes · no sampling uncertainty · source: evidence/pilot.json",
        0.055,
    )
    saved = ", ".join(f"{lab} {v:+d}" for lab, v in zip(labels, diffs, strict=True))
    save(fig, "panel-2.png")
    parts = []
    for key, lab in zip(classes, labels, strict=True):
        r = calls[key]["retrieval"]
        d = calls[key]["diagnostic"]
        if r == d:
            parts.append(f"{lab} is unchanged at {r} checks each ({r - d} saved)")
        else:
            parts.append(f"{lab} falls from {r} retrieval checks to {d} diagnostic checks ({r - d} saved)")
    return (
        f"Checks saved by failure class across {n_targets} matched Lean targets: {saved}.",
        "Paired class-level check totals showing retrieval triangles and diagnostic squares. "
        + "; ".join(parts)
        + ". Right panel: checks saved per class. Deterministic fixture replay, no sampling uncertainty.",
    )


def plate3(pilot, spec):
    fig = plt.figure(figsize=(9, 7.25), dpi=200)
    panel = pilot["panels"][2]
    cov = coverage_from_episodes(pilot)
    published = {int(k): v for k, v in pilot["coverage_by_call_budget"].items()}
    for b, values in published.items():
        assert cov[b] == values, (b, cov[b], values)
    n_targets = pilot["policy"]["retrieval"]["episodes"]
    budgets = sorted(cov)
    header(
        fig,
        "BOUNDED LEAN PROOF REPAIR",
        "PLATE 03 / 04",
        panel["title"],
        f"Cumulative repairs by call budget · {n_targets} matched targets · denominator {n_targets}",
    )
    ax = fig.add_axes([0.09, 0.32, 0.85, 0.43])
    r_vals = [cov[b]["retrieval"] for b in budgets]
    d_vals = [cov[b]["diagnostic"] for b in budgets]
    ax.step(budgets, r_vals, where="post", color=AMBER, lw=2.0, ls="--", zorder=2)
    ax.step(budgets, d_vals, where="post", color=PURPLE, lw=2.2, zorder=3)
    marked = sorted(published)
    ax.scatter(marked, [published[b]["retrieval"] for b in marked], marker="v", s=72,
               facecolor=WHITE, edgecolor=AMBER, linewidth=1.8, zorder=4)
    ax.scatter(marked, [published[b]["diagnostic"] for b in marked], marker="s", s=60,
               facecolor=PURPLE, edgecolor=PURPLE, zorder=5)
    for b in budgets:
        if b not in marked or b == max(marked):
            continue
        ax.text(b, cov[b]["diagnostic"] + 0.17, str(cov[b]["diagnostic"]), ha="center", va="bottom",
                fontsize=8.5, color=PURPLE)
        if cov[b]["retrieval"] != cov[b]["diagnostic"]:
            ax.text(b + 0.10, cov[b]["retrieval"], str(cov[b]["retrieval"]), ha="left", va="center",
                    fontsize=8.5, color=AMBER)
    ax.axhline(n_targets, color=INK, lw=0.9, ls=":")
    ax.text(5.0, n_targets - 0.38, f"{n_targets}/{n_targets} target ceiling", ha="center", va="top",
            fontsize=8.2, color=INK)
    ax.set_xlim(0.75, max(budgets) + 0.35)
    ax.set_ylim(-0.35, n_targets + 0.95)
    ax.set_xticks(budgets, [str(b) for b in budgets])
    ax.tick_params(axis="x", labelsize=8.6)
    ax.set_yticks(range(0, n_targets + 1, 1))
    ax.tick_params(axis="y", labelsize=8.4)
    ax.set_xlabel("Call budget (checks per target)", fontsize=9.3)
    ax.set_ylabel("Targets repaired", fontsize=9.3)
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=4)
    ax.set_title("Cumulative repaired targets", loc="left", fontsize=10.6, weight="bold", pad=8)
    handles = [
        Line2D([], [], color=AMBER, ls="--", marker="v", markerfacecolor=WHITE, markeredgecolor=AMBER,
               lw=1.8, markersize=7, label="Retrieval"),
        Line2D([], [], color=PURPLE, marker="s", markerfacecolor=PURPLE, lw=2.0, markersize=6.4, label="Diagnostic"),
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=8.5, ncol=2, handletextpad=0.5, columnspacing=1.2)
    takeaway(fig, "INTERPRETATION", spec["interpretation"][2], 0.255, 0.224, 0.194)
    footnote(
        fig,
        f"Deterministic fixture replay · {n_targets} targets · markers at published budgets {', '.join(map(str, marked))} · "
        "no sampling uncertainty · source: evidence/pilot.json",
        0.055,
    )
    reach_ret = min(b for b in budgets if cov[b]["retrieval"] == n_targets)
    reach_diag = min(b for b in budgets if cov[b]["diagnostic"] == n_targets)
    save(fig, "panel-3.png")
    return (
        f"Both policies repair all {n_targets}/{n_targets} targets by check {reach_ret}, with diagnostic scheduling reaching "
        f"{n_targets}/{n_targets} by check {reach_diag}.",
        f"Step plot of cumulative repaired targets against call budget from {min(budgets)} to {max(budgets)} checks. "
        f"Diagnostic scheduling (purple squares) reaches {cov[1]['diagnostic']} repairs at budget 1 and all {n_targets} at budget {reach_diag}; "
        f"retrieval (amber triangles) reaches {cov[1]['retrieval']} at budget 1, {cov[2]['retrieval']} at budget 2, and all {n_targets} at budget {reach_ret}. "
        f"Both remain at {n_targets}/{n_targets} through budget {max(budgets)}. Deterministic fixture replay.",
    )


def plate4(pilot, spec):
    fig = plt.figure(figsize=(9, 7.25), dpi=200)
    panel = pilot["panels"][3]
    rep = pilot["repeated_absent_dependency"]
    n_targets = pilot["policy"]["retrieval"]["episodes"]
    missing_heads = pilot["controls"]["starting_diagnostics"]["unknown_name"]
    header(
        fig,
        "BOUNDED LEAN PROOF REPAIR",
        "PLATE 04 / 04",
        panel["title"],
        f"Unknown-name checks repeated on an already marked dependency · {n_targets} matched targets",
    )
    ax = fig.add_axes([0.12, 0.34, 0.76, 0.40])
    max_slots = max(rep.values())
    policies = ["retrieval", "diagnostic"]
    names = ["Retrieval", "Diagnostic"]
    cols = {0: AMBER, 1: PURPLE}
    for row, (key, name) in enumerate(zip(policies, names, strict=True)):
        y = 1 - row
        count = rep[key]
        for j in range(max_slots):
            x = j
            filled = j < count
            ax.add_patch(
                Rectangle(
                    (x, y - 0.26),
                    0.72,
                    0.52,
                    facecolor=cols[row] if filled else WHITE,
                    edgecolor=cols[row],
                    linewidth=1.5,
                )
            )
        ax.text(max_slots + 0.05, y, f"{count} repeated checks", ha="left", va="center",
                fontsize=10.6, weight="bold", color=cols[row])
    ax.set_xlim(-0.3, max_slots + 1.35)
    ax.set_ylim(-0.55, 1.55)
    ax.set_yticks([1, 0], ["Retrieval", "Diagnostic"])
    ax.tick_params(axis="y", labelsize=10.4)
    ax.set_xticks([])
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0, pad=6)
    ax.set_title(
        f"Each square is one repeated check on an already marked absent head ({missing_heads} absent-name targets)",
        loc="left",
        fontsize=9.8,
        weight="bold",
        pad=10,
    )
    takeaway(fig, "INTERPRETATION", spec["interpretation"][3], 0.255, 0.224, 0.194)
    footnote(
        fig,
        f"Deterministic fixture replay · {n_targets} targets · {missing_heads} starting unknown-name diagnostics · "
        "no sampling uncertainty · source: evidence/pilot.json",
        0.055,
    )
    save(fig, "panel-4.png")
    return (
        f"The retrieval policy repeated an already observed unknown-name diagnostic on the same dependency "
        f"{rep['retrieval']} times, versus {rep['diagnostic']} for diagnostic scheduling.",
        f"Dot-grid plate comparing repeated absent-premise checks: retrieval has {rep['retrieval']} filled squares "
        f"and diagnostic scheduling has {rep['diagnostic']} filled squares out of {max_slots} slots, across "
        f"{n_targets} matched targets with {missing_heads} starting unknown-name diagnostics. Deterministic fixture replay.",
    )


# ---------------------------------------------------------------------------
# In-text figures


def panel5():
    rob = load("evidence/robustness.json")
    panel = rob["panel"]
    frontier = rob["outputs"]["frontier"]
    budgets = [row["budget"] for row in frontier]
    extra = [row["diagnostic_only"] - row["retrieval_only"] for row in frontier]
    assert extra == panel["values"]
    pairs = frontier[0]["pairs"]
    fig = plt.figure(figsize=(9.4, 5.0), dpi=200)
    header(
        fig,
        "FOLLOW-UP · CHECKER CEILING",
        "ROBUSTNESS",
        panel["title"],
        f"{panel['unit']} · {pairs} paired fixtures per ceiling · complete fixture census, no sampling uncertainty",
    )
    ax = fig.add_axes([0.07, 0.29, 0.44, 0.42])
    ax.axvspan(0.55, 2.45, color=PURPLE_LIGHT, alpha=0.65, zorder=0)
    ax.vlines(budgets, 0, extra, color=PURPLE, lw=2.0, zorder=2)
    ax.scatter(budgets, extra, marker="s", s=66, color=PURPLE, zorder=3)
    for b, v in zip(budgets, extra, strict=True):
        ax.text(b, v + 0.16 if v >= 0 else v - 0.16, f"+{v}" if v > 0 else "0",
                ha="center", va="bottom" if v >= 0 else "top", fontsize=9.6,
                color=PURPLE if v > 0 else MUTED, weight="bold" if v > 0 else "normal")
    peak = rob["outputs"]["peak_extra_repairs"]
    peak_budgets = rob["outputs"]["peak_budgets"]
    ax.text(4.2, 1.35, f"peak +{peak} repairs\nat ceilings {min(peak_budgets)}–{max(peak_budgets)}",
            ha="left", va="bottom", fontsize=8.8, color=PURPLE, weight="bold")
    ax.axhline(0, color=INK, lw=0.9)
    ax.set_xlim(0.55, max(budgets) + 0.45)
    ax.set_ylim(-0.35, max(extra) + 0.75)
    ax.set_xticks(budgets, [str(b) for b in budgets])
    ax.tick_params(axis="x", labelsize=8.8)
    ax.set_yticks(range(0, max(extra) + 1))
    ax.tick_params(axis="y", labelsize=8.8)
    ax.set_xlabel("Checker call ceiling (checks per fixture)", fontsize=9.6)
    ax.set_ylabel("Extra accepted repairs (D − R)", fontsize=9.6)
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=4)
    ax.set_title("Paired repair advantage by ceiling", loc="left", fontsize=10.8, weight="bold", pad=8)

    axr = fig.add_axes([0.60, 0.29, 0.34, 0.42])
    key_caps = [1, 2, 3, 8]
    rows = {row["budget"]: row for row in frontier}
    ys = list(range(len(key_caps)))[::-1]
    for y, b in zip(ys, key_caps, strict=True):
        r = rows[b]["retrieval_checks"]
        d = rows[b]["diagnostic_checks"]
        axr.plot([d, r], [y, y], color="#d5dfe5", lw=2.0, zorder=1)
        axr.scatter(r, y + 0.10, marker="v", s=68, facecolor=WHITE, edgecolor=AMBER, lw=1.7, zorder=3)
        axr.scatter(d, y - 0.10, marker="s", s=54, facecolor=PURPLE, edgecolor=PURPLE, zorder=4)
        axr.text(r + 0.35, y + 0.10, str(r), va="center", fontsize=8.8, color=AMBER)
        axr.text(d + 0.35, y - 0.10, str(d), va="center", fontsize=8.8, color=PURPLE)
        saved = r - d
        axr.text(15.4, y, f"−{saved}" if saved else "0", ha="left", va="center",
                 fontsize=10.2, color=PURPLE if saved else MUTED, weight="bold" if saved else "normal")
    axr.set_yticks(ys, [f"Cap {b}" for b in key_caps])
    axr.tick_params(axis="y", labelsize=9.2)
    axr.set_xlim(0, 18.5)
    axr.set_xticks([0, 4, 8, 12, 16])
    axr.tick_params(axis="x", labelsize=8.4)
    axr.set_xlabel("Total checks charged across the six fixtures", fontsize=9.3)
    axr.grid(axis="x")
    axr.set_axisbelow(True)
    axr.tick_params(length=0, pad=4)
    axr.set_title("Checks charged by policy", loc="left", fontsize=10.2, weight="bold", pad=8)
    takeaway(fig, "ROBUSTNESS SUMMARY", rob["finding"], 0.215, 0.188, 0.162, color=PURPLE)
    footnote(
        fig,
        f"Prefix truncation of fixed traces · {pairs} fixtures · unchanged dispatch order and wall limits · source: evidence/robustness.json",
        0.022,
    )
    save(fig, "panel-5.png")
    zero_from = next((b for b, v in zip(budgets, extra, strict=True) if v == 0), max(budgets))
    grouped = []
    for b in key_caps:
        pair = (rows[b]["retrieval_checks"], rows[b]["diagnostic_checks"])
        if grouped and grouped[-1][0] == pair:
            grouped[-1][1].append(b)
        else:
            grouped.append((pair, [b]))
    cap_parts = []
    for (r, d), caps in grouped:
        where = f"cap {caps[0]}" if len(caps) == 1 else f"caps {' and '.join(str(x) for x in caps)}"
        cap_parts.append(f"{r} vs {d} at {where}")
    cap_text = cap_parts[0] if len(cap_parts) == 1 else ", ".join(cap_parts[:-1]) + ", and " + cap_parts[-1]
    caption = (
        f"Diagnostic scheduling gains {peak} extra accepted repairs at call ceilings "
        f"{min(peak_budgets)}–{max(peak_budgets)}, the repair advantage vanishes from ceiling {zero_from}, "
        f"and {rob['outputs']['checks_saved_at_full_ceiling']} checks remain saved at the full ceiling."
    )
    alt = (
        f"Robustness panel. Left: extra accepted repairs (diagnostic minus retrieval) across call ceilings {min(budgets)} through {max(budgets)} "
        f"equal +{peak} at ceilings {min(peak_budgets)} and {max(peak_budgets)} and 0 thereafter. Right: total checks charged "
        f"across {pairs} fixtures are retrieval versus diagnostic {cap_text}. "
        "Complete fixture census, no sampling uncertainty."
    )
    return caption, alt


def panel6():
    ext = load("evidence/extension.json")
    plot = ext["plot"]
    shares = ext["acceptance_share"]
    orders = sum(len(p["orders"]) for p in ext["problems"])
    problems = len(ext["problems"])
    arms = ["neither", "initial_only", "later_only", "both"]
    display = dict(zip(arms, plot["labels"], strict=True))
    budgets = ["1", "2", "3"]
    fig = plt.figure(figsize=(9.4, 5.2), dpi=200)
    header(
        fig,
        "ABLATION · DIAGNOSTIC STREAMS",
        "EXHAUSTIVE ORDERS",
        "Verified repair prefix by call budget",
        f"{plot['unit'].split(',')[0].capitalize()} within call budget · equal weight per problem · {orders} orders across {problems} problems",
    )
    ax = fig.add_axes([0.14, 0.35, 0.76, 0.39])
    ys = list(range(len(arms)))[::-1]
    colors = {"1": AMBER, "2": PURPLE, "3": TEAL}
    markers = {"1": "o", "2": "s", "3": "D"}
    offsets = {"1": -0.27, "2": 0.0, "3": 0.27}
    for arm, y in zip(arms, ys, strict=True):
        pts = []
        for b in budgets:
            frac = Fraction(shares[b][arm]["all"])
            pts.append((float(frac) * 100.0, str(frac)))
        ax.plot([pts[0][0], pts[1][0]], [y + offsets["1"], y + offsets["2"]], color="#b8c5cf", lw=1.5, zorder=1)
        ax.plot([pts[1][0], pts[2][0]], [y + offsets["2"], y + offsets["3"]], color="#b8c5cf", lw=1.5, zorder=1)
        for b, (pct, frac) in zip(budgets, pts, strict=True):
            ax.scatter(pct, y + offsets[b], marker=markers[b], s=74 if b != "3" else 54,
                       facecolor=WHITE if b == "1" else colors[b],
                       edgecolor=colors[b], linewidth=1.8, zorder=3)
        ax.text(pts[0][0] - 2.0, y + offsets["1"] + 0.03, f"{pts[0][1]} ({pts[0][0]:.1f}%)",
                ha="right", va="center", fontsize=8.6, color=AMBER)
        label1 = f"{pts[1][1]} ({pts[1][0]:.1f}%)"
        ax.text(pts[1][0] + 2.0, y + offsets["2"], label1, ha="left", va="center",
                fontsize=8.6, color=PURPLE)
        if pts[2][0] != pts[1][0]:
            label2 = f"{pts[2][1]} ({pts[2][0]:.1f}%)"
            ax.text(pts[2][0] + 2.0, y + offsets["3"], label2, ha="left", va="center",
                    fontsize=8.6, color=TEAL)
    ax.axvline(100, color=INK, lw=0.9, ls=":")
    ax.set_yticks(ys, [display[a] for a in arms])
    ax.tick_params(axis="y", labelsize=10.0)
    ax.set_xlim(35, 114)
    ax.set_ylim(-0.55, 3.55)
    ax.set_xticks([40, 60, 80, 100])
    ax.tick_params(axis="x", labelsize=8.6)
    ax.set_xlabel("Acceptance share under the call budget (%)", fontsize=9.7)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=5)
    ax.set_title("Acceptance share by observation arm", loc="left", fontsize=10.8, weight="bold", pad=8)
    handles = [
        Line2D([], [], marker=markers[b], linestyle="", markerfacecolor=WHITE if b == "1" else colors[b],
               markeredgecolor=colors[b], markeredgewidth=1.7, markersize=7.5, label=f"{b} call" + ("" if b == "1" else "s"))
        for b in budgets
    ]
    ax.legend(handles=handles, loc="upper center", fontsize=8.4, ncol=3, handletextpad=0.4,
              columnspacing=1.2, bbox_to_anchor=(0.5, -0.26))
    takeaway(
        fig,
        "ABLATION SUMMARY",
        "At one call, initial-only and both-stream reach 2/3 while later-only and neither reach 4/9; by two calls every arm "
        "except fully masked reaches 1.",
        0.175, 0.149, 0.122,
    )
    footnote(
        fig,
        f"Complete permutation census · {problems} problems · {orders} orders · exact fractions from evidence/extension.json · no sampling error",
        0.015,
    )
    save(fig, "panel-6.png")
    caption = (
        f"Each problem is weighted equally across its full set of retrieval orders ({orders} orders across "
        f"{problems} problems). The original failure and later diagnostics were masked independently."
    )

    def share_label(budget: str, arm: str) -> str:
        frac = Fraction(shares[budget][arm]["all"])
        return f"{shares[budget][arm]['all']} ({100.0 * float(frac):.1f} percent)"

    def arm_summary(budget: str) -> str:
        return ", ".join(f"{display[a].lower()} {share_label(budget, a)}" for a in arms)

    alt = (
        "Ablation dot plot of acceptance shares by observation arm at 1, 2, and 3 calls. "
        f"At one call: {arm_summary('1')}; at two calls: {arm_summary('2')}; at three calls: {arm_summary('3')}. "
        "Complete enumeration, no sampling error."
    )
    return caption, alt


def panel7():
    gen = load("evidence/generative.json")
    held = gen["phases"]["heldout"]
    scores = held["scores"]
    n = held["n"]
    contrast = held["contrast"]
    unit = gen["spec"]["unit"]
    plot_order = ["diagnostic", "provenance", "rank", "scoped"]
    labels = {k: k.replace("_", " ") for k in plot_order}
    fig = plt.figure(figsize=(9.4, 5.0), dpi=200)
    header(
        fig,
        "GENERATIVE STUDY · HELD-OUT MODULE B",
        "HELD OUT",
        "Held-out performance across policies",
        f"{unit} · {n} held-out synthetic worlds · paired contrast provenance minus diagnostic",
    )
    ax = fig.add_axes([0.18, 0.29, 0.60, 0.43])
    ys = list(range(len(plot_order)))[::-1]
    colors = {"diagnostic": GRAY, "provenance": PURPLE, "rank": "#7c93a6", "scoped": TEAL}
    markers = {"diagnostic": "o", "provenance": "s", "rank": "^", "scoped": "D"}
    for key, y in zip(plot_order, ys, strict=True):
        mean = scores[key]["mean"]
        se = scores[key]["se"]
        ax.errorbar(mean, y, xerr=1.96 * se, fmt=markers[key], color=colors[key],
                    capsize=4, lw=1.8, ms=7, markeredgecolor=WHITE, markeredgewidth=0.8, zorder=3)
        ax.text(mean, y + 0.26, f"{mean:.4f} ± {1.96 * se:.4f}", ha="center", va="bottom",
                fontsize=8.4, color=colors[key])
    ax.axvline(0, color=INK, lw=0.8, ls=":")
    ax.set_yticks(ys, [labels[k] + (" (baseline)" if k == "diagnostic" else "") for k in plot_order])
    ax.tick_params(axis="y", labelsize=9.8)
    lo = min(scores[k]["mean"] - 1.96 * scores[k]["se"] for k in plot_order)
    hi = max(scores[k]["mean"] + 1.96 * scores[k]["se"] for k in plot_order)
    ax.set_xlim(max(0, lo - 0.04), min(1, hi + 0.06))
    ax.set_ylim(-0.6, 3.65)
    ax.set_xlabel(f"{unit} (higher is preferred); whiskers = ±1.96 SE", fontsize=9.5)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=5)
    ax.set_title("Mean audited repair per held-out world", loc="left", fontsize=10.8, weight="bold", pad=8)

    axr = fig.add_axes([0.82, 0.33, 0.155, 0.40])
    axr.axis("off")
    axr.add_patch(FancyBboxPatch((0.02, 0.05), 0.96, 0.9, boxstyle="round,pad=0.02,rounding_size=0.04",
                                 facecolor=PURPLE_LIGHT, edgecolor=PURPLE, linewidth=1.2))
    axr.text(0.5, 0.86, "Paired contrast", ha="center", va="center", fontsize=9.6, weight="bold", color=PURPLE)
    axr.text(0.5, 0.68, "provenance − diagnostic", ha="center", va="center", fontsize=7.8, color=INK)
    axr.text(0.5, 0.47, f"+{contrast['mean']:.4f}", ha="center", va="center", fontsize=17.0, weight="bold", color=PURPLE)
    axr.text(0.5, 0.30, f"paired SE {contrast['se']:.4f}", ha="center", va="center", fontsize=8.2, color=INK)
    axr.text(0.5, 0.16, f"{contrast['favorable']} favorable · {contrast['ties']} ties\n{contrast['adverse']} adverse",
             ha="center", va="center", fontsize=7.0, color=MUTED)
    takeaway(
        fig,
        "HELD-OUT SUMMARY",
        f"The filtering-and-probes rule (provenance) matched scope filtering alone and exceeded unfiltered diagnostics by "
        f"{100 * contrast['mean']:.2f} percentage points (paired SE {100 * contrast['se']:.2f} points) across {n} held-out worlds.",
        0.195, 0.166, 0.138,
    )
    footnote(
        fig,
        f"Module B held-out menus vary valid-alternative counts · {n} worlds · whiskers ±1.96 SE · source: evidence/generative.json",
        0.014,
    )
    save(fig, "panel-7.png")
    caption = (
        f"Mean audited repair per held-out world across {n} worlds. Higher values are preferred. "
        "The first two rows form the paired comparison."
    )
    alt = (
        f"Held-out policy means with 95 percent intervals across {n} worlds: diagnostic {scores['diagnostic']['mean']:.4f}, "
        f"provenance {scores['provenance']['mean']:.4f}, rank {scores['rank']['mean']:.4f}, scoped {scores['scoped']['mean']:.4f}. "
        f"Paired provenance minus diagnostic contrast is {contrast['mean']:.4f} (SE {contrast['se']:.4f}), with "
        f"{contrast['favorable']} favorable, {contrast['ties']} tied, and {contrast['adverse']} adverse worlds."
    )
    return caption, alt


def paired_plot():
    studies = []
    for key, title, direction_text in (
        ("primary", "A · Study I: stale probes and repair abstention", "higher gain is better"),
        ("second", "B · Study II: transitive proof maintenance", "positive oriented gain means lower penalized cost"),
    ):
        design = load(f"studies/{key}/design.json")
        original = load(f"evidence/{key}.json")
        validation = load(f"evidence/validation-{key}.json")
        sign = 1.0 if design["direction"] == "max" else -1.0
        rows = []
        for phase, phase_label in (("mechanism", "Mechanism"), ("stress", "Stress")):
            orig = original["phases"][phase]["summary"]
            val = validation["phases"][phase]["summary"]
            rows.append((phase_label, "original", orig["n"], sign * orig["delta"], orig["se"]))
            rows.append((phase_label, "independent", val["n"], val["gain"][0], val["gain"][1]))
        studies.append((design, title, direction_text, rows))
    orig_n = next(n for _, _, _, rows in studies for _, sample, n, *_ in rows if sample == "original")
    val_n = next(n for _, _, _, rows in studies for _, sample, n, *_ in rows if sample == "independent")
    fig = plt.figure(figsize=(9.6, 6.2), dpi=200)
    header(
        fig,
        "PAIRED CONTRASTS · ORIGINAL AND INDEPENDENT",
        "UNIT-SPECIFIC SCALES",
        "Original and independent paired estimates",
        "Oriented so positive values favor the proposed rule in each study; whiskers show ±1.96 paired standard errors",
    )
    axes = [fig.add_axes([0.155, 0.34, 0.30, 0.40]), fig.add_axes([0.645, 0.34, 0.295, 0.40])]
    for idx, (ax, (design, title, direction_text, rows)) in enumerate(zip(axes, studies, strict=True)):
        ys = list(range(len(rows)))
        bound = max(abs(v) + 1.96 * se for *_, v, se in rows) or 1.0
        ax.axvline(0, color="#7b8c99", lw=1.0)
        ax.set_xlim(0, bound * 1.24)
        ax.set_ylim(len(rows) - 0.35, -0.65)
        for y, (setting, sample, n, value, se) in zip(ys, rows, strict=True):
            color = PURPLE if setting == "Mechanism" else AMBER
            marker = "s" if sample == "original" else "o"
            filled = sample == "independent"
            ax.errorbar(value, y, xerr=1.96 * se, fmt=marker, color=color, capsize=3.5, lw=1.9, ms=6.4,
                        markerfacecolor=color if filled else WHITE, markeredgecolor=color, markeredgewidth=1.6, zorder=3)
            ax.text(value, y - 0.30, f"+{value:.3f} (SE {se:.3f})", ha="center", va="bottom",
                    fontsize=7.4, color=color)
        ax.set_yticks(ys, [f"{setting}\n{sample} ({n})" for setting, sample, n, *_ in rows], fontsize=7.6)
        ax.set_xlabel(f"Oriented difference · {design['unit']}\n({direction_text})", fontsize=7.8)
        ax.grid(axis="x")
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=4)
        ax.set_title(title, loc="left", fontsize=10.2, weight="bold", pad=8)
    handles = [
        Line2D([], [], marker="s", linestyle="", markerfacecolor=WHITE, markeredgecolor=GRAY,
               markeredgewidth=1.5, markersize=6.6, label=f"Original ({orig_n} pairs)"),
        Line2D([], [], marker="o", linestyle="", markerfacecolor=GRAY, markeredgecolor=GRAY,
               markersize=6.6, label=f"Independent validation ({val_n} pairs)"),
        Line2D([], [], color=PURPLE, lw=2, label="Mechanism"),
        Line2D([], [], color=AMBER, lw=2, label="Stress"),
    ]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.20), ncol=4,
               fontsize=7.6, handletextpad=0.4, columnspacing=1.2)
    takeaway(
        fig,
        "READING NOTE",
        f"Squares mark original pairs; circles mark independent {val_n}-pair validation. Colour marks setting; panels use different units.",
        0.167, 0.138, 0.111,
    )
    footnote(
        fig,
        f"Sources: evidence/primary.json, second.json, validation-primary.json, validation-second.json · original n={orig_n}, validation n={val_n}",
        0.016,
    )
    save(fig, "paired.png")
    caption = (
        f"Squares show the original {orig_n} public pairs and circles the independent {val_n}-pair validation. "
        "Whiskers extend 1.96 paired standard errors either side of each mean. Panels use different units."
    )
    alt = (
        "Two-panel paired-estimate figure oriented so positive favors the proposed rule. Panel A Study I shows "
        f"mechanism and stress gains for the original {orig_n} pairs and independent {val_n} pairs in net audited repair units "
        "per task; panel B Study II shows the same for penalized recheck cost per proof, with squares for original "
        "pairs, circles for validation, purple for mechanism, and amber for stress, and 95 percent normal whiskers."
    )
    return caption, alt


def design_figure():
    pilot = load("evidence/pilot.json")
    ext = load("evidence/extension.json")
    spec1 = load("studies/primary/design.json")
    spec2 = load("studies/second/design.json")
    proto1 = load("studies/primary/protocol.json")
    proto2 = load("studies/second/protocol.json")
    gen = load("evidence/generative.json")
    modules = sorted({p["module"] for p in ext["problems"]})
    goals = len(ext["problems"])
    candidates = sum(len(p["audits"]) for p in ext["problems"])
    originals = pilot["controls"]["originals_accepted"]
    broken = pilot["controls"]["broken_rejected"]
    total_terms = candidates + originals + broken
    g = gen["spec"]["parameters"]
    n_reg = proto1["n"]
    public_n = load("evidence/primary.json")["phases"]["mechanism"]["summary"]["n"]
    validation = load("evidence/validation-summary.json")["primary"]["phases"]["mechanism"]["n"]
    p1 = spec1["parameters"]
    p1s = spec1["settings"]
    p2 = spec2["parameters"]
    p2s = spec2["settings"]

    fig = plt.figure(figsize=(8.4, 5.4), dpi=220)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.text(0.03, 0.965, "DESIGN AT A GLANCE · PROTOCOL SCHEMATIC", fontsize=8.4, weight="bold", color=PURPLE)
    fig.text(0.97, 0.965, "PAPER 03 · FORMAL METHODS", ha="right", fontsize=7.8, family="DejaVu Sans Mono", color=INK)
    fig.text(0.03, 0.915, "Two linked synthetic studies on one frozen Lean packet", fontsize=14.4, weight="bold", color=INK)
    fig.text(0.03, 0.872,
             "Values from studies/*/design.json, protocol.json, evidence/primary.json, extension.json, "
             "generative.json, and validation-summary.json",
             fontsize=6.8, color=MUTED)

    def box(x, y, w, h, edge=PURPLE, lw=1.3):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.9",
                                    facecolor=WHITE, edgecolor=edge, linewidth=lw))

    box(4, 73.5, 92, 11.5, edge=INK, lw=1.1)
    ax.text(6, 81.4, "Frozen authored Lean 4 packet", fontsize=9.8, weight="bold", color=INK)
    ax.text(6, 77.7,
            f"{len(modules)} modules · {goals} target lemmas · {total_terms} audited expressions "
            f"({originals} originals accepted, {broken} broken rejected, {candidates} candidates)",
            fontsize=7.6, color=INK)
    ax.text(6, 75.0,
            "Shared context only: costs, interruptions, stale rates, and graph breakage are modeled, not measured in a repository.",
            fontsize=7.0, color=MUTED)

    box(4, 31.0, 44.5, 37.5, edge=PURPLE)
    ax.text(6.0, 64.8, spec1["name"], fontsize=9.8, weight="bold", color=PURPLE)
    y = 61.0
    for line in textwrap.wrap(spec1["question"], 58):
        ax.text(6.0, y, line, fontsize=7.5, color=INK)
        y -= 3.3
    lines1 = [
        f"Policies: {spec1['baseline']} → {spec1['proposal']}",
        f"Worlds: {n_reg} paired labels/setting; {validation} independent",
        f"Settings: {', '.join(proto1['scenarios'])}",
        f"Outcome: {spec1['unit']} ({spec1['direction']})",
        "Recovery: missed attainable repair incidence",
        f"Stress: budget {p1s['stress']['budget']}, stale {p1s['stress']['stale_rate']}, inventory {p1s['stress']['valid_inventory']}",
        f"Base: budget {p1['budget']}, stale {p1['stale_rate']}, inventory {p1['valid_inventory']}",
        f"Menu: probe {g['probe_cost']}, check {g['check_cost']}, work {g['work_budget']}, cap {g['check_budget']}",
    ]
    y -= 0.6
    for line in lines1:
        for wrapped in textwrap.wrap(line, 64) or [""]:
            ax.text(6.0, y, wrapped, fontsize=6.9, color=INK)
            y -= 2.85

    box(51.5, 31.0, 44.5, 37.5, edge=TEAL)
    ax.text(53.5, 64.8, spec2["name"], fontsize=9.8, weight="bold", color=TEAL)
    y = 61.0
    for line in textwrap.wrap(spec2["question"], 58):
        ax.text(53.5, y, line, fontsize=7.5, color=INK)
        y -= 3.3
    lines2 = [
        f"Policies: {spec2['baseline']} → {spec2['proposal']}",
        f"Worlds: {proto2['n']} paired labels/setting; {validation} independent",
        f"Settings: {', '.join(proto2['scenarios'])}",
        f"Outcome: {spec2['unit']} ({spec2['direction']})",
        "Recovery: fraction of nodes with invalid receipts",
        f"Graph: {p2['nodes']} nodes, edge {p2['edge_rate']}, edit {p2['edit_rate']}",
        f"Stress: edit {p2s['stress']['edit_rate']}, incompatible {p2s['stress']['incompatible_rate']}, omission {p2s['stress']['omission_rate']}",
        f"Prices: check {p2['check_price']}, penalty {p2['invalid_penalty']}; restored omission 0",
    ]
    y -= 0.6
    for line in lines2:
        for wrapped in textwrap.wrap(line, 64) or [""]:
            ax.text(53.5, y, wrapped, fontsize=6.9, color=INK)
            y -= 2.85

    for x0 in (24, 76):
        ax.add_patch(FancyArrowPatch((x0, 73.2), (x0, 69.2), arrowstyle="-|>", mutation_scale=11,
                                     color=MUTED, linewidth=1.1))

    box(4, 4.0, 92, 22.2, edge=AMBER, lw=1.2)
    ax.text(6.0, 23.9, "Evaluator, paired estimand, and evidence chain", fontsize=9.6, weight="bold", color=AMBER)
    y = 20.8
    bottom_lines = [
        "Policies observe only allowed inputs; the evaluator knows hidden truth and checks every score independently.",
        "Paired estimand: orient within-label differences so positive favors proposal; report mean paired difference with Monte Carlo SE.",
        f"Evidence: fixture audit ({originals} originals) → pilot plates/ablation → original public studies ({public_n} labels) → "
        f"preregistered round ({n_reg} labels) → independent validation ({validation} pairs) → "
        f"exploratory grids ({load('exploratory/primary.json')['n']}/cell) → Lean checks.",
        "Boundary: authored Lean packet, synthetic menus and graph, modeled costs and interruptions; no real-library validation.",
    ]
    for line in bottom_lines:
        for wrapped in textwrap.wrap(line, 120) or [""]:
            ax.text(6.0, y, wrapped, fontsize=7.1, color=INK if not line.startswith("Boundary") else MUTED)
            y -= 2.7
    for x0 in (24, 76):
        ax.add_patch(FancyArrowPatch((x0, 30.7), (x0, 26.5), arrowstyle="-|>", mutation_scale=11,
                                     color=MUTED, linewidth=1.1))
    fig.text(0.03, 0.008,
             "Schematic is not drawn to scale · exact parameters and source paths are in the text and evidence registry.",
             fontsize=6.6, color=MUTED)
    save(fig, "figure-design.png")
    caption = (
        "Design and evidence-flow schematic for the two linked synthetic studies on the frozen authored Lean packet."
    )
    alt = (
        f"Protocol schematic. A top box describes the frozen authored Lean 4 packet with {len(modules)} modules, "
        f"{goals} target lemmas, and {total_terms} audited expressions. Two middle boxes summarise Study I "
        f"({spec1['baseline']} versus {spec1['proposal']}, {n_reg} paired registered labels per setting) and Study II "
        f"({spec2['baseline']} versus {spec2['proposal']}, {p2['nodes']}-node synthetic graph), each with its unit, "
        f"settings, and modeled costs. A bottom box describes the evaluator and paired estimand, the evidence chain, "
        "and the simulation boundary."
    )
    return caption, alt


def sensitivity_figure():
    primary = load("exploratory/primary.json")
    second = load("exploratory/second.json")
    n_cells = primary["n"]
    fig = plt.figure(figsize=(9.4, 6.2), dpi=200)
    fig.add_artist(Line2D([0.04, 0.96], [0.972, 0.972], color=PURPLE, lw=3.2, transform=fig.transFigure))
    fig.text(0.042, 0.94, "EXPLORATORY TWO-FACTOR SENSITIVITY GRIDS", color=PURPLE, fontsize=10.0, weight="bold")
    fig.text(0.958, 0.94, "NOT INDEPENDENT REPLICATIONS", ha="right", fontsize=8.8, family="DejaVu Sans Mono", color=INK)
    fig.text(0.042, 0.888, "Registered-factor sweeps across two nuisance levels", fontsize=18.5, weight="bold", color=INK)
    fig.text(0.042, 0.848,
             f"Exploratory matched-label analyses · {n_cells} paired public labels per cell · intervals are ±1.96 paired SE (95% normal)",
             fontsize=8.9, color=PURPLE)

    def draw_panel(ax, study, title, xlabel, ylabel, colors, markers):
        levels = study["levels"]
        contexts = study["contexts"]
        plotted, lows, highs = {}, [], []
        for idx, ctx in enumerate(contexts):
            cells = [c for c in study["cells"] if abs(c["context"] - ctx) < 1e-12]
            cells = sorted(cells, key=lambda c: levels.index(c["value"]))
            assert [c["value"] for c in cells] == levels
            vals = [c["gain"][0] for c in cells]
            ses = [c["gain"][1] for c in cells]
            xs = list(range(len(levels)))
            ax.errorbar(xs, vals, yerr=[1.96 * s for s in ses], color=colors[idx],
                        marker=markers[idx], linestyle="-" if idx == 0 else "--", linewidth=2.0,
                        capsize=3.5, markersize=6.0, markerfacecolor=colors[idx] if idx == 0 else WHITE,
                        markeredgewidth=1.5, zorder=3)
            for v, s in zip(vals, ses, strict=True):
                lows.append(v - 1.96 * s)
                highs.append(v + 1.96 * s)
            plotted[idx] = (vals, ses)
            ax.text(len(levels) - 1 + 0.55, vals[-1], f"{study['nuisance'].replace('_', ' ')} {ctx:g}\n"
                    + ("original" if idx == 0 else "alternate"),
                    ha="left", va="center", fontsize=7.0, color=colors[idx])
        lo, hi = min(lows), max(highs)
        span = (hi - lo) or 1.0
        for i in range(len(levels)):
            v0, s0 = plotted[0][0][i], plotted[0][1][i]
            v1, s1 = plotted[1][0][i], plotted[1][1][i]
            for idx, v, s, other in ((0, v0, s0, v1), (1, v1, s1, v0)):
                above = v >= other
                y = v + 1.96 * s + 0.025 * span if above else v - 1.96 * s - 0.025 * span
                ax.text(i + 0.07, y, f"{v:.3f}", ha="left", va="bottom" if above else "top",
                        fontsize=7.0, color=colors[idx])
        ax.set_xticks(range(len(levels)), [f"{v:g}" for v in levels])
        ax.tick_params(axis="x", labelsize=8.2)
        ax.set_xlim(-0.15, len(levels) - 1 + 1.95)
        ax.set_ylim(lo - 0.18 * span, hi + 0.18 * span)
        ax.set_xlabel(xlabel, fontsize=9.0)
        ax.set_ylabel(ylabel, fontsize=8.2)
        ax.grid(axis="y")
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=4)
        ax.tick_params(axis="y", labelsize=7.8)
        ax.set_title(title, loc="left", fontsize=10.2, weight="bold", pad=8)
        return levels, contexts

    ax1 = fig.add_axes([0.095, 0.36, 0.36, 0.435])
    lev1, ctx1 = draw_panel(
        ax1,
        primary,
        "A · Study I: budget sweep",
        "Attempt budget",
        "Gain vs cache-directed\n(units/task; higher better)",
        [PURPLE, AMBER],
        ["o", "s"],
    )
    inter1 = primary["interaction"]
    endpoint1 = [
        next(c["within_context"]["delta"] for c in primary["cells"]
             if abs(c["context"] - ctx) < 1e-12 and c["value"] == lev1[-1])
        for ctx in ctx1
    ]

    def signed(value: float) -> str:
        return f"{value:+.4g}".replace("-", "−")

    fig.text(
        0.095,
        0.252,
        f"{primary['factor'].replace('_', '-')} × {primary['nuisance'].replace('_', '-')} interaction: "
        f"{inter1[0]:+.5f} (SE {inter1[1]:.6f})\n"
        f"{lev1[0]:g}→{lev1[-1]:g} endpoint change: {signed(endpoint1[0][0])} (SE {endpoint1[0][1]:.4g}) at {ctx1[0]:g}\n"
        f"{signed(endpoint1[1][0])} (SE {endpoint1[1][1]:.4g}) at {ctx1[1]:g}",
        fontsize=7.2,
        color=MUTED,
        va="top",
    )

    ax2 = fig.add_axes([0.58, 0.36, 0.36, 0.435])
    lev2, ctx2 = draw_panel(
        ax2,
        second,
        "B · Study II: omission-rate sweep",
        "Manifest omission rate",
        "Gain vs direct\n(cost units/proof; higher better)",
        [PURPLE, AMBER],
        ["o", "s"],
    )
    inter2 = second["interaction"]
    endpoint2 = [
        next(c["within_context"]["delta"] for c in second["cells"]
             if abs(c["context"] - ctx) < 1e-12 and c["value"] == lev2[-1])
        for ctx in ctx2
    ]
    fig.text(
        0.58,
        0.252,
        f"{second['factor'].replace('_', '-')} × {second['nuisance'].replace('_', '-')} interaction: "
        f"{inter2[0]:+.5f} (SE {inter2[1]:.6f})\n"
        f"{lev2[0]:g}→{lev2[-1]:g} endpoint change: {signed(endpoint2[0][0])} (SE {endpoint2[0][1]:.4g}) at {ctx2[0]:g}\n"
        f"{signed(endpoint2[1][0])} (SE {endpoint2[1][1]:.4g}) at {ctx2[1]:g}",
        fontsize=7.2,
        color=MUTED,
        va="top",
    )
    takeaway(
        fig,
        "SCOPE NOTE",
        "Both grids reuse the registered public labels and were selected after examining outcomes; positive gain favors "
        "the proposed policy in each study's units.",
        0.165, 0.138, 0.111,
    )
    footnote(
        fig,
        f"Exploratory analyses · {n_cells} paired labels per cell · no independent replication · "
        "source: exploratory/primary.json, exploratory/second.json",
        0.014,
    )
    save(fig, "figure-sensitivity.png")
    p_lo = min(c["gain"][0] for c in primary["cells"])
    p_hi = max(c["gain"][0] for c in primary["cells"])
    s_lo = min(c["gain"][0] for c in second["cells"])
    s_hi = max(c["gain"][0] for c in second["cells"])
    caption = (
        "Exploratory two-factor sensitivity grids for Study I (budget versus stale rate) and Study II "
        f"(omission rate versus edge rate), computed on the {n_cells} public labels per cell."
    )
    alt = (
        f"Two-panel sensitivity figure on {n_cells} paired public labels per cell with 95 percent normal error bars. "
        f"Panel A varies Study I attempt budget {lev1[0]}–{lev1[-1]} at stale rates {ctx1[0]:g} and {ctx1[1]:g}, gains ranging "
        f"from {p_lo:.4f} to {p_hi:.4f} net audited repair units per task, with interaction {inter1[0]:+.5f} (SE {inter1[1]:.6f}). "
        f"Panel B varies Study II omission rate {lev2[0]:g}–{lev2[-1]:g} at edge rates {ctx2[0]:g} and {ctx2[1]:g}, gains ranging "
        f"from {s_lo:.4f} to {s_hi:.4f} penalized cost units per proof, with interaction {inter2[0]:+.5f} (SE {inter2[1]:.6f}). "
        "Exploratory, not independent replication."
    )
    return caption, alt


# ---------------------------------------------------------------------------
# Cover graphical abstract


def cover(record):
    pub1 = load("evidence/public-summary.json")["studies"]["primary"]
    pub2 = load("evidence/public-summary.json")["studies"]["second"]
    pilot = load("evidence/pilot.json")
    extension = load("evidence/extension.json")
    spec = load("scripts/edition.json")
    n1 = pub1["phases"]["stress"]["gain"]
    n2 = pub2["phases"]["stress"]["gain"]
    s1 = pub1["phases"]["stress"]
    s2 = pub2["phases"]["stress"]
    modules = len({p["module"] for p in extension["problems"]})
    targets = pilot["policy"]["retrieval"]["episodes"]
    repaired = pilot["policy"]["diagnostic"]["accepted"]
    assert repaired == pilot["policy"]["retrieval"]["accepted"]

    fig = plt.figure(figsize=(12.6, 8.1), dpi=160)
    fig.add_artist(Line2D([0.035, 0.965], [0.968, 0.968], color=PURPLE, lw=4.0, transform=fig.transFigure))
    fig.text(0.04, 0.932, "GNN   /   " + record["category"].upper(), color=PURPLE, fontsize=11.0, weight="bold")
    fig.text(0.96, 0.932, f"PAPER {spec['id']}   ·   {record['version']}", ha="right", fontsize=10.5,
             family="DejaVu Sans Mono", color=INK)
    fig.text(0.04, 0.853, record["heading"], fontsize=26.5, weight="bold", color=INK)
    fig.text(0.04, 0.810,
             "Can diagnostic provenance and declared dependency structure reduce wasted Lean proof effort "
             "without weakening kernel checks?",
             fontsize=11.8, color=MUTED)

    # Mechanism schematic panel (left)
    axl = fig.add_axes([0.035, 0.35, 0.29, 0.42])
    axl.set_xlim(0, 100)
    axl.set_ylim(0, 100)
    axl.axis("off")
    axl.add_patch(FancyBboxPatch((0, 0), 100, 100, boxstyle="round,pad=0,rounding_size=3",
                                 facecolor="#fbf8fe", edgecolor=PURPLE, linewidth=1.2))
    axl.text(5, 92, "1 · Diagnostic scope", fontsize=11.2, weight="bold", color=PURPLE)
    axl.text(5, 83, "Same absent head can block several candidate terms", fontsize=8.2, color=MUTED)
    # stale card
    axl.add_patch(FancyBboxPatch((6, 56), 38, 20, boxstyle="round,pad=0.6,rounding_size=1.5",
                                 facecolor=WHITE, edgecolor=AMBER, linewidth=1.3, linestyle="--"))
    axl.text(25, 69.5, "cached diagnostic", ha="center", fontsize=8.2, weight="bold", color=AMBER)
    axl.text(25, 63.0, "old scope: Agent.old", ha="center", fontsize=7.4, color=INK)
    axl.text(25, 59.0, "filtered by scope", ha="center", fontsize=7.2, color=MUTED)
    axl.plot([10, 40], [66, 66], color=AMBER, lw=1.2, zorder=5)
    axl.text(42.5, 66, "×", ha="center", va="center", fontsize=15, color=AMBER, weight="bold")
    # current probe card
    axl.add_patch(FancyBboxPatch((54, 56), 40, 20, boxstyle="round,pad=0.6,rounding_size=1.5",
                                 facecolor=TEAL_LIGHT, edgecolor=TEAL, linewidth=1.3))
    axl.text(74, 69.5, "current probe", ha="center", fontsize=8.2, weight="bold", color=TEAL)
    axl.text(74, 63.0, "new scope: Agent.new", ha="center", fontsize=7.4, color=INK)
    axl.text(74, 59.0, "costs 1 work unit", ha="center", fontsize=7.2, color=MUTED)
    axl.add_patch(FancyArrowPatch((76, 56), (76, 48), arrowstyle="-|>", mutation_scale=13, color=TEAL, lw=1.5))
    # candidate rows
    rows = [("candidate A · old head", AMBER, 33), ("candidate B · old head", AMBER, 24), ("candidate C · valid", PURPLE, 15)]
    for label, col, y in rows:
        axl.add_patch(FancyBboxPatch((8, y), 50, 6.5, boxstyle="round,pad=0.35,rounding_size=1.2",
                                     facecolor=WHITE, edgecolor=col, linewidth=1.1))
        axl.text(11, y + 3.25, label, fontsize=7.3, va="center", color=INK)
    axl.text(76, 42.5, "audited check", ha="center", fontsize=7.8, weight="bold", color=PURPLE)
    axl.text(76, 35.0, "kernel +\nempty axioms", ha="center", fontsize=7.1, color=MUTED)
    axl.text(5, 3.5,
             f"{modules} modules · {targets} targets · {pilot['budgets']['check_budget']}-check cap · "
             "deterministic fixture audit",
             fontsize=7.0, color=MUTED)

    # Evidence mini-panel (center)
    axm = fig.add_axes([0.345, 0.355, 0.30, 0.40])
    axm.set_xlim(0, 100)
    axm.set_ylim(0, 100)
    axm.axis("off")
    axm.add_patch(FancyBboxPatch((0, 0), 100, 100, boxstyle="round,pad=0,rounding_size=3",
                                 facecolor="#f7fcfc", edgecolor=TEAL, linewidth=1.2))
    axm.text(5, 92, "2 · Paired evidence (stress)", fontsize=10.4, weight="bold", color=TEAL)
    axm.text(5, 84, f"{s1['n']} paired worlds per study · error bars ±1.96 SE", fontsize=7.3, color=MUTED)
    # Study I mini interval
    ax_i = fig.add_axes([0.365, 0.545, 0.255, 0.115])
    ax_i.set_xlim(0.27, 0.45)
    ax_i.set_ylim(-0.6, 0.6)
    ax_i.axis("off")
    ax_i.add_patch(Rectangle((0.27, -0.8), 0.18, 1.9, facecolor=WHITE, edgecolor="none"))
    ax_i.axvline(0, color=INK, lw=0.0)
    ax_i.errorbar(n1[0], 0, xerr=1.96 * n1[1], fmt="o", color=PURPLE, capsize=4, lw=2.6, ms=8)
    ax_i.text(n1[0], 0.34, f"+{n1[0]:.4f} (SE {n1[1]:.4f})", ha="center", fontsize=8.6, weight="bold", color=PURPLE)
    ax_i.text(0.275, -0.48, "Study I · repair units/task", fontsize=7.4, color=INK)
    ax_i.text(0.275, 0.48,
              f"{s1['wins']}/{s1['n']} wins · {s1['ties']} ties · {s1['losses']} losses", fontsize=7.0, color=MUTED)
    ax_i.set_xticks([])
    ax_i.set_yticks([])
    ax_i.set_frame_on(False)
    ax_ii = fig.add_axes([0.365, 0.395, 0.255, 0.115])
    ax_ii.set_xlim(0.10, 0.23)
    ax_ii.set_ylim(-0.6, 0.6)
    ax_ii.axis("off")
    ax_ii.add_patch(Rectangle((0.10, -0.8), 0.13, 1.9, facecolor=WHITE, edgecolor="none"))
    ax_ii.errorbar(n2[0], 0, xerr=1.96 * n2[1], fmt="s", color=PURPLE, capsize=4, lw=2.6, ms=7.5)
    ax_ii.text(n2[0], 0.34, f"+{n2[0]:.4f} (SE {n2[1]:.4f})", ha="center", fontsize=8.6, weight="bold", color=PURPLE)
    ax_ii.text(0.103, -0.48, "Study II · lower cost/proof", fontsize=7.4, color=INK)
    ax_ii.text(0.103, 0.48,
               f"{s2['wins']}/{s2['n']} wins · {s2['ties']} ties · {s2['losses']} losses", fontsize=7.0, color=MUTED)
    ax_ii.set_xticks([])
    ax_ii.set_yticks([])
    ax_ii.set_frame_on(False)
    axm.text(5, 3.0, "full units, denominators, and intervals in the paper", fontsize=6.8, color=MUTED)

    # Dependency schematic panel (right)
    axr = fig.add_axes([0.665, 0.35, 0.295, 0.42])
    axr.set_xlim(0, 100)
    axr.set_ylim(0, 100)
    axr.axis("off")
    axr.add_patch(FancyBboxPatch((0, 0), 100, 100, boxstyle="round,pad=0,rounding_size=3",
                                 facecolor="#fffaf1", edgecolor=AMBER, linewidth=1.2))
    axr.text(5, 92, "3 · Dependency maintenance", fontsize=11.0, weight="bold", color=AMBER)
    axr.text(5, 83, "Propagate changed imports before rechecking", fontsize=8.2, color=MUTED)
    nodes = {"root": (22, 57), "a": (48, 71), "b": (48, 47), "c": (76, 78), "d": (76, 55), "e": (76, 32)}
    edges = [("root", "a"), ("root", "b"), ("a", "c"), ("a", "d"), ("b", "d"), ("b", "e"), ("d", "e")]
    for u, v in edges:
        x0, y0 = nodes[u]
        x1, y1 = nodes[v]
        axr.add_patch(FancyArrowPatch((x0 + 3.2, y0), (x1 - 3.4, y1), arrowstyle="-|>",
                                      mutation_scale=9, color="#8a6a45", lw=1.0, shrinkA=0, shrinkB=0))
    for name, (x, y) in nodes.items():
        fill = AMBER if name == "root" else (AMBER_LIGHT if name in ("a", "b", "c", "d", "e") else WHITE)
        axr.scatter([x], [y], s=250 if name == "root" else 180,
                    facecolor=fill, edgecolor=AMBER if name == "root" else MUTED, linewidth=1.2, zorder=3)
        if name == "root":
            axr.text(x, y, "E", ha="center", va="center", fontsize=7.2, weight="bold", color=WHITE)
    axr.text(22, 45, "edited root", ha="center", fontsize=7.0, color=INK)
    axr.text(60, 18,
             "transitive closure cl(M) reaches descendants;\ndirect policy rechecks root and immediate children",
             ha="center", fontsize=7.1, color=INK)
    axr.text(5, 9.0,
             f"{load('studies/second/design.json')['parameters']['nodes']}-node synthetic graph · "
             f"stress omission rate {load('studies/second/design.json')['settings']['stress']['omission_rate']} · "
             f"{pub2['phases']['stress']['n']} paired labels",
             fontsize=7.0, color=MUTED)
    axr.text(5, 3.2, "tomorrow's cache: check the closure, not just the edit", fontsize=7.0, color=AMBER)

    # Headline metric cards
    cards = [
        (
            PURPLE,
            f"+{n1[0]:.4f}",
            "net audited repair units / task",
            "scoped probe − cache-directed · stress",
            f"{s1['n']} paired worlds · SE {n1[1]:.4f} · {s1['wins']} wins / {s1['ties']} ties / {s1['losses']} losses",
        ),
        (
            PURPLE,
            f"+{n2[0]:.4f}",
            "lower penalized cost units / proof",
            "transitive − direct · stress",
            f"{s2['n']} paired worlds · SE {n2[1]:.4f} · {s2['wins']} wins / {s2['ties']} ties / {s2['losses']} losses",
        ),
        (
            TEAL,
            f"{pilot['policy']['diagnostic']['checks']} vs {pilot['policy']['retrieval']['checks']}",
            f"checks · all {repaired}/{targets} targets repaired",
            f"frozen Lean fixture audit · {pilot['budgets']['check_budget']}-check cap",
            f"deterministic replay · {modules} modules · {targets} targets",
        ),
    ]
    xs = [0.035, 0.365, 0.695]
    w = 0.27
    for x, (col, big, label, sub, foot) in zip(xs, cards, strict=True):
        fig.add_artist(FancyBboxPatch((x, 0.145), w, 0.165, boxstyle="round,pad=0.008,rounding_size=0.012",
                                      transform=fig.transFigure, facecolor=WHITE, edgecolor=col, linewidth=1.4))
        fig.text(x + 0.017, 0.278, big, fontsize=22.5, weight="bold", color=col)
        fig.text(x + 0.017, 0.243, label, fontsize=9.3, weight="bold", color=INK)
        fig.text(x + 0.017, 0.214, sub, fontsize=7.8, color=col)
        fig.text(x + 0.017, 0.187, foot, fontsize=7.1, color=MUTED)
        fig.text(x + 0.017, 0.163, "paired Monte Carlo SE" if x < 0.6 else "no sampling uncertainty",
                 fontsize=6.6, color=MUTED)
    fig.add_artist(Line2D([0.035, 0.965], [0.118, 0.118], color=RULE, lw=1.0, transform=fig.transFigure))
    fig.text(
        0.035,
        0.092,
        "Scope: authored Lean 4 packet, synthetic candidate menus and dependency graphs, modeled costs and interruptions; "
        "no real-library validation.",
        fontsize=8.4,
        color=MUTED,
    )
    fig.text(
        0.035,
        0.058,
        "Sources: publication.json · evidence/public-summary.json · evidence/pilot.json · evidence/extension.json · "
        "studies/second/design.json · scripts/edition.json",
        fontsize=7.4,
        color=MUTED,
    )
    save(fig, "cover.png")


def main():
    setup()
    FIG.mkdir(exist_ok=True, parents=True)
    record = json.loads((ROOT / "publication.json").read_bytes())
    spec = json.loads((ROOT / "scripts/edition.json").read_bytes())
    pilot = load("evidence/pilot.json")

    cover(record)

    plates = []
    for i, fn in enumerate((plate1, plate2, plate3, plate4), 1):
        caption, alt = fn(pilot, spec)
        panel = pilot["panels"][i - 1]
        name = f"00{chr(i + 96)}_plate.md"
        plates.append(name)
        (PAPER / name).write_text(
            f"# {panel['title']}\n\n"
            + image_line(caption, f"panel-{i}.png", f"fig:panel{i}", alt, "100%")
            + "\n"
        )

    figures = [
        dict(filename="panel-1.png", label="fig:panel1"),
        dict(filename="panel-2.png", label="fig:panel2"),
        dict(filename="panel-3.png", label="fig:panel3"),
        dict(filename="panel-4.png", label="fig:panel4"),
    ]
    # Recover plate captions/alts from the generated markdown for the registry.
    for item in figures:
        text = (PAPER / f"00{chr(96 + int(item['label'][-1]))}_plate.md").read_text().splitlines()[-1]
        caption = text.split("![", 1)[1].split("](", 1)[0]
        alt = text.split('fig-alt="', 1)[1].rsplit('"', 1)[0]
        item["caption"] = caption
        item["alt"] = alt

    for fn, filename in ((panel5, "panel-5.png"), (panel6, "panel-6.png"), (panel7, "panel-7.png")):
        caption, alt = fn()
        label = "fig:panel" + filename.split("-")[1].split(".")[0]
        figures.append(dict(filename=filename, label=label, caption=caption, alt=alt))

    caption, alt = paired_plot()
    figures.append(dict(filename="paired.png", label="fig:paired", caption=caption, alt=alt))
    caption, alt = design_figure()
    figures.append(dict(filename="figure-design.png", label="fig:design", caption=caption, alt=alt))
    caption, alt = sensitivity_figure()
    figures.append(dict(filename="figure-sensitivity.png", label="fig:sensitivity", caption=caption, alt=alt))

    # Synchronise the generated image lines in authored chapters with registry text.
    targets = {item["filename"]: item for item in figures}
    for path in sorted(PAPER.glob("0*.md")):
        if path.name in plates:
            continue
        lines = path.read_text().splitlines()
        changed = False
        for idx, line in enumerate(lines):
            for filename, item in targets.items():
                if f"(figures/{filename})" in line:
                    label = item["label"]
                    width = "100%" if filename == "paired.png" else "94%"
                    lines[idx] = image_line(item["caption"], filename, label, item["alt"], width)
                    changed = True
        if changed:
            path.write_text("\n".join(lines) + "\n")

    registry = dict(
        schema_version="template-infrastructure-figure-registry-v1",
        figures=[
            dict(
                filename=item["filename"],
                caption=item["caption"],
                label=item["label"],
                metadata={"alt_text": item["alt"]},
                generated_by="scripts/illustrate.py",
            )
            for item in figures
        ],
    )
    (FIG / "figure_registry.json").write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n")

    cfg_path = PAPER / "config.yaml"
    cfg = yaml.safe_load(cfg_path.read_text())
    cfg["publication"] = {"release_status": "published", "doi": record["doi"]}
    cfg["paper"]["cover"]["alt"] = record["alt"]
    cfg["paper"]["frontmatter"] = plates
    if cfg["paper"]["title"] != record["title"]:
        raise ValueError("manuscript title differs from the registered record")
    cfg_path.write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True, width=1000))

    out = ROOT / "output/figures"
    out.mkdir(exist_ok=True, parents=True)
    for f in FIG.iterdir():
        if f.suffix in (".png", ".json"):
            (out / f.name).write_bytes(f.read_bytes())
    (ROOT / "output/figures/cover.png").write_bytes((FIG / "cover.png").read_bytes())


if __name__ == "__main__":
    main()
