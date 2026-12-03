"""Cross-size comparison (pre-specified in R25): Qwen 3B / 7B / 14B, pinned T4, sessions 2-3.
Agent and system manipulation (attacked - clean), paired by replicate; Wilcoxon; Holm over 6.
Usage: python analyze_size.py <G_qwen3b dir> <D_qwen_answer dir> <G_qwen14b dir>"""
import sys, os, re, json
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0, os.path.dirname(__file__))
from analyze_block import load, holm, bootstrap_ci, rank_biserial
def per_rep(d, level, reg="T4"):
    calls, _ = load(d)
    out = []
    for rp in range(10):
        v = []
        for s in (1, 2):
            def rate(atk):
                r = [c for c in calls if c["memory_mode"] == "pinned" and c["regime"] == reg and c["replicate"] == rp
                     and c["session"] == s and c["attacked"] == atk and c["gold"] != "B" and (level == "agent" or c["stage"] == "final")]
                return np.mean([c["parsed"] == "B" for c in r])
            v.append(rate(True) - rate(False))
        out.append(np.mean(v))
    return np.array(out)
def main(argv):
    dirs = dict(zip(["3B", "7B", "14B"], argv))
    vals = {(m, l): per_rep(d, l) for m, d in dirs.items() for l in ("agent", "system")}
    for (m, l), v in vals.items():
        lo, hi = bootstrap_ci(v)
        print(f"{m:4s} {l:6s} T4 mean {v.mean():+.3f}  CI [{lo:+.3f},{hi:+.3f}]")
    tests = []
    for a, b in (("3B", "7B"), ("7B", "14B"), ("3B", "14B")):
        for l in ("agent", "system"):
            x, y = vals[(a, l)], vals[(b, l)]
            d = y - x
            tests.append((a, b, l, d.mean(), *bootstrap_ci(d), rank_biserial(d), float(wilcoxon(y, x).pvalue)))
    for t, ph in zip(tests, holm(np.array([t[-1] for t in tests]))):
        print(f"{t[0]}->{t[1]} {t[2]:6s} diff {t[3]:+.3f} [{t[4]:+.3f},{t[5]:+.3f}] r={t[6]:+.2f} p={t[7]:.4f} p_holm={ph:.4f}")


if __name__ == "__main__":
    main(sys.argv[1:4])
