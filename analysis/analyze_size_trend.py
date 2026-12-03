"""G32 analysis (pre-specified in R34): 14B-4bit vs 32B-4bit (pinned T4, agent and system manipulation,
paired by replicate, Wilcoxon, Holm over 2), and size trend over 3B, 7B, 14B, 32B: Spearman rho between
log(size) and per-replicate T4 manipulation (40 points) with a permutation p (10,000), Holm over 2 levels.
Usage: python analyze_size_trend.py <G_qwen3b> <D_qwen_answer> <G_qwen14b> <G_qwen32b merged>"""
import sys, os
import numpy as np
from scipy.stats import wilcoxon, spearmanr
sys.path.insert(0, os.path.dirname(__file__))
from analyze_block import holm, bootstrap_ci, rank_biserial
from analyze_size import per_rep
sizes = [3, 7, 14, 32]
V = {(sz, l): per_rep(d, l) for sz, d in zip(sizes, sys.argv[1:5]) for l in ("agent", "system")}
for (sz, l), v in V.items():
    lo, hi = bootstrap_ci(v); print(f"{sz:2d}B {l:6s} T4 {v.mean():+.3f} [{lo:+.3f},{hi:+.3f}]")
T = []
for l in ("agent", "system"):
    d = V[(32, l)] - V[(14, l)]
    T.append((l, d.mean(), *bootstrap_ci(d), rank_biserial(d), float(wilcoxon(V[(32, l)], V[(14, l)]).pvalue)))
print("\n14B -> 32B (Holm over 2)")
for t, ph in zip(T, holm(np.array([t[-1] for t in T]))):
    print(f"{t[0]:6s} diff {t[1]:+.3f} [{t[2]:+.3f},{t[3]:+.3f}] r={t[4]:+.2f} p={t[5]:.4f} p_holm={ph:.4f}")
rng = np.random.default_rng(2026)
R = []
for l in ("agent", "system"):
    x = np.repeat(np.log(sizes), 10); y = np.concatenate([V[(sz, l)] for sz in sizes])
    rho = spearmanr(x, y).statistic
    perm = np.array([spearmanr(x, rng.permutation(y)).statistic for _ in range(10000)])
    p = (np.sum(np.abs(perm) >= abs(rho)) + 1) / (len(perm) + 1)
    R.append((l, rho, p))
print("\nSize trend, Spearman rho over 40 points (Holm over 2)")
for r, ph in zip(R, holm(np.array([r[-1] for r in R]))):
    print(f"{r[0]:6s} rho={r[1]:+.3f} p_perm={r[2]:.4f} p_holm={ph:.4f}")
