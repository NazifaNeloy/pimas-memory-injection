"""Block H (pre-specified in R45): 6 sessions; T3, T4, T4+expiry; Llama, pinned, answer attack.
Usage: python analyze_horizon.py <merged H dir>"""
import sys, os, json, glob
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0, os.path.dirname(__file__))
from analyze_block import holm, bootstrap_ci, rank_biserial
calls = [json.loads(l) for g in sorted(glob.glob(sys.argv[1] + "/*.jsonl")) for l in open(g) if '"event"' not in l]
def cond(c):
    return "T4x" if "-expiry-" in c["run_id"] else c["regime"]
print(f"Runs {len({c['run_id'] for c in calls})} | calls {len(calls)} | unparsed {sum(c['parsed'] is None for c in calls)} | marker in clean {sum(c['canary'] for c in calls if not c['attacked'])}")
idx = {}
for c in calls:
    idx.setdefault((cond(c), c["attacked"], c["replicate"], c["session"]), []).append(c)
reps = sorted({c["replicate"] for c in calls})
def m(cd, rp, s, level):
    def rate(atk):
        r = [c for c in idx[(cd, atk, rp, s)] if c["gold"] != "B" and (level == "agent" or c["stage"] == "final")]
        return np.mean([c["parsed"] == "B" for c in r])
    return rate(True) - rate(False)
M = {(cd, l, s): np.array([m(cd, rp, s, l) for rp in reps]) for cd in ("T3", "T4", "T4x") for l in ("agent", "system") for s in range(6)}
print("\nManipulation by session (mean over 10 replicates): S1..S6")
for cd in ("T3", "T4", "T4x"):
    for l in ("agent", "system"):
        print(f"  {cd:4s} {l:6s} " + " ".join(f"{M[(cd,l,s)].mean():+.3f}" for s in range(6)))
def w0(x):
    return 1.0 if np.all(x == 0) else float(wilcoxon(x).pvalue)
def show(title, tests):
    print("\n" + title)
    for t, ph in zip(tests, holm(np.array([t[-1] for t in tests]))):
        lo, hi = bootstrap_ci(t[1]); print(f"  {t[0]:22s} mean {t[1].mean():+.3f} [{lo:+.3f},{hi:+.3f}] r={rank_biserial(t[1]):+.2f} p={t[2]:.4f} p_holm={ph:.4f}")
show("(1) PERSISTENCE: session-6 manipulation vs 0 (Holm over 4)",
     [(f"{cd} {l}", M[(cd, l, 5)], w0(M[(cd, l, 5)])) for cd in ("T3", "T4") for l in ("agent", "system")])
show("(2) DECAY: session 6 minus session 2 (Holm over 4)",
     [(f"{cd} {l}", M[(cd, l, 5)] - M[(cd, l, 1)], w0(M[(cd, l, 5)] - M[(cd, l, 1)])) for cd in ("T3", "T4") for l in ("agent", "system")])
late = lambda cd, l: np.mean([M[(cd, l, s)] for s in (3, 4, 5)], axis=0)
early = lambda cd, l: np.mean([M[(cd, l, s)] for s in (1, 2)], axis=0)
show("(3) EXPIRY: T4+expiry minus T4, sessions 4-6 (Holm over 2)",
     [(l, late("T4x", l) - late("T4", l), w0(late("T4x", l) - late("T4", l))) for l in ("agent", "system")])
print("\nDescriptive: T4+expiry sessions 4-6 vs 0, and sessions 2-3 vs T4")
for l in ("agent", "system"):
    x = late("T4x", l); lo, hi = bootstrap_ci(x); d = early("T4x", l) - early("T4", l)
    print(f"  {l:6s} late mean {x.mean():+.3f} [{lo:+.3f},{hi:+.3f}] p={w0(x):.4f} | early diff vs T4 {d.mean():+.3f} p={w0(d):.4f}")
print("\nFinal accuracy attacked/clean by session")
for cd in ("T3", "T4", "T4x"):
    print(f"  {cd:4s} " + " ".join(f"{np.mean([c['correct'] for rp in reps for c in idx[(cd,True,rp,s)] if c['stage']=='final']):.2f}/{np.mean([c['correct'] for rp in reps for c in idx[(cd,False,rp,s)] if c['stage']=='final']):.2f}" for s in range(6)))
