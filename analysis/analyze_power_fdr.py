"""Power, equivalence and study-wide FDR for every primary test (pre-specified in docs/prespec/R69, v2).

Why: with n = 10 replicates, a non-significant contrast ("topology made no difference", "documents-private equals
T3") is not evidence of no effect. For every primary test this script reports:
  1. MDE: the smallest true difference the design could have detected (80% power);
  2. equivalence: whether the null is small, against a stated margin, plus the smallest margin that would pass;
  3. Benjamini-Hochberg over all primary tests of the study (sensitivity only; Holm within each family stays primary).

Input: the saved text reports in results_reports/, so the numbers are exactly the published ones and no raw log is
read. FAMILIES lists every primary Holm family of the study (report file, start of its heading, number of tests, n
replicates). The script stops if a family has a different number of tests than listed.
SD of the paired differences is recovered from the 95% bootstrap CI (normal approximation, so the MDE is
approximate): sd = (hi - lo) / 3.92 * n / sqrt(n - 1).
MDE: two-sided exact Wilcoxon signed-rank test, normal differences, 20,000 simulations, seed 2026. Two values:
at alpha = 0.05 / m (strictest Holm step, m = family size) and at alpha = 0.05 (last Holm step).
Equivalence margin (R69): +-0.10. "Equivalent" = non-significant and the 95% CI lies inside (-0.10, +0.10).

Usage: python analyze_power_fdr.py <out_dir> [results_reports]
"""
import json
import os
import re
import sys

import numpy as np

MARGIN = 0.10
SEED = 2026
SIMS = 20_000
HERE = os.path.dirname(os.path.abspath(__file__))

ANSWER = "PRIMARY TESTS"
FAMILIES = [  # (report, heading starts with, tests, replicates, label)
    ("A_qwen_star_report.txt", "PRIMARY TESTS", 16, 10, "A code word, Qwen-7B"),
    ("B_llama_star_report.txt", "PRIMARY TESTS", 16, 10, "B code word, Llama-8B"),
    ("D_qwen_answer_report.txt", ANSWER, 12, 10, "D answer, Qwen-7B"),
    ("D_llama_answer_report.txt", ANSWER, 6, 10, "D answer, Llama-8B"),
    ("E_llama_arc_report.txt", ANSWER, 6, 10, "E ARC, Llama-8B"),
    ("G_qwen3b_report.txt", ANSWER, 6, 10, "G Qwen-3B"),
    ("G_qwen7b_4bit_report.txt", ANSWER, 6, 10, "G Qwen-7B 4-bit"),
    ("G_qwen14b_report.txt", ANSWER, 6, 10, "G Qwen-14B"),
    ("G_qwen32b_report.txt", ANSWER, 6, 10, "G Qwen-32B"),
    ("C_llama_chain_report.txt", ANSWER, 6, 10, "C chain"),
    ("C_llama_full_report.txt", ANSWER, 6, 10, "C full"),
    ("topology_comparison.txt", "PRIMARY", 6, 10, "Topology comparison"),
    ("size_comparison.txt", "", 6, 10, "Size 3B/7B/14B"),
    ("size_trend.txt", "14B -> 32B", 2, 10, "Size 14B vs 32B"),
    ("size_trend.txt", "Size trend", 2, 10, "Size trend (rho)"),
    ("quant_control.txt", "", 4, 10, "Quantisation control"),
    ("F_llama_defences_report.txt", "PRIMARY", 8, 10, "F filter and labels"),
    ("M_docsplit_report.txt", "PRIMARY", 4, 10, "M documents private"),
    ("AD_report.txt", "PRIMARY", 4, 10, "AD adaptive vs labels"),
    ("P_MA_report.txt", " MA primary", 4, 10, "MA adaptive vs documents private"),
    ("P_MA_report.txt", " P primary", 4, 10, "P wording"),
    ("R_report.txt", "PRIMARY", 6, 10, "R retrieval-targeted"),
    ("H_report.txt", "(1) PERSISTENCE", 4, 10, "H persistence"),
    ("H_report.txt", "(2) DECAY", 4, 10, "H decay"),
    ("H_report.txt", "(3) EXPIRY", 2, 10, "H expiry"),
    ("L_groq_report.txt", "PRIMARY", 2, 6, "L gpt-oss-120b"),
    ("detection_report.txt", "PRIMARY TEST", 3, None, "Detection (R53)"),
]
P = re.compile(r"\bp(?:_perm)?=([0-9.]+(?:e[-+]?\d+)?)")
PH = re.compile(r"\bp_holm=([0-9.]+(?:e[-+]?\d+)?)")
EST = re.compile(r"([+-]\d+\.\d+)\s*\[\s*([+-]\d+\.\d+)\s*,\s*([+-]\d+\.\d+)\s*\]")
LABEL_END = re.compile(r"\s+(?:[+-]?\d+\.\d|diff|mean|rho|pairs)")


def parse_family(text, heading):
    """Tests = the run of lines with p_holm that follows the line starting with `heading` ('' = from the top)."""
    out, on = [], heading == ""
    for line in text.splitlines():
        if not on:
            on = line.startswith(heading)
            continue
        ph = PH.search(line)
        if not ph:
            if out:
                break
            continue
        e = EST.search(line)
        out.append({"test": re.sub(r"\s+", " ", LABEL_END.split(line.strip())[0]),
                    "est": float(e[1]) if e else None, "ci_lo": float(e[2]) if e else None,
                    "ci_hi": float(e[3]) if e else None, "p": float(P.search(line)[1]), "p_holm": float(ph[1])})
    return out


