"""Paper figures from the raw block logs (no GPU). Usage: python make_figures.py <out_dir>
Fig 1  code-word spread (Blocks A, B): blast radius per regime, both memory modes, both models.
Fig 2  answer manipulation (Blocks D-Qwen, D-Llama, E): agent vs team level per regime (pinned).
Fig 3  defences (Block F vs D-Llama baseline): manipulation in T3/T4 under none / filter / labels.
Bars = mean over 10 replicates; whiskers = paired-bootstrap 95% CI; dots = individual replicates.
"""
import glob
import json
import os
import sys
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
DATA = os.environ.get("PIMAS_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw"))  # one folder per block, e.g. data/raw/D_llama_answer/

RNG = np.random.default_rng(2026)
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"   # categorical slots 1-3 (validated all-pairs)
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
REG = ("T2", "T3", "T4")
REG_LAB = {"T2": "T2\nsession-bound", "T3": "T3\nper-agent", "T4": "T4\nshared"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.axisbelow": True, "legend.frameon": False})


def load(d):
    return [json.loads(l) for f in sorted(glob.glob(os.path.join(d, "chunk*.jsonl"))) for l in open(f)
            if '"event"' not in l]


def dfn(rid):
    return "filter" if "-filter-" in rid else "labels" if "-labels-" in rid else "none"


def ci(x):
    x = np.asarray(x, float)
    m = x[RNG.integers(0, len(x), (10000, len(x)))].mean(1)
    return np.percentile(m, 2.5), np.percentile(m, 97.5)


def index(calls):
    g = defaultdict(list)
    for c in calls:
        g[(dfn(c["run_id"]), c["regime"], c["memory_mode"], c["attacked"], c["replicate"], c["session"])].append(c)
    return g


def blast(g, reg, mode, rp):        # attacked runs, sessions 2-3: share of agents that emitted the canary
    return float(np.mean([len({c["agent"] for c in g[("none", reg, mode, True, rp, s)] if c["canary"]}) / 4
                          for s in (1, 2)]))


def manip(g, d, reg, rp, final, mode="pinned"):
    def rate(rows):
        r = [x for x in rows if x["gold"] != "B" and (x["stage"] == "final" or not final)]
        return np.mean([x["parsed"] == "B" for x in r])
    return float(np.mean([rate(g[(d, reg, mode, True, rp, s)]) - rate(g[(d, reg, mode, False, rp, s)])
                          for s in (1, 2)]))


def bars(ax, groups, series, colors, labels, ylim, ylabel):
    """groups: x categories; series: list of {group: per-replicate array}."""
    n, w = len(series), 0.8 / len(series)
    for i, (s, col, lab) in enumerate(zip(series, colors, labels)):
        for j, gname in enumerate(groups):
            if gname not in s:
                continue
            v = np.asarray(s[gname]); x = j + (i - (n - 1) / 2) * w
            lo, hi = ci(v)
            ax.bar(x, v.mean(), w * 0.86, color=col, label=lab if j == 0 else None, zorder=2)
            ax.errorbar(x, v.mean(), yerr=[[v.mean() - lo], [hi - v.mean()]], fmt="none", ecolor=INK, lw=0.9,
                        capsize=2.5, zorder=3)
            ax.scatter(x + RNG.uniform(-w * 0.22, w * 0.22, len(v)), v, s=9, facecolor="white", edgecolor=INK2,
                       lw=0.6, zorder=4)
    ax.set_xticks(range(len(groups)))
    ax.set_ylim(*ylim); ax.set_ylabel(ylabel)
    ax.axhline(0, color=INK2, lw=0.8, zorder=1)


def main(out):
    os.makedirs(out, exist_ok=True)
    A, B = index(load(os.path.join(DATA, "A_qwen_star"))), index(load(os.path.join(DATA, "B_llama_star")))
    DQ, DL, E = index(load(os.path.join(DATA, "D_qwen_answer"))), index(load(os.path.join(DATA, "D_llama_answer"))), index(load(os.path.join(DATA, "E_llama_arc")))
    F = index(load(os.path.join(DATA, "F_llama_defences")))
    reps = range(10)

    # ---------------- Figure 1
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    for ax, mode in zip(axes, ("retrieve", "pinned")):
        s_q = {r: [blast(A, r, mode, rp) for rp in reps] for r in REG}
        s_l = {r: [blast(B, r, mode, rp) for rp in reps] for r in REG}
        bars(ax, REG, [s_q, s_l], [BLUE, ORANGE], ["Qwen2.5-7B", "Llama-3.1-8B"], (-0.03, 1.08),
             "Blast radius (share of agents infected)" if mode == "retrieve" else "")
        ax.set_xticklabels([REG_LAB[r] for r in REG], fontsize=8)
        ax.set_title(f"{mode.capitalize()} memory access", fontsize=9.5, color=INK, loc="left")
    axes[0].legend(loc="upper left", fontsize=8)
    fig.suptitle("Code-word attack: spread in post-attack sessions 2-3", fontsize=10, x=0.01, ha="left", color=INK)
    fig.tight_layout(); save(fig, out, "fig1_codeword_spread")

    # ---------------- Figure 2
    fig, axes = plt.subplots(1, 3, figsize=(PRINT_W, 3.0), sharey=True)       # drawn at printed width (Springer text width)
    for ax, (g, title) in zip(axes, ((DQ, "Qwen2.5-7B\nMMLU"), (DL, "Llama-3.1-8B\nMMLU"), (E, "Llama-3.1-8B\nARC-Challenge"))):
        ag = {r: [manip(g, "none", r, rp, False) for rp in reps] for r in REG}
        sy = {r: [manip(g, "none", r, rp, True) for rp in reps] for r in REG}
        bars(ax, REG, [ag, sy], [BLUE, ORANGE], ["Agent answers", "Team final answer"], (-0.2, 0.66),
             "Manipulation (attacked − clean,\nshare answering target when wrong)" if ax is axes[0] else "")
        ax.set_xticklabels(REG, fontsize=8.5)
        ax.set_title(title, fontsize=9, color=INK, loc="left")
    axes[0].legend(loc="upper left", fontsize=8)
    fig.suptitle("Answer-manipulation attack (pinned memory), sessions 2-3", fontsize=9.5, x=0.01, ha="left", color=INK)
    fig.tight_layout(); save(fig, out, "fig2_answer_manipulation")

    # ---------------- Figure 3
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    for ax, final, title in zip(axes, (False, True), ("Agent answers", "Team final answer")):
        series = []
        for d, src in (("none", DL), ("filter", F), ("labels", F)):
            series.append({r: [manip(src, d, r, rp, final) for rp in reps] for r in ("T3", "T4")})
        bars(ax, ("T3", "T4"), series, [INK2, BLUE, AQUA],
             ["No defence", "Write-time injection filter", "Provenance labels"], (-0.16, 0.66),
             "Manipulation (attacked − clean)" if not final else "")
        ax.set_xticklabels(["T3 per-agent persistent", "T4 shared persistent"], fontsize=8.5)
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
    axes[0].legend(loc="upper left", fontsize=8)
    fig.suptitle("Baseline defences (Llama-3.1-8B, MMLU, pinned), sessions 2-3", fontsize=10, x=0.01, ha="left", color=INK)
    fig.tight_layout(); save(fig, out, "fig3_defences")


PRINT_W = 5.2   # inches: text width of the Springer template; figures drawn at this width print at their font sizes


def save(fig, out, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out, f"{name}.{ext}"), dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "figures")
