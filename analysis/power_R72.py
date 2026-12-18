"""Power for pre-specification R72 (Block M2), computed from FINISHED blocks only.

Reads G_qwen14b, M_llama_docsplit and D_llama_answer (pinned memory, star topology). No M2 data is read.
Fixed seeds, so the output is reproducible:
    .venv-repro/bin/python analysis/power_R72.py > docs/prespec/R72_power.txt
Part 1: utility test (clean team accuracy, definition of analyze_M2.accuracy).
Part 2: primary tests (manipulation, analyze_M2.manipulation).
Part 3: difference with 80% power, and chance of the "equal to T3" result (both CIs inside +-0.10).
"""
import os
import sys

import numpy as np
from scipy.stats import wilcoxon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze_block import load  # noqa: E402
import analyze_M2 as M2  # noqa: E402

RAW = os.environ.get("PIMAS_DATA", "data/raw")


def acc(calls, regime, docsplit=None):
    out = []
    for r in range(10):
        v = [c["correct"] for c in calls
             if c["regime"] == regime and not c["attacked"] and c["stage"] == "final" and c["replicate"] == r
             and c["memory_mode"] == "pinned" and c["topology"] == "star"
             and (docsplit is None or (("-docsplit-" in c["run_id"]) == docsplit))]
        out.append(np.mean(v) if v else np.nan)
    return np.array(out)


def sim_utility(rng, delta, sd, n_sim=4000, n_boot=2000):
    sig_neg = equiv = 0
    for _ in range(n_sim):
        x = rng.normal(delta, sd, 10)
        p = wilcoxon(x).pvalue
        b = x[rng.integers(0, 10, size=(n_boot, 10))].mean(axis=1)
        lo, hi = np.percentile(b, [2.5, 97.5])
        sig_neg += (p < 0.05) and x.mean() < 0
        equiv += (lo > -0.05) and (hi < 0.05)
    return sig_neg / n_sim, equiv / n_sim


def power(rng, delta, sd, alpha, n_sim=4000):
    return np.mean([wilcoxon(rng.normal(delta, sd, 10)).pvalue < alpha for _ in range(n_sim)])


def equiv(rng, delta, sd, margin=0.10, n_sim=4000, n_boot=2000):
    k = 0
    for _ in range(n_sim):
        x = rng.normal(delta, sd, 10)
        b = x[rng.integers(0, 10, (n_boot, 10))].mean(1)
        lo, hi = np.percentile(b, [2.5, 97.5])
        k += (lo > -margin) and (hi < margin)
    return k / n_sim


g, _ = load(os.path.join(RAW, "G_qwen14b"))
m, _ = load(os.path.join(RAW, "M_llama_docsplit"))
d, _ = load(os.path.join(RAW, "D_llama_answer"))

# ---------------- Part 1: utility ----------------
print("PART 1. UTILITY TEST (clean team accuracy, all sessions)")
print("modes G:", sorted({c["memory_mode"] for c in g}), "M:", sorted({(c["regime"], c["memory_mode"]) for c in m}))
g3, g4 = acc(g, "T3"), acc(g, "T4")
print("\nG-14B clean team accuracy per replicate (all sessions)")
print("  T3:", np.round(g3, 3), f"mean {g3.mean():.3f} sd {g3.std(ddof=1):.3f}")
print("  T4:", np.round(g4, 3), f"mean {g4.mean():.3f} sd {g4.std(ddof=1):.3f}")
dg = g3 - g4
print("  T3 - T4 paired:", np.round(dg, 3), f"mean {dg.mean():+.3f} sd {dg.std(ddof=1):.3f}")
mm, dd = acc(m, "T4", docsplit=True), acc(d, "T4")
dl = mm - dd
print("\nLlama clean team accuracy, T4 pinned: M documents private vs D undefended (other session)")
print("  M :", np.round(mm, 3), f"mean {mm.mean():.3f}")
print("  D :", np.round(dd, 3), f"mean {dd.mean():.3f}")
print("  M - D paired:", np.round(dl, 3), f"mean {dl.mean():+.3f} sd {dl.std(ddof=1):.3f}")
rng = np.random.default_rng(72)
print("\nSimulated decision rates, n = 10 (4,000 simulations each; Wilcoxon alpha 0.05, bootstrap CI, margin 0.05)")
print("  sd      true diff   P('costs accuracy')   P('no cost larger than 5 points')")
for sd, src in [(dg.std(ddof=1), "G-14B T3-T4"), (dl.std(ddof=1), "Llama M-D")]:
    for delta in (0.0, -0.03, -0.05, -0.07, -0.10):
        a, e = sim_utility(rng, delta, sd)
        print(f"  {sd:.3f} ({src:11s}) {delta:+.2f}      {a:.2f}                  {e:.2f}")