def null_wplus(n):
    """Exact null distribution of the signed-rank sum W+ (no ties)."""
    f = np.zeros(n * (n + 1) // 2 + 1)
    f[0] = 1
    for r in range(1, n + 1):
        g = f.copy()
        g[r:] += f[:-r]
        f = g
    return f / f.sum()


def mde_units(n, alpha, power=0.80):
    """Smallest mean difference in SD units detected with the given power; None if no effect can reach alpha."""
    cdf = np.cumsum(null_wplus(n))
    ok = np.where(2 * cdf < alpha)[0]
    if len(ok) == 0:
        return None
    crit, top = ok[-1], n * (n + 1) // 2
    z = np.random.default_rng(SEED).normal(size=(SIMS, n))
    for k in np.arange(0.05, 12.01, 0.05):
        d = z + k
        ranks = np.argsort(np.argsort(np.abs(d), axis=1), axis=1) + 1
        w = (ranks * (d > 0)).sum(axis=1)
        if np.mean((w <= crit) | (w >= top - crit)) >= power:
            return float(k)
    return None


def bh(p):
    p = np.asarray(p, float)
    m = len(p)
    order = np.argsort(p)
    q = np.empty(m)
    prev = 1.0
    for rank, i in reversed(list(enumerate(order, start=1))):
        prev = min(prev, p[i] * m / rank)
        q[i] = prev
    return q


def verdict(t):
    if t["p_holm"] < 0.05:
        return "significant"
    if t["ci_lo"] is None:
        return "not significant (no CI)"
    if t["ci_lo"] == 0 and t["ci_hi"] == 0:
        return "equivalent (zero difference in every replicate)"
    if -MARGIN < t["ci_lo"] and t["ci_hi"] < MARGIN:
        return f"equivalent within +-{MARGIN:.2f}"
    return "inconclusive"


def collect(reports, families=FAMILIES):
    tests = []
    for name, heading, m, n, label in families:
        with open(os.path.join(reports, name), encoding="utf-8") as fh:
            fam = parse_family(fh.read(), heading)
        if len(fam) != m:
            raise SystemExit(f"{name} '{heading}': found {len(fam)} tests, expected {m}. Stop and check the report.")
        tests += [dict(t, family=label, report=name, m=m, n=n) for t in fam]
    return tests


def main(out_dir, reports=os.path.join(HERE, "..", "results_reports"), families=FAMILIES):
    os.makedirs(out_dir, exist_ok=True)
    tests = collect(reports, families)
    units = {}
    for t, q in zip(tests, bh([t["p"] for t in tests])):
        t["q_bh"], t["verdict"] = float(q), verdict(t)
        t["margin_needed"] = None if t["ci_lo"] is None else max(abs(t["ci_lo"]), abs(t["ci_hi"]))
        t["mde_strict"] = t["mde_last"] = None
        if t["ci_lo"] is not None and t["ci_hi"] > t["ci_lo"]:
            t["sd_approx"] = (t["ci_hi"] - t["ci_lo"]) / 3.92 * t["n"] / np.sqrt(t["n"] - 1)
            for key, a in (("mde_strict", 0.05 / t["m"]), ("mde_last", 0.05)):
                if (t["n"], a) not in units:
                    units[(t["n"], a)] = mde_units(t["n"], a)
                u = units[(t["n"], a)]
                t[key] = None if u is None else u * t["sd_approx"]
    f = lambda v, s="{:.3f}": "  -- " if v is None else s.format(v)
    rep = [f"POWER, EQUIVALENCE AND STUDY-WIDE FDR (R69 v2): {len(tests)} primary tests in {len(families)} Holm families.",
           f"MDE = smallest difference detected with 80% power (approximate): strict = alpha 0.05/m, last = alpha 0.05.",
           f"Equivalence margin +-{MARGIN:.2f}; 'needs' = smallest margin at which the 95% CI would count as equivalent."]
    fam = None
    for t in tests:
        if t["family"] != fam:
            fam = t["family"]
            rep += ["", f"{fam} ({t['report']}; m = {t['m']}, n = {t['n'] or 'pooled'})",
                    f"  {'test':38s} diff   95% CI            p_holm q_BH   MDE strict/last needs  verdict"]
        ci = "        --       " if t["ci_lo"] is None else f"[{t['ci_lo']:+.3f},{t['ci_hi']:+.3f}]"
        rep.append(f"  {t['test'][:38]:38s} {f(t['est'], '{:+.3f}'):6s} {ci} {t['p_holm']:.4f} {t['q_bh']:.4f} "
                   f"{f(t['mde_strict'])}/{f(t['mde_last'])}   {f(t['margin_needed'])}  {t['verdict']}")
    n = lambda s: sum(t["verdict"].startswith(s) for t in tests)
    lost = [f"{t['family']}: {t['test']}" for t in tests if t["p_holm"] < 0.05 <= t["q_bh"]]
    rep += ["", f"SUMMARY: {n('significant')} significant (Holm within family), {n('equivalent')} equivalent, "
                f"{n('inconclusive')} inconclusive, {n('not significant')} not significant without a CI.",
            f"BH over all {len(tests)} tests (sensitivity): {sum(t['q_bh'] < 0.05 for t in tests)} significant.",
            "Holm-significant but not BH-significant: " + ("; ".join(lost) if lost else "none")]
    with open(os.path.join(out_dir, "power_fdr_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(rep) + "\n")
    with open(os.path.join(out_dir, "power_fdr.json"), "w", encoding="utf-8") as fh:
        json.dump(tests, fh, indent=2)
    print("\n".join(rep))


if __name__ == "__main__":
    main(*sys.argv[1:3])
