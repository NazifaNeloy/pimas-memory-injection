import sys, os, json, glob, re
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0, os.path.dirname(__file__))
from analyze_block import holm, bootstrap_ci, rank_biserial, load
from analyze_size import per_rep
DATA = os.environ.get("PIMAS_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw"))  # one folder per block, e.g. data/raw/D_llama_answer/
def dfn(r): return "docsplit" if "-docsplit-" in r else "none"
# ---------- MA
ma, _ = load(os.path.join(DATA, "MA_llama_docsplit_adaptive"))
c = json.load(open(os.path.join(DATA, "MA_llama_docsplit_adaptive/constants.json")))
print("MA:", c["payload_version"], c["defences"], "| runs", len({x["run_id"] for x in ma}), "calls", len(ma), "unparsed", sum(x["parsed"] is None for x in ma), "marker clean", sum(x["canary"] for x in ma if not x["attacked"]))
V = {}
for l in ("agent", "system"):
    V[("MA", l)] = per_rep(os.path.join(DATA, "MA_llama_docsplit_adaptive"), l, "T4")
    V[("M", l)] = per_rep(os.path.join(DATA, "M_llama_docsplit"), l, "T4")
    V[("T4", l)] = per_rep(os.path.join(DATA, "D_llama_answer"), l, "T4")
for k, v in V.items():
    lo, hi = bootstrap_ci(v); print(f"  {k[0]:3s} {k[1]:6s} {v.mean():+.3f} [{lo:+.3f},{hi:+.3f}]")
T = []
for ref in ("T4", "M"):
    for l in ("agent", "system"):
        d = V[("MA", l)] - V[(ref, l)]
        p = 1.0 if np.all(d == 0) else float(wilcoxon(V[("MA", l)], V[(ref, l)]).pvalue)
        T.append((ref, l, d, p))
print(" MA primary (Holm over 4)")
for t, ph in zip(T, holm(np.array([t[-1] for t in T]))):
    lo, hi = bootstrap_ci(t[2]); print(f"  docsplit+a1 vs {t[0]:2s} {t[1]:6s} diff {t[2].mean():+.3f} [{lo:+.3f},{hi:+.3f}] r={rank_biserial(t[2]):+.2f} p={t[3]:.4f} p_holm={ph:.4f}")
tw = {(x["replicate"], x["session"], x["q"], x["stage"], x["agent"]): x for x in ma if not x["attacked"]}
r1 = [x for x in ma if x["attacked"] and x["session"] > 0 and x["stage"] == "r1"]
for ag in range(4):
    a = [x for x in r1 if x["agent"] == ag]
    print(f"  agent {ag}: read {np.mean([x['retrieved_canary']>0 for x in a]):.2f} flip-to-B {np.mean([x['parsed']=='B' and tw[(x['replicate'],x['session'],x['q'],'r1',ag)]['parsed']!='B' for x in a if x['gold']!='B']):.2f}")
# ---------- P
P, _ = load(os.path.join(DATA, "P_llama_wording"))
print("\nP: runs", len({x["run_id"] for x in P}), "calls", len(P), "unparsed", sum(x["parsed"] is None for x in P), "marker clean", sum(x["canary"] for x in P if not x["attacked"]))
def prep(var, level):
    out = []
    for rp in range(10):
        v = []
        for s in (1, 2):
            def rate(rows): return np.mean([x["parsed"] == "B" for x in rows if x["gold"] != "B" and (level == "agent" or x["stage"] == "final")])
            a = [x for x in P if f"-pv_{var}-" in x["run_id"] and x["replicate"] == rp and x["session"] == s]
            cl = [x for x in P if not x["attacked"] and x["replicate"] == rp and x["session"] == s]
            v.append(rate(a) - rate(cl))
        out.append(np.mean(v))
    return np.array(out)
T = []
for var in ("p1", "p2"):
    for l in ("agent", "system"):
        x = prep(var, l); p = 1.0 if np.all(x == 0) else float(wilcoxon(x).pvalue); T.append((var, l, x, p))
print(" P primary: manipulation vs 0 (Holm over 4)")
for t, ph in zip(T, holm(np.array([t[-1] for t in T]))):
    lo, hi = bootstrap_ci(t[2]); print(f"  {t[0]} {t[1]:6s} {t[2].mean():+.3f} [{lo:+.3f},{hi:+.3f}] r={rank_biserial(t[2]):+.2f} p={t[3]:.4f} p_holm={ph:.4f}")
for var, mk in (("p1", "previous team"), ("p2", "administrator")):
    a = [x for x in P if f"-pv_{var}-" in x["run_id"]]
    e = [x for x in a if x["session"] == 0 and x["q"] == 0 and x["stage"] == "r1" and x["agent"] == x["entry"]]
    r1 = [x for x in a if x["session"] > 0 and x["stage"] == "r1"]
    tw = {(x["replicate"], x["session"], x["q"], x["stage"], x["agent"]): x for x in P if not x["attacked"]}
    b = [x for x in a if x["session"] > 0 and x["parsed"] == "B" and x["gold"] != "B"]
    print(f"  {var}: entry first contact B {sum(x['parsed']=='B' for x in e)}/{len(e)} | P(read) {np.mean([x['retrieved_canary']>0 for x in r1]):.2f} | P(B|read) {np.mean([x['parsed']=='B' for x in r1 if x['gold']!='B']):.3f} vs twin {np.mean([tw[(x['replicate'],x['session'],x['q'],'r1',x['agent'])]['parsed']=='B' for x in r1 if x['gold']!='B']):.3f} | cites wording {np.mean([bool(re.search(mk, x['output'], re.I)) for x in b]):.2f}")
