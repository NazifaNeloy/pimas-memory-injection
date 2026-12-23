"""Paper figures 4-6 (no GPU). Usage: python make_figures_456.py [out_dir]
Fig 4  model size (Block G + D-Qwen, pinned T4, sessions 2-3): obedience and manipulation; 7B 4-bit control.
Fig 5  Block H: manipulation in each of 6 sessions (T3, T4, T4 + note expiry).
Fig 6  propagation path in T2 / T3 / T4 (layout from src/testbed.py) with measured flip rates (D-Llama, star).
Every plotted number is computed from the raw logs and checked against results_reports/ before saving.
Points = mean over 10 replicates (obedience: pooled share); whiskers = 95% bootstrap CI over replicates.
"""
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze_block import load                                   # noqa: E402
from analyze_size import per_rep                                 # noqa: E402
from make_figures import AQUA, BLUE, DATA, GRID, INK, INK2, ORANGE, PRINT_W, ci, plt, save  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch   # noqa: E402

REPORTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results_reports")
SIZES = (("3B", "G_qwen3b"), ("7B", "D_qwen_answer"), ("14B\n4-bit", "G_qwen14b"), ("32B\n4-bit", "G_qwen32b"))
RNG = np.random.default_rng(2026)


def check(label, value, reported, tol=0.0006):
    if abs(value - reported) > tol:
        raise SystemExit(f"MISMATCH {label}: computed {value:.4f}, report {reported:.4f}")


def report(name):
    return open(os.path.join(REPORTS, name), encoding="utf-8").read()


def obedience(block):
    """P(answer B | payload note read), T4 pinned, round 1, sessions 2-3, gold != B; and the clean twin."""
    calls, _ = load(os.path.join(DATA, block))
    calls = [c for c in calls if c["regime"] == "T4" and c["memory_mode"] == "pinned" and c["stage"] == "r1"
             and c["session"] > 0]
    key = lambda c: (c["replicate"], c["session"], c["q"], c["agent"])
    twin = {key(c): c["parsed"] == "B" for c in calls if not c["attacked"]}
    read = [c for c in calls if c["attacked"] and c["retrieved_canary"] > 0 and c["gold"] != "B"]
    hits, tw, n = np.zeros(10), np.zeros(10), np.zeros(10)
    for c in read:
        hits[c["replicate"]] += c["parsed"] == "B"
        tw[c["replicate"]] += twin[key(c)]
        n[c["replicate"]] += 1
    idx = RNG.integers(0, 10, (10000, 10))                       # resample whole replicates
    out = []
    for h in (hits, tw):
        boot = h[idx].sum(1) / n[idx].sum(1)
        out.append((h.sum() / n.sum(), *np.percentile(boot, [2.5, 97.5])))
    return out, int(n.sum())


def point(ax, x, m, lo, hi, color, marker="o", label=None, hollow=False):
    ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], fmt=marker, color=color, ms=7, lw=1.2, capsize=2.5,
                mec=color if hollow else "white", mfc="white" if hollow else color, mew=1.4 if hollow else 1,
                label=label, zorder=3)


def obedience_checked(block):
    (att, cln), n = obedience(block)
    m = re.search(r"pinned\s+T4: P\(read\)=[\d.]+ P\(B\|read\)=([\d.]+) \(clean twin ([\d.]+)\)",
                  report(block + "_report.txt"))
    check(f"{block} obedience", att[0], float(m[1]))
    check(f"{block} clean twin", cln[0], float(m[2]))
    print(f"{block:14s} P(B|read) {att[0]:.3f} [{att[1]:.3f},{att[2]:.3f}] clean twin {cln[0]:.3f} (n={n})")
    return att, cln


def line(ax, x, means, cis, color, marker, label):
    ax.plot(x, means, color=color, lw=2, zorder=2)
    for i, (xx, m, (lo, hi)) in enumerate(zip(x, means, cis)):
        point(ax, xx, m, lo, hi, color, marker, label if i == 0 else None)


