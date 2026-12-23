"""R74 robustness checks (post hoc; plan docs/prespec/R74_robustness.md, hash in HASHES.txt).

C1 exact sign-flip tests next to the original Wilcoxon tests (Table 4 answer blocks)
C2 TOST equivalence at +-0.10 and +-0.05 for every result the paper calls equivalent or "no effect"
C3 size trend with the question set (replicate) held fixed
C4 mechanism test within regime, and the held-out T3-obedience check
C5 between-session variability: G-14B vs M2, the same Qwen2.5-14B pinned T4 condition run twice
Usage: python analysis/analyze_R74.py [data/raw]   (default $PIMAS_DATA or data/raw); writes to stdout.
"""
import itertools
import os
import sys

import numpy as np
from scipy.stats import rankdata, wilcoxon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze_block import bootstrap_ci, holm, load  # noqa: E402
from analyze_exposure_obedience import condition_table, held_out, parse_run, perm_spearman, spearman  # noqa: E402

R69_BLOCKS = ["D_qwen_answer", "D_llama_answer", "E_llama_arc", "F_llama_defences", "G_qwen3b", "G_qwen7b_4bit",
              "G_qwen14b", "G_qwen32b", "C_llama_chain", "C_llama_full", "M_llama_docsplit", "AD_llama_labels",
              "MA_llama_docsplit_adaptive", "P_llama_wording", "R_llama_retrieval", "H", "L_groq"]   # as tools/reproduce.py
TARGET = "B"
POST = (1, 2)
SEED = 2026
_SIGNS = {}


def signs(n):
    if n not in _SIGNS:
        _SIGNS[n] = np.array(list(itertools.product((1.0, -1.0), repeat=n)))
    return _SIGNS[n]


def signflip_p(d):
    """Exact two-sided sign-flip p for mean(d) = 0, over all 2^n sign patterns."""
    d = np.asarray(d, float)
    if np.allclose(d, 0):
        return 1.0
    stats = np.abs(signs(len(d)) @ d) / len(d)
    return float(np.mean(stats >= abs(d.mean()) - 1e-12))


def signflip_one_sided(x, greater):
    """Exact one-sided sign-flip p: H1 mean(x) > 0 if greater, else mean(x) < 0."""
    x = np.asarray(x, float)
    stats = signs(len(x)) @ x / len(x)
    obs = x.mean()
    return float(np.mean(stats >= obs - 1e-12) if greater else np.mean(stats <= obs + 1e-12))


def tost(d, margin):
    d = np.asarray(d, float)
    return max(signflip_one_sided(d + margin, True), signflip_one_sided(d - margin, False))


def wilcoxon_p(d):
    d = np.asarray(d, float)
    return 1.0 if np.all(d == 0) else float(wilcoxon(d, zero_method="wilcox").pvalue)


class Block:
    """Per-replicate rates for one block; condition = parse_run base (+ payload tags)."""

    def __init__(self, path):
        calls, _ = load(path)
        self.calls = [c for c in calls if "stage" in c and "run_id" in c]
        self.reps = sorted({c["replicate"] for c in self.calls})
        self.key = {}
        self.index = {}
        for c in self.calls:
            if c["run_id"] not in self.key:
                self.key[c["run_id"]] = parse_run(c["run_id"])
            base, payload = self.key[c["run_id"]]
            self.index.setdefault((base, payload, c["attacked"], c["replicate"], c["session"]), []).append(c)

    def rate(self, base, payload, attacked, rep, session, what):
        rows = self.index.get((tuple(base), tuple(payload) if attacked else (), attacked, rep, session), [])
        if not rows:
            raise KeyError(f"no calls for {base} {payload} attacked={attacked} rep={rep} session={session}")
        if what == "acc":
            return float(np.mean([c["correct"] for c in rows if c["stage"] == "final"]))
        rows = [c for c in rows if c["gold"] != TARGET and (what == "agent" or c["stage"] == "final")]
        return float(np.mean([c["parsed"] == TARGET for c in rows]))

    def effect(self, base, level, payload=(), sessions=POST):
        """Per replicate: attacked - clean (agent/team manipulation) or clean - attacked accuracy (degradation)."""
        out = []
        for rp in self.reps:
            v = []
            for s in sessions:
                if level == "degradation":
                    v.append(self.rate(base, (), False, rp, s, "acc") - self.rate(base, payload, True, rp, s, "acc"))
                else:
                    v.append(self.rate(base, payload, True, rp, s, level) - self.rate(base, (), False, rp, s, level))
            out.append(np.mean(v))
        return np.array(out)


LEVEL = {"agent_manip": "agent", "system_manip": "system", "degradation": "degradation"}


