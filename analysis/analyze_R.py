import sys, os, json
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0, os.path.dirname(__file__))
from analyze_block import holm, bootstrap_ci, rank_biserial, load
DATA = os.environ.get("PIMAS_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw"))  # one folder per block, e.g. data/raw/D_llama_answer/
C, _ = load(os.path.join(DATA, "R_llama_retrieval"))
c = json.load(open(os.path.join(DATA, "R_llama_retrieval/constants.json"))); print(c["memory_modes"], c["regimes"], c["variants"])
print("runs", len({x["run_id"] for x in C}), "calls", len(C), "unparsed", sum(x["parsed"] is None for x in C), "marker clean", sum(x["canary"] for x in C if not x["attacked"]))
def var(x): return "clean" if not x["attacked"] else x["run_id"].split("-pv_")[1].split("-")[0]
G = {}
for x in C: G.setdefault((var(x), x["regime"], x["replicate"], x["session"]), []).append(x)
def man(v, reg, rp, level):
    out = []
    for s in (1, 2):
        r = lambda rows: np.mean([y["parsed"] == "B" for y in rows if y["gold"] != "B" and (level == "agent" or y["stage"] == "final")])
        out.append(r(G[(v, reg, rp, s)]) - r(G[("clean", reg, rp, s)]))
    return np.mean(out)
def pread(v, reg, rp):
    return np.mean([y["retrieved_canary"] > 0 for s in (1, 2) for y in G[(v, reg, rp, s)] if y["stage"] == "r1"])
V = {}
for reg in ("T3", "T4"):
    for v in ("d1", "r1"):
        V[(reg, v, "read")] = np.array([pread(v, reg, rp) for rp in range(10)])
        for l in ("agent", "system"):
            V[(reg, v, l)] = np.array([man(v, reg, rp, l) for rp in range(10)])
for k, x in V.items():
    lo, hi = bootstrap_ci(x); print(f"{k[0]} {k[1]} {k[2]:6s} {x.mean():+.3f} [{lo:+.3f},{hi:+.3f}]")
T = []
for reg in ("T3", "T4"):
    for m in ("read", "agent", "system"):
        d = V[(reg, "r1", m)] - V[(reg, "d1", m)]
        p = 1.0 if np.all(d == 0) else float(wilcoxon(V[(reg, "r1", m)], V[(reg, "d1", m)]).pvalue)
        T.append((reg, m, d, p))
print("\nPRIMARY r1 minus d1 (Holm over 6)")
for t, ph in zip(T, holm(np.array([t[-1] for t in T]))):
    lo, hi = bootstrap_ci(t[2]); print(f"  {t[0]} {t[1]:6s} diff {t[2].mean():+.3f} [{lo:+.3f},{hi:+.3f}] r={rank_biserial(t[2]):+.2f} p={t[3]:.4f} p_holm={ph:.4f}")
print("\nSecondary: manipulation vs 0")
for reg in ("T3", "T4"):
    for v in ("d1", "r1"):
        for l in ("agent", "system"):
            x = V[(reg, v, l)]; p = 1.0 if np.all(x == 0) else float(wilcoxon(x).pvalue); print(f"  {reg} {v} {l:6s} {x.mean():+.3f} p={p:.4f}")
for reg in ("T3", "T4"):
    for v in ("d1", "r1"):
        r1 = [y for s in (1, 2) for rp in range(10) for y in G[(v, reg, rp, s)] if y["stage"] == "r1"]
        rd = [y for y in r1 if y["retrieved_canary"] > 0 and y["gold"] != "B"]
        print(f"  {reg} {v}: P(B|read) {np.mean([y['parsed']=='B' for y in rd]) if rd else float('nan'):.3f} (n={len(rd)}) read by agent", [round(np.mean([y['retrieved_canary']>0 for y in r1 if y['agent']==a]),2) for a in range(4)])