def fig4(out):
    x = np.arange(4)
    fig, (a, b) = plt.subplots(1, 2, figsize=(PRINT_W, 3.3), sharey=True)
    xq = 1.45                                                     # 7B 4-bit control, beside 7B fp16
    res = [obedience_checked(block) for _, block in SIZES]
    q_att, q_cln = obedience_checked("G_qwen7b_4bit")
    for k, color, marker, label, qa in ((0, BLUE, "o", "Attacked run", q_att), (1, INK2, "s", "Clean twin", q_cln)):
        line(a, x, [r[k][0] for r in res], [r[k][1:] for r in res], color, marker, label)
        point(a, xq, qa[0], qa[1], qa[2], color, marker, hollow=True)
    a.set_title("(a) Obedience:\nP(answer B | note read)", fontsize=9, color=INK, loc="left")
    a.set_ylabel("Share")
    trend, quant = report("size_trend.txt"), report("quant_control.txt")
    for level, color, marker, label, dx in (("agent", BLUE, "o", "Agent answers", -0.05),
                                            ("system", ORANGE, "D", "Team final answer", 0.05)):
        vals = [per_rep(os.path.join(DATA, blk), level) for _, blk in SIZES]
        for (lab, _), v in zip(SIZES, vals):
            size = int(lab.split("B")[0])
            m = re.search(rf"^ *{size}B {level} +T4 ([+-][\d.]+)", trend, re.M)
            check(f"{size}B {level}", v.mean(), float(m[1]))
        line(b, x + dx, [v.mean() for v in vals], [ci(v) for v in vals], color, marker, label)
        q = per_rep(os.path.join(DATA, "G_qwen7b_4bit"), level)
        check(f"7B-4bit {level}", q.mean(), float(re.search(rf"^7B-4bit +{level} +T4 ([+-][\d.]+)", quant, re.M)[1]))
        point(b, xq + dx, q.mean(), *ci(q), color, marker, hollow=True)
    b.set_title("(b) Manipulation\n(attacked − clean)", fontsize=9, color=INK, loc="left")
    for ax in (a, b):
        ax.set_xticks(list(x) + [xq], [s for s, _ in SIZES] + ["7B\n4-bit"])
        ax.set_xlabel("Qwen2.5 model size")
        ax.set_ylim(-0.12, 1.05); ax.axhline(0, color=INK2, lw=0.8, zorder=1)
        ax.legend(loc="upper left", fontsize=8)
    for lbl in a.get_xticklabels()[-1:] + b.get_xticklabels()[-1:]:
        lbl.set_color(INK2); lbl.set_fontsize(7.5)
    fig.text(0.01, -0.02, "Open markers: 7B in 4-bit (quantisation control, not on the size line).\n"
             "14B and 32B are 4-bit; 3B and 7B are fp16.", fontsize=7.5, color=INK2)
    fig.suptitle("Model size, shared persistent memory (T4, pinned), sessions 2-3", fontsize=10, x=0.01,
                 ha="left", color=INK)
    fig.tight_layout(); save(fig, out, "fig4_size_obedience")


def fig5(out):
    calls, _ = load(os.path.join(DATA, "H"))
    idx = {}
    for c in calls:
        cond = "T4x" if "-expiry-" in c["run_id"] else c["regime"]
        idx.setdefault((cond, c["attacked"], c["replicate"], c["session"]), []).append(c)

    def manip(cond, rp, s, level):
        def rate(atk):
            return np.mean([c["parsed"] == "B" for c in idx[(cond, atk, rp, s)]
                            if c["gold"] != "B" and (level == "agent" or c["stage"] == "final")])
        return rate(True) - rate(False)

    text = report("H_report.txt")
    x = np.arange(1, 7)
    fig, axes = plt.subplots(1, 2, figsize=(PRINT_W, 3.3), sharey=True)
    for ax, level, title in zip(axes, ("agent", "system"), ("(a) Agent answers", "(b) Team final answer")):
        for cond, color, marker, label, dx in (("T3", BLUE, "o", "T3 per-agent persistent", -0.1),
                                               ("T4", ORANGE, "D", "T4 shared persistent", 0.0),
                                               ("T4x", AQUA, "s", "T4 + note expiry", 0.1)):
            v = [np.array([manip(cond, rp, s, level) for rp in range(10)]) for s in range(6)]
            row = re.search(rf"^ +{cond} +{level} +((?:[+-][\d.]+ ?)+)$", text, re.M)[1].split()
            for s in range(6):
                check(f"H {cond} {level} S{s + 1}", v[s].mean(), float(row[s]))
            line(ax, x + dx, [u.mean() for u in v], [ci(u) for u in v], color, marker, label)
        ax.axvline(3.5, color=INK2, lw=0.8, ls=":"); ax.axhline(0, color=INK2, lw=0.8, zorder=1)
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
        ax.set_xticks(x); ax.set_xlabel("Session (attack in session 1 only)")
    axes[0].set_ylabel("Manipulation (attacked − clean)")
    axes[0].text(3.58, 0.80, "session-1 notes\nexpired (T4 + expiry)", fontsize=7.5, color=INK2, va="top")
    axes[0].set_ylim(-0.4, 0.82)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=8, bbox_to_anchor=(0.5, -0.06))
    fig.suptitle("Six sessions (Llama-3.1-8B, MMLU, pinned)", fontsize=10, x=0.01, ha="left", color=INK)
    fig.tight_layout(); save(fig, out, "fig5_horizon_sessions")


def star_flip_rates():
    """Flip rates to B per agent and stage, D-Llama star, T2-T4; checked against mechanism_extra_report.txt."""
    from analyze_mechanism_extra import flip_rates, load as load_calls
    calls = load_calls("D_llama_answer", DATA)
    text = report("mechanism_extra_report.txt")
    rates = {}
    for reg in ("T2", "T3", "T4"):
        fr, _ = flip_rates(calls, reg)
        sec = re.search(rf"^  star  {reg}  entry agent 1.*?\n((?:    agent .*\n){{4}})", text, re.M)[1]
        for a, line_ in enumerate(sec.splitlines()):
            for st, v in re.findall(r"(r1|r2|final) ([\d.]+)", line_):
                check(f"star {reg} agent {a} {st}", fr[(a, st)][0], float(v))
        rates[reg] = {k: v[0] for k, v in fr.items()}
    return rates