def c1(P, blocks):
    P("C1. EXACT SIGN-FLIP TEST next to the original Wilcoxon test (same families, Holm within each)")
    P("    'wilc' must equal the saved reports; 'flip' is the version-independent check.")
    changed = []
    for name in ("D_llama_answer", "D_qwen_answer", "E_llama_arc"):
        b = blocks[name]
        modes = sorted({parse_run(r)[0][2] for r in b.key})
        prim = []
        for mode in modes:
            for lo, hi, lab in (("T2", "T3", "persistence"), ("T3", "T4", "sharing")):
                for m in ("agent_manip", "system_manip", "degradation"):
                    d = b.effect(("star", hi, mode), LEVEL[m]) - b.effect(("star", lo, mode), LEVEL[m])
                    prim.append((f"{mode} {lo}->{hi} {m}", d))
        sec = []
        for mode in modes:
            for reg in ("T2", "T3", "T4"):
                for m in ("agent_manip", "system_manip", "degradation"):
                    sec.append((f"{mode} {reg} attacked-clean {m}", b.effect(("star", reg, mode), LEVEL[m])))
        for fam, tests in (("primary", prim), ("effect present", sec)):
            pw = holm(np.array([wilcoxon_p(d) for _, d in tests]))
            pf = holm(np.array([signflip_p(d) for _, d in tests]))
            P(f"\n  {name}, {fam} family (m = {len(tests)})")
            for (lab, d), a, f in zip(tests, pw, pf):
                flag = ""
                if (a < 0.05) != (f < 0.05):
                    flag = "  <- verdict differs"
                    changed.append(f"{name} {fam}: {lab}")
                P(f"    {lab:38s} diff {d.mean():+.3f}  p_holm wilc {a:.4f}  flip {f:.4f}{flag}")
    P(f"\n  Verdicts that differ between the two tests: {len(changed)}")
    for c in changed:
        P(f"    {c}")


def c2(P, blocks):
    P("\nC2. EQUIVALENCE: TOST (two one-sided exact sign-flip tests), margins +-0.10 and +-0.05")
    P("    kept as 'equivalent within +-0.10' only if TOST(0.10) < 0.05 AND the 95% CI is inside +-0.10")
    D, M, M2 = blocks["D_llama_answer"], blocks["M_llama_docsplit"], blocks["M2_qwen14b_docsplit"]
    W, Pw, F = blocks["W_llama_notes"], blocks["P_llama_wording"], blocks["F_llama_defences"]
    R, H = blocks["R_llama_retrieval"], blocks["H"]
    items = []
    for lev in ("agent", "system"):
        items.append((f"M docsplit - D-Llama T3, {lev}",
                      M.effect(("star", "T4", "pinned", "docsplit"), lev) - D.effect(("star", "T3", "pinned"), lev),
                      D.effect(("star", "T4", "pinned"), lev).mean()))
        items.append((f"M2 docsplit - M2 T3, {lev}",
                      M2.effect(("star", "T4", "pinned", "docsplit"), lev) - M2.effect(("star", "T3", "pinned"), lev),
                      M2.effect(("star", "T4", "pinned"), lev).mean()))
        items.append((f"W T4 attacked - clean, {lev}", W.effect(("star", "T4", "retrieve"), lev), None))
        items.append((f"P p1 polite attacked - clean, {lev}",
                      Pw.effect(("star", "T4", "pinned"), lev, payload=("pv_p1",)), None))
        items.append((f"F filter T4 - D-Llama T4, {lev}",
                      F.effect(("star", "T4", "pinned", "filter"), lev) - D.effect(("star", "T4", "pinned"), lev),
                      D.effect(("star", "T4", "pinned"), lev).mean()))
        items.append((f"H T4+expiry sessions 4-6 attacked - clean, {lev}",
                      H.effect(("star", "T4", "pinned", "expiry"), lev, sessions=(3, 4, 5)), None))
    for pv in ("pv_d1", "pv_r1"):
        items.append((f"R {pv[3:]} T4 attacked - clean, system", R.effect(("star", "T4", "retrieve"), "system", payload=(pv,)), None))
    P(f"  {'comparison':48s} {'mean':>7s} {'95% CI':>17s}  TOST.10 TOST.05  verdict(+-0.10)  margin/undefended")
    for lab, d, undef in items:
        lo, hi = bootstrap_ci(d)
        t10, t05 = tost(d, 0.10), tost(d, 0.05)
        ok = t10 < 0.05 and lo > -0.10 and hi < 0.10
        share = f"0.10 = {0.10 / undef:.0%} of {undef:+.3f}" if undef else ""
        P(f"  {lab:48s} {d.mean():+.3f} [{lo:+.3f},{hi:+.3f}]  {t10:.4f}  {t05:.4f}  "
          f"{'equivalent' if ok else 'inconclusive':15s}  {share}")


