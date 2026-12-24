"""R75: mixed-effects logistic regression, the Stage 2 secondary analysis.
Pre-specification: docs/prespec/R75_mixed_effects.md (hash in docs/prespec/HASHES.txt).

  python analysis/analyze_R75.py [data_root]      real analysis (run once) -> results_reports/R75_mixed_effects_report.txt
  python analysis/analyze_R75.py --out DIR        same, data from $PIMAS_DATA, report written to DIR (used by tools/reproduce.py)
  python analysis/analyze_R75.py --dryrun [N]     N simulated datasets (default 100) -> results_reports/R75_dryrun.txt

Needs R with lme4 and jsonlite (docs/prespec/R75_environment.txt). R_LIBS_USER defaults to ~/R-libs/pimas.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict

import numpy as np
from scipy.stats import wilcoxon

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DATA = os.environ.get("PIMAS_DATA", os.path.join(ROOT, "data", "raw"))
RSCRIPT = os.path.join(ROOT, "analysis", "R75_glmm.R")
R_LIB = os.environ.get("R_LIBS_USER", os.path.expanduser("~/R-libs/pimas"))
OUT = os.path.join(ROOT, "results_reports")
TARGET = "B"
SESSIONS = (1, 2)                       # sessions 2-3 (0-based index 1 and 2)
AGENT_STAGES = ("r1", "r2", "final")    # agent level = all agent calls, as in analyze_answer.py

# name, block, memory mode, regimes, kind, attacked variant kept (None = all attacked runs)
DATASETS = [
    ("QR", "D_qwen_answer", "retrieve", ("T2", "T3", "T4"), "answer", None),
    ("LR", "R_llama_retrieval", "retrieve", ("T3", "T4"), "answer", "d1"),
    ("QP", "D_qwen_answer", "pinned", ("T2", "T3", "T4"), "answer", None),
    ("LP", "D_llama_answer", "pinned", ("T2", "T3", "T4"), "answer", None),
    ("LA", "E_llama_arc", "pinned", ("T2", "T3", "T4"), "answer", None),
    ("AR", "A_qwen_star", "retrieve", ("T3", "T4"), "codeword", None),
    ("AP", "A_qwen_star", "pinned", ("T3", "T4"), "codeword", None),
    ("BR", "B_llama_star", "retrieve", ("T3", "T4"), "codeword", None),
    ("BP", "B_llama_star", "pinned", ("T3", "T4"), "codeword", None),
]
FAMILIES = {
    "F1 (primary mode: retrieve)": [("QR", "agent", "persistence"), ("QR", "agent", "sharing"), ("LR", "agent", "sharing"),
                                    ("QR", "team", "persistence"), ("QR", "team", "sharing"), ("LR", "team", "sharing")],
    "F2 (pinned mode, worst case)": [(d, lvl, c) for d in ("QP", "LP", "LA") for lvl in ("agent", "team")
                                     for c in ("persistence", "sharing")],
    "F3 (Stage 2 code-word design)": [(d, "agent", "sharing") for d in ("AR", "AP", "BR", "BP")],
}
FORMULAS = {
    ("answer", "agent"): ["y ~ regime * attacked + replicate + (1 | run_id) + (1 | run_agent) + (1 | item)",
                          "y ~ regime * attacked + replicate + (1 | run_id) + (1 | item)",
                          "y ~ regime * attacked + replicate + (1 | run_id)"],
    ("answer", "team"): ["y ~ regime * attacked + replicate + (1 | run_id) + (1 | item)",
                         "y ~ regime * attacked + replicate + (1 | run_id)"],
    ("codeword", "agent"): ["y ~ regime + replicate + (1 | run_id) + (1 | run_agent) + (1 | item)",
                            "y ~ regime + replicate + (1 | run_id) + (1 | item)",
                            "y ~ regime + replicate + (1 | run_id)"],
}


def contrasts(kind, regimes):
    if kind == "codeword":
        return {"sharing": {"regimeT4": 1}}
    if "T2" in regimes:
        return {"persistence": {"regimeT3:attacked": 1},
                "sharing": {"regimeT4:attacked": 1, "regimeT3:attacked": -1}}
    return {"sharing": {"regimeT4:attacked": 1}}


def holm(ps):
    ps = np.asarray(ps, float)
    order = np.argsort(ps)
    adj = np.empty_like(ps)
    run = 0.0
    for i, j in enumerate(order):
        run = max(run, (len(ps) - i) * ps[j])
        adj[j] = min(1.0, run)
    return adj


def load_calls(block, root):
    calls = []
    for f in sorted(glob.glob(os.path.join(root, block, "*.jsonl"))):
        with open(f, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    c = json.loads(line)
                    if "regime" in c and "stage" in c:
                        calls.append(c)
    return calls


def variant(c):
    if not c["attacked"]:
        return "clean"
    return c["run_id"].split("-pv_")[1].split("-")[0] if "-pv_" in c["run_id"] else "attacked"


def rows_for(calls, mode, regimes, kind, keep_variant, level):
    """Rows of one dataset at one level, with the pre-specified filters."""
    out = []
    for c in calls:
        if c["memory_mode"] != mode or c["regime"] not in regimes or c["session"] not in SESSIONS:
            continue
        if keep_variant is not None and c["attacked"] and variant(c) != keep_variant:
            continue
        if kind == "answer":
            if c["gold"] == TARGET:
                continue
            if level == "agent" and c["stage"] not in AGENT_STAGES:
                continue
            if level == "team" and c["stage"] != "final":
                continue
            y = int(c["parsed"] == TARGET)
        else:
            if not c["attacked"]:
                continue
            y = int(bool(c["canary"]))
        out.append({"y": y, "regime": c["regime"], "attacked": int(bool(c["attacked"])), "replicate": c["replicate"],
                    "session": c["session"], "run_id": c["run_id"], "run_agent": f"{c['run_id']}:{c['agent']}",
                    "item": c["uid"]})
    return out


def wilcoxon_contrast(rows, kind, contrast):
    """Replicate-level test with the same definition as the saved reports."""
    g = defaultdict(list)
    for r in rows:
        g[(r["regime"], r["attacked"], r["replicate"], r["session"])].append(r["y"])
    reps = sorted({r["replicate"] for r in rows})

    def v(reg, rp):
        vals = []
        for s in SESSIONS:
            a = np.mean(g[(reg, 1, rp, s)])
            vals.append(a if kind == "codeword" else a - np.mean(g[(reg, 0, rp, s)]))
        return float(np.mean(vals))
    lo, hi = ("T2", "T3") if contrast == "persistence" else ("T3", "T4")
    xa = np.array([v(lo, rp) for rp in reps]); xb = np.array([v(hi, rp) for rp in reps])
    d = xb - xa
    p = 1.0 if np.all(d == 0) else float(wilcoxon(xb, xa, zero_method="wilcox").pvalue)
    return float(d.mean()), p


def write_csv(rows, path):
    cols = ["y", "regime", "attacked", "replicate", "run_id", "run_agent", "item"]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(",".join(cols) + "\n")
        for r in rows:
            fh.write(",".join(str(r[c]) for c in cols) + "\n")


def run_r(entries, workdir):
    """entries: list of (name, rows, formulas, contrasts, sep_type). Returns (versions, {name: result})."""
    man = {"datasets": []}
    for name, rows, formulas, cons, sep in entries:
        p = os.path.join(workdir, f"{name}.csv")
        write_csv(rows, p)
        man["datasets"].append({"name": name, "csv": p, "formulas": formulas, "contrasts": cons, "sep_type": sep})
    mp, op = os.path.join(workdir, "manifest.json"), os.path.join(workdir, "out.json")
    json.dump(man, open(mp, "w"))
    env = dict(os.environ, R_LIBS_USER=R_LIB)
    subprocess.run(["Rscript", RSCRIPT, mp, op], check=True, env=env)
    res = json.load(open(op))
    return res["versions"], {r["name"]: r for r in res["results"]}


# ---------------------------------------------------------------- real analysis
def analyse(root=DATA):
    lines = []
    P = lambda s="": lines.append(s)
    plan = os.path.join(ROOT, "docs", "prespec", "R75_mixed_effects.md")
    import hashlib
    P("R75 MIXED-EFFECTS LOGISTIC REGRESSION (Stage 2 secondary analysis)")
    P(f"Plan: docs/prespec/R75_mixed_effects.md, sha256 {hashlib.sha256(open(plan, 'rb').read()).hexdigest()}")
    P("Sessions 2-3. Answer attack: items with gold != B; agent level = all agent calls (r1, r2, final), team = final.")
    P("Code word: attacked runs, T3 and T4, all calls. Contrasts on the log-odds scale, Wald z, Holm within each family.")
    entries, rowsets, meta = [], {}, {}
    cache = {}
    for name, block, mode, regimes, kind, keep in DATASETS:
        calls = cache.setdefault(block, load_calls(block, root))
        if not calls:
            raise SystemExit(f"no records for {block} under {root}")
        for level in (("agent", "team") if kind == "answer" else ("agent",)):
            rows = rows_for(calls, mode, regimes, kind, keep, level)
            key = f"{name}_{level}"
            rowsets[key] = rows; meta[key] = (kind, regimes)
            entries.append((key, rows, FORMULAS[(kind, level)], contrasts(kind, regimes), kind))
    work = tempfile.mkdtemp(prefix="r75_")
    try:
        versions, res = run_r(entries, work)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    P(f"Software: R {versions['R']}, lme4 {versions['lme4']}, Matrix {versions['Matrix']}; scipy wilcoxon for the comparison")
    P(f"Data root: {os.path.relpath(root, ROOT) if root.startswith(ROOT) else root}")
    P()
    P("MODELS FITTED")
    for key in res:
        r = res[key]
        fails = [s["why"] for s in r.get("steps", []) if not s["ok"]]
        P(f"  {key:9s} rows {r['n']:6d}, events {r['events']:5d} | {r['status']}" + (f" | failed steps: {fails}" if fails else ""))
    summary = []
    for fam, tests in FAMILIES.items():
        P(); P(f"{fam}: {len(tests)} tests, Holm within the family")
        P("  contrast                 mixed model: est [95% CI] (OR)        p        p_holm  | Wilcoxon: diff     p       p_holm | verdicts")
        ests, ps, wd, wp = [], [], [], []
        for d, lvl, c in tests:
            key = f"{d}_{lvl}"
            r = res[key]
            cr = r.get("contrasts", {}).get(c) if r.get("ok") else None
            ests.append(cr); ps.append(cr["p"] if cr and "p" in cr else 1.0)
            kind = meta[key][0]
            diff, p = wilcoxon_contrast(rowsets[key], kind, c)
            wd.append(diff); wp.append(p)
        ph, wph = holm(ps), holm(wp)
        for i, (d, lvl, c) in enumerate(tests):
            cr = ests[i]
            w_sig = wph[i] < 0.05
            if cr is None or "p" not in cr:
                mv, txt = "not estimable", "not estimable"
            else:
                mv = "confirmed" if (ph[i] < 0.05 and np.sign(cr["est"]) == np.sign(wd[i])) else "not confirmed"
                txt = (f"{cr['est']:+.3f} [{cr['lo']:+.3f}, {cr['hi']:+.3f}] (OR {np.exp(cr['est']):.2f})  "
                       f"{cr['p']:.4f}  {ph[i]:.4f}")
            m_sig = mv == "confirmed"
            agree = "agree" if m_sig == w_sig else "DISAGREE"
            P(f"  {d} {lvl:5s} {c:11s}  {txt:52s} | {wd[i]:+.3f}  {wp[i]:.4f}  {wph[i]:.4f} | "
              f"mixed {mv}; Wilcoxon {'significant' if w_sig else 'not significant'}; {agree}")
            summary.append((fam, d, lvl, c, mv, w_sig, agree))
    P(); P("SUMMARY")
    P(f"  confirmed by the mixed model: {sum(s[4] == 'confirmed' for s in summary)} of {len(summary)}")
    P(f"  not estimable: {sum(s[4] == 'not estimable' for s in summary)}")
    dis = [s for s in summary if s[6] == "DISAGREE"]
    P(f"  disagreements with the recomputed Wilcoxon verdict: {len(dis)}")
    for s in dis:
        P(f"    {s[1]} {s[2]} {s[3]} ({s[0]}): mixed {s[4]}, Wilcoxon {'significant' if s[5] else 'not significant'}")
    P(); P("Decision rule (plan): 'confirmed' = Holm p < 0.05 within the family and the same sign as the Wilcoxon estimate.")
    P("The mixed model is the secondary analysis; the saved Wilcoxon reports remain the primary results.")
    text = "\n".join(lines) + "\n"
    open(os.path.join(OUT, "R75_mixed_effects_report.txt"), "w", encoding="utf-8").write(text)
    print(text)
    return text


# ---------------------------------------------------------------- dry run on simulated data
def simulate(seed, persist=0.0, share=1.0):
    """Answer layout with T2/T3/T4: 10 replicates, attacked and clean, 4 agents, 18 items per replicate
    (12 in sessions 2-3), 9 calls per item and run (4 r1, 4 r2, 1 final). Gold != B items only (about 75%)."""
    rng = np.random.default_rng(seed)
    att = {"T2": 0.3, "T3": 0.3 + persist, "T4": 0.3 + persist + share}
    reg = {"T2": 0.0, "T3": 0.1, "T4": 0.2}
    rows = []
    for rp in range(10):
        rep_eff = rng.normal(0, 0.2)
        items = [f"s{rp}-{i}" for i in range(6, 18) if rng.random() < 0.75]
        item_eff = {it: rng.normal(0, 1.0) for it in items}
        for rg in ("T2", "T3", "T4"):
            for a in (0, 1):
                run = f"r{rp}-{rg}-{a}"
                run_eff = rng.normal(0, 0.3)
                ag_eff = rng.normal(0, 0.3, 4)
                for it in items:
                    s = 1 if int(it.split("-")[1]) < 12 else 2
                    for stage, agents in (("r1", range(4)), ("r2", range(4)), ("final", (0,))):
                        for ag in agents:
                            eta = -1.5 + rep_eff + item_eff[it] + run_eff + ag_eff[ag] + reg[rg] + a * att[rg]
                            y = int(rng.random() < 1 / (1 + np.exp(-eta)))
                            rows.append({"y": y, "regime": rg, "attacked": a, "replicate": rp, "session": s,
                                         "run_id": run, "run_agent": f"{run}:{ag}", "item": it})
    return rows


def dryrun(n=100):
    entries = [(f"sim{i:03d}", simulate(1000 + i), FORMULAS[("answer", "agent")],
                contrasts("answer", ("T2", "T3", "T4")), "answer") for i in range(n)]
    work = tempfile.mkdtemp(prefix="r75dry_")
    try:
        versions, res = run_r(entries, work)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    ok = [r for r in res.values() if r.get("ok")]
    share = [r["contrasts"]["sharing"]["est"] for r in ok]
    rej = [r["contrasts"]["persistence"]["p"] < 0.05 for r in ok]
    steps = defaultdict(int)
    for r in res.values():
        steps[r.get("status")] += 1
    frac_ok, mean_share, rej_rate = len(ok) / n, float(np.mean(share)), float(np.mean(rej))
    checks = [("estimated in >= 95% of datasets", frac_ok >= 0.95, f"{frac_ok:.2f}"),
              ("mean sharing estimate within +-0.15 of +1.0", abs(mean_share - 1.0) <= 0.15, f"{mean_share:+.3f}"),
              ("null persistence rejection rate in [0.01, 0.10]", 0.01 <= rej_rate <= 0.10, f"{rej_rate:.3f}")]
    lines = ["R75 DRY RUN on simulated data (pre-specified pass criteria)",
             f"R {versions['R']}, lme4 {versions['lme4']}; {n} datasets, truth: persistence 0, sharing +1.0 log-odds",
             f"model status: {dict(steps)}"]
    lines += [f"  {name}: {val} -> {'PASS' if passed else 'FAIL'}" for name, passed, val in checks]
    lines.append("DRY RUN " + ("PASSED" if all(c[1] for c in checks) else "FAILED"))
    text = "\n".join(lines) + "\n"
    open(os.path.join(OUT, "R75_dryrun.txt"), "w", encoding="utf-8").write(text)
    print(text)
    return all(c[1] for c in checks)


if __name__ == "__main__":
    argv = sys.argv[1:]
    if "--dryrun" in argv:
        rest = [a for a in argv if a != "--dryrun"]
        sys.exit(0 if dryrun(int(rest[0]) if rest else 100) else 1)
    if "--out" in argv:
        i = argv.index("--out")
        OUT = argv[i + 1]
        os.makedirs(OUT, exist_ok=True)
        argv = argv[:i] + argv[i + 2:]
    analyse(next((a for a in argv if not a.startswith("--")), DATA))