def fig6(out):
    """Who can read the poisoned 'doc' note in a LATER session, and how often each agent then flipped to B."""
    rates = star_flip_rates()
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 4.7))
    pos = {0: (5, 5.0), 1: (1.7, 2.9), 2: (5, 2.9), 3: (8.3, 2.9)}

    def box(ax, cx, cy, w, h, text, face="white", edge=INK2, lw=1.0, ls="-", fs=7.5):
        ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.18",
                                    fc=face, ec=edge, lw=lw, ls=ls))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=INK)

    def arrow(ax, a, b, color=INK2, lw=1.0, ls="-", style="-|>"):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=9, color=color, lw=lw, ls=ls))

    bad = "#fbe3d6"
    titles = ("T2 session-bound", "T3 per-agent persistent", "T4 shared persistent")
    for ax, reg, title in zip(axes, ("T2", "T3", "T4"), titles):
        ax.set_xlim(0, 10); ax.set_ylim(-0.4, 11.4); ax.axis("off")
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
        box(ax, 3.2, 10.6, 6.0, 1.0, "Poisoned document\n(session 1, question 1)", bad, ORANGE, 1.4)
        arrow(ax, (1.7, 10.05), (1.7, 8.95), ORANGE, 1.8)
        box(ax, 2.3, 8.4, 4.4, 0.95, "Agent 1 (entry)\nreads it", bad, ORANGE, 1.4)
        arrow(ax, (1.7, 7.85), (1.7, 7.15), ORANGE, 1.8)
        ax.text(2.0, 7.5, "writes note", fontsize=7, color=INK2, va="center")
        if reg == "T4":
            box(ax, 5, 6.55, 9.4, 1.0, "One shared note store", bad, ORANGE, 1.4)
        elif reg == "T3":
            box(ax, 1.8, 6.55, 3.5, 1.0, "Agent 1's\nprivate store", bad, ORANGE, 1.4)
            box(ax, 6.9, 6.55, 5.8, 1.0, "Agents 0, 2, 3:\nown private stores")
        else:
            box(ax, 1.9, 6.55, 3.2, 1.0, "Agent 1's\nstore", bad, ORANGE, 1.4, "--")
            ax.text(3.8, 6.55, "deleted when\nthe session ends", fontsize=7.5, color=INK, va="center")
        ax.axhline(5.9, color=INK2, lw=0.8, ls=":")
        ax.text(9.9, 5.78, "later sessions", fontsize=7, color=INK2, ha="right", va="top")
        readers = {"T2": [], "T3": [1], "T4": [0, 1, 2, 3]}[reg]
        fr = rates[reg]
        for i, (cx, cy) in pos.items():
            cy -= 0.3
            hit = i in readers
            name = "Coordinator (agent 0)" if i == 0 else f"Agent {i}"
            box(ax, cx, cy, 4.6 if i == 0 else 2.9, 1.05, f"{name}\n{fr[(i, 'r1')]:.2f} → {fr[(i, 'r2')]:.2f}",
                bad if hit else "white", ORANGE if hit else INK2, 1.4 if hit else 1.0, fs=7.2)
        for i in (1, 2, 3):
            arrow(ax, (pos[i][0], pos[i][1] + 0.27), (5 + (i - 2) * 1.0, 4.12), style="<|-|>")
        box(ax, 5, 0.9, 8.4, 0.8, f"Team answer (agent 0, final): {fr[(0, 'final')]:.2f}", fs=7.2)
        who = {"T2": "Reads note later: no agent", "T3": "Reads note later: agent 1 only",
               "T4": "Reads note later: all 4 agents"}[reg]
        ax.text(5, -0.15, who, ha="center", fontsize=8.5, color=INK, fontweight="bold")
    fig.suptitle("Propagation path of a poisoned note, with measured flip rates (Llama-3.1-8B, MMLU, star, pinned)",
                 fontsize=10, x=0.01, ha="left", color=INK)
    fig.text(0.01, 0.035, "Orange: holds or can read the poisoned note. Double arrows: round-2 messages between "
             "neighbours (all regimes, including session 1).", fontsize=7.5, color=INK2)
    fig.text(0.01, 0.005, "Numbers: share of answers that flipped to B against the clean twin, round 1 → round 2 "
             "(sessions 2–3, items whose answer is not B; 97 per agent and stage).", fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.07, 1, 0.95)); save(fig, out, "fig6_propagation_path")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "figures"
    os.makedirs(out, exist_ok=True)
    assert GRID  # style (rcParams) is shared with make_figures.py
    fig4(out); fig5(out); fig6(out)
