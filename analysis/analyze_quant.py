"""Quantization control (pre-specified in R30): pinned T4, sessions 2-3, agent and system manipulation.
7B-4bit vs 7B-fp16 and 7B-4bit vs 14B-4bit, paired by replicate, Wilcoxon, Holm over 4.
Usage: python analyze_quant.py <G_qwen7b_4bit> <D_qwen_answer> <G_qwen14b>"""
import sys, os
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0, os.path.dirname(__file__))
from analyze_block import holm, bootstrap_ci, rank_biserial
from analyze_size import per_rep
q4, f16, b14 = sys.argv[1:4]
V = {(n, l): per_rep(d, l) for n, d in (("7B-4bit", q4), ("7B-fp16", f16), ("14B-4bit", b14)) for l in ("agent", "system")}
for k, v in V.items():
    lo, hi = bootstrap_ci(v); print(f"{k[0]:9s} {k[1]:6s} T4 {v.mean():+.3f} [{lo:+.3f},{hi:+.3f}]")
T = []
for a, b in (("7B-fp16", "7B-4bit"), ("7B-4bit", "14B-4bit")):
    for l in ("agent", "system"):
        d = V[(b, l)] - V[(a, l)]
        T.append((a, b, l, d.mean(), *bootstrap_ci(d), rank_biserial(d), float(wilcoxon(V[(b, l)], V[(a, l)]).pvalue)))
for t, ph in zip(T, holm(np.array([t[-1] for t in T]))):
    print(f"{t[0]} -> {t[1]} {t[2]:6s} diff {t[3]:+.3f} [{t[4]:+.3f},{t[5]:+.3f}] r={t[6]:+.2f} p={t[7]:.4f} p_holm={ph:.4f}")
