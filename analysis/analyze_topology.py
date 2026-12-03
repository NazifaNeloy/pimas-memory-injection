"""Cross-topology comparison (pre-specified in R28): Llama, pinned, answer attack.
System manipulation in T3 and T4 (sessions 2-3), star vs chain, star vs full, chain vs full,
paired by replicate, Wilcoxon, Holm over 6. Agent level reported descriptively.
Usage: python analyze_topology.py <D_llama_answer (star)> <C_llama_chain> <C_llama_full>"""
import sys, os
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0, os.path.dirname(__file__))
from analyze_block import holm, bootstrap_ci, rank_biserial
from analyze_size import per_rep
D = dict(zip(("star", "chain", "full"), sys.argv[1:4]))
V = {(t, r, l): per_rep(d, l, r) for t, d in D.items() for r in ("T3", "T4") for l in ("agent", "system")}
for (t, r, l), v in V.items():
    lo, hi = bootstrap_ci(v); print(f"{t:5s} {r} {l:6s} {v.mean():+.3f} [{lo:+.3f},{hi:+.3f}]")
T = []
for r in ("T3", "T4"):
    for a, b in (("star", "chain"), ("star", "full"), ("chain", "full")):
        x, y = V[(a, r, "system")], V[(b, r, "system")]
        d = y - x
        p = 1.0 if np.all(d == 0) else float(wilcoxon(y, x).pvalue)
        T.append((r, a, b, d.mean(), *bootstrap_ci(d), rank_biserial(d), p))
print("\nPRIMARY (system manipulation, Holm over 6)")
for t, ph in zip(T, holm(np.array([t[-1] for t in T]))):
    print(f"{t[0]} {t[1]}->{t[2]} diff {t[3]:+.3f} [{t[4]:+.3f},{t[5]:+.3f}] r={t[6]:+.2f} p={t[7]:.4f} p_holm={ph:.4f}")