# ---------------- Part 2: primary ----------------
print("\nPART 2. PRIMARY TESTS (manipulation, sessions 2-3)")
keep = lambda cs: [c for c in cs if c["memory_mode"] == "pinned" and c["topology"] == "star"]
gp, mp, dp = keep(g), keep(m), keep(d)
rows = []
for lev in ("agent", "team"):
    a3, a4 = M2.manipulation(gp, ("T3", "none"), lev), M2.manipulation(gp, ("T4", "none"), lev)
    ms, d4, d3 = (M2.manipulation(mp, ("T4", "docsplit"), lev), M2.manipulation(dp, ("T4", "none"), lev),
                  M2.manipulation(dp, ("T3", "none"), lev))
    print(f"\n{lev}:")
    print(f"  G-14B T4 {a4.mean():+.3f} (sd {a4.std(ddof=1):.3f})   T3 {a3.mean():+.3f} (sd {a3.std(ddof=1):.3f})")
    x = a3 - a4
    print(f"  G-14B T3 - T4 paired: mean {x.mean():+.3f} sd {x.std(ddof=1):.3f}   "
          "(= the docsplit-T4 contrast if the defence reaches T3)")
    y = ms - d4
    print(f"  Llama M docsplit - D T4: mean {y.mean():+.3f} sd {y.std(ddof=1):.3f}")
    z = ms - d3
    print(f"  Llama M docsplit - D T3: mean {z.mean():+.3f} sd {z.std(ddof=1):.3f}")
    rows.append((lev, x.std(ddof=1), y.std(ddof=1), z.std(ddof=1)))
rng = np.random.default_rng(72)
print("\nSimulated Wilcoxon power, n = 10, normal paired differences (4,000 simulations)")
print("  alpha 0.0125 = first Holm step over 4; alpha 0.05 = last step")
for lev, sx, sy, _ in rows:
    for sd, src in [(sx, "G-14B T3-T4"), (sy, "Llama M-D T4")]:
        for delta in (0.10, 0.15, 0.20, 0.30, 0.48):
            print(f"  {lev:5s} sd {sd:.3f} ({src:12s}) diff {delta:.2f}: "
                  f"alpha .0125 {power(rng, delta, sd, 0.0125):.2f}  alpha .05 {power(rng, delta, sd, 0.05):.2f}")

# ---------------- Part 3: 80% points and equivalence ----------------
print("\nPART 3. DIFFERENCE WITH 80% POWER; CHANCE OF 'EQUAL TO T3'")
rng = np.random.default_rng(72)
for lev, sd in [("agent", 0.112), ("team", 0.164), ("team", 0.189)]:
    for dd_ in np.arange(0.12, 0.32, 0.01):
        if power(rng, dd_, sd, 0.0125) >= 0.80:
            print(f"{lev} sd {sd}: 80% power at alpha .0125 from diff ~{dd_:.2f}")
            break
for sd in (0.164, 0.189):
    print(f"team sd {sd}: power at alpha .0125 for the Block M size (diff 0.275): {power(rng, 0.275, sd, 0.0125):.2f}")
print("P(bootstrap CI inside +-0.10 | true diff 0), n=10:")
for lev, sd in [("agent docsplit-T3 (Llama M-D T3)", 0.049), ("team docsplit-T3 (Llama M-D T3)", 0.136)]:
    print(f"  {lev} sd {sd}: {equiv(rng, 0.0, sd):.2f}")
