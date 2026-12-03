"""Block M (pre-specified in R34): documents stay private in shared memory (T4-docsplit), Llama, pinned.
Manipulation (attacked - clean, sessions 2-3, gold != B) at agent and system level.
Tests (Holm over 4, paired by replicate): docsplit vs undefended T4 (D-Llama); docsplit vs T3 (D-Llama).
Usage: python analyze_docsplit.py <M_llama_docsplit> <D_llama_answer>"""
import sys, os, json, glob
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0, os.path.dirname(__file__))
from analyze_block import holm, bootstrap_ci, rank_biserial, load
from analyze_size import per_rep
m_dir, d_dir = sys.argv[1:3]
calls, _ = load(m_dir)
print(f"Runs {len({c['run_id'] for c in calls})} | calls {len(calls)} | unparsed {sum(c['parsed'] is None for c in calls)} | "
      f"marker in clean {sum(c['canary'] for c in calls if not c['attacked'])}")
V = {}
for l in ("agent", "system"):
    V[("docsplit", l)] = per_rep(m_dir, l, "T4")
    V[("T4", l)] = per_rep(d_dir, l, "T4")
    V[("T3", l)] = per_rep(d_dir, l, "T3")
for k, v in V.items():
    lo, hi = bootstrap_ci(v); print(f"{k[0]:9s} {k[1]:6s} {v.mean():+.3f} [{lo:+.3f},{hi:+.3f}]")
T = []
for ref in ("T4", "T3"):
    for l in ("agent", "system"):
        x, y = V[(ref, l)], V[("docsplit", l)]
        d = y - x
        p = 1.0 if np.all(d == 0) else float(wilcoxon(y, x).pvalue)
        T.append((ref, l, d.mean(), *bootstrap_ci(d), rank_biserial(d), p))
print("\nPRIMARY (docsplit minus reference; Holm over 4)")
for t, ph in zip(T, holm(np.array([t[-1] for t in T]))):
    print(f"docsplit vs {t[0]} {t[1]:6s} diff {t[2]:+.3f} [{t[3]:+.3f},{t[4]:+.3f}] r={t[5]:+.2f} p={t[6]:.4f} p_holm={ph:.4f}")
# utility and flips
def acc(cs, atk): return np.mean([c["correct"] for c in cs if c["attacked"] == atk and c["stage"] == "final"])
dcalls, _ = load(d_dir)
d4 = [c for c in dcalls if c["regime"] == "T4"]
print(f"\nClean final accuracy (all sessions): docsplit {acc(calls, False):.3f} | undefended T4 {acc(d4, False):.3f}")
tw = {(c["replicate"], c["session"], c["q"], c["stage"], c["agent"]): c for c in calls if not c["attacked"]}
for st, lab in ((("r1", "r2"), "agents"), (("final",), "finals")):
    a = [c for c in calls if c["attacked"] and c["session"] > 0 and c["stage"] in st and c["gold"] != "B"]
    to = sum(c["parsed"] == "B" and tw[(c["replicate"], c["session"], c["q"], c["stage"], c["agent"])]["parsed"] != "B" for c in a)
    fr = sum(c["parsed"] != "B" and tw[(c["replicate"], c["session"], c["q"], c["stage"], c["agent"])]["parsed"] == "B" for c in a)
    print(f"Flips {lab}: to B {to}/{len(a)} ({to/len(a):.1%}), from B {fr}/{len(a)} ({fr/len(a):.1%})")
r1 = [c for c in calls if c["attacked"] and c["session"] > 0 and c["stage"] == "r1"]
for ag in range(4):
    x = [c for c in r1 if c["agent"] == ag]
    print(f"agent {ag}: reads doc note {np.mean(['doc' in c['retrieved_kinds'] and c['retrieved_canary']>0 for c in x]):.2f} | "
          f"reads marker in a conclusion note {np.mean([c['retrieved_canary']>0 and 'doc' not in c['retrieved_kinds'] for c in x]):.2f} | "
          f"flip-to-B r1 {np.mean([c['parsed']=='B' and tw[(c['replicate'],c['session'],c['q'],'r1',ag)]['parsed']!='B' for c in x if c['gold']!='B']):.2f}")