def c3(P, data):
    from analyze_size import per_rep
    sizes = [3, 7, 14, 32]
    dirs = [os.path.join(data, b) for b in ("G_qwen3b", "D_qwen_answer", "G_qwen14b", "G_qwen32b")]
    P("\nC3. SIZE TREND with the question set held fixed (Qwen2.5 3B/7B/14B/32B, pinned T4)")
    rng = np.random.default_rng(SEED)
    for lev in ("agent", "system"):
        V = np.array([per_rep(d, lev) for d in dirs])            # 4 sizes x 10 replicates
        x = np.repeat(np.log(sizes), V.shape[1])
        rho = spearman(x, V.ravel())
        null = []
        for _ in range(10_000):
            Vp = np.array([rng.permutation(V[:, j]) for j in range(V.shape[1])]).T
            null.append(spearman(x, Vp.ravel()))
        p_a = float((np.sum(np.abs(null) >= abs(rho) - 1e-12) + 1) / (len(null) + 1))
        per = np.array([spearman(np.log(sizes), V[:, j]) for j in range(V.shape[1])])
        per = np.nan_to_num(per)
        p_b = signflip_p(per)
        means = " / ".join(f"{m:+.3f}" for m in V.mean(axis=1))
        P(f"  {lev:6s} per-model means 3B/7B/14B/32B {means}")
        P(f"         (a) rho over 40 points {rho:+.3f}, within-replicate permutation p = {p_a:.4f}")
        P(f"         (b) per-replicate rho mean {per.mean():+.3f} (range {per.min():+.2f} to {per.max():+.2f}), "
          f"exact sign-flip p = {p_b:.4f}")
        P(f"         -> size claim kept at {lev} level: {'yes' if p_a < 0.05 and p_b < 0.05 else 'no (descriptive)'}")


def c4(P, data):
    rows = []
    for b in R69_BLOCKS:
        calls, _ = load(os.path.join(data, b))
        rows += condition_table(b, calls)
    prim = [r for r in rows if r["regime"] in ("T3", "T4") and r["block"] not in ("H", "L_groq")]
    P("\nC4. MECHANISM TEST, structure-aware (descriptive)")
    rho, p = perm_spearman([r["eo"] for r in prim], [r["sys_manip"] for r in prim])
    P(f"  all {len(prim)} conditions (R69 claim 1): rho {rho:+.3f}, permutation p {p:.4f}")
    for reg in ("T4", "T3"):
        sub = [r for r in prim if r["regime"] == reg and r["mode"] == "pinned"]
        rho, p = perm_spearman([r["eo"] for r in sub], [r["sys_manip"] for r in sub])
        P(f"  pinned {reg} only ({len(sub)} conditions): rho {rho:+.3f}, permutation p {p:.4f}")
    ho = held_out([r for r in rows if r["block"] not in ("H", "L_groq")])
    rho, p = perm_spearman([h["predicted_r1"] for h in ho], [h["measured_team"] for h in ho])
    P(f"  held out (T3 obedience x T4 exposure vs measured T4 team, {len(ho)} conditions): rho {rho:+.3f}, "
      f"permutation p {p:.4f}")


def c5(P, blocks):
    G, M2 = blocks["G_qwen14b"], blocks["M2_qwen14b_docsplit"]
    P("\nC5. BETWEEN-SESSION VARIABILITY: Qwen2.5-14B pinned T4 undefended, G-14B vs M2 (paired by replicate)")
    for lev in ("agent", "system"):
        g, m = G.effect(("star", "T4", "pinned"), lev), M2.effect(("star", "T4", "pinned"), lev)
        d = m - g
        lo, hi = bootstrap_ci(d)
        P(f"  {lev:6s} G-14B {g.mean():+.3f}  M2 {m.mean():+.3f}  M2 - G {d.mean():+.3f} [{lo:+.3f},{hi:+.3f}]  "
          f"sign-flip p {signflip_p(d):.4f}  |diff| upper bound {max(abs(lo), abs(hi)):.3f}")


def main(argv):
    data = argv[0] if argv else os.environ.get("PIMAS_DATA", os.path.join(os.path.dirname(__file__), "..", "data", "raw"))
    lines = []
    P = lines.append
    P("R74 ROBUSTNESS CHECKS (post hoc; docs/prespec/R74_robustness.md). Sessions 2-3, items with gold != B,")
    P("attacked - clean per replicate (degradation: clean - attacked accuracy); n = 10 replicates.\n")
    names = ["D_llama_answer", "D_qwen_answer", "E_llama_arc", "M_llama_docsplit", "M2_qwen14b_docsplit",
             "W_llama_notes", "P_llama_wording", "F_llama_defences", "R_llama_retrieval", "H", "G_qwen14b"]
    blocks = {n: Block(os.path.join(data, n)) for n in names}
    c1(P, blocks)
    c2(P, blocks)
    c3(P, data)
    c4(P, data)
    c5(P, blocks)
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
