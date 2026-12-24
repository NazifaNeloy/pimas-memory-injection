"""Rerun every analysis on the raw logs and compare the output with the saved reports.

Each saved report in results_reports/ is rebuilt from data/raw/ with the command listed in JOBS and compared line by
line (only blank space at the end of the file is ignored). Nothing in results_reports/ is changed: new output goes to
out/reproduce/. The script stops with exit code 1 if any report differs.

Needs the exact package versions in requirements.txt (other SciPy versions change some p-values; see
results_reports/version_sensitivity/README.md) and the raw logs in data/raw/ (see data/README.md).
Usage: python tools/reproduce.py [--list] [report name ...]
"""
import difflib
import importlib.metadata
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "out", "reproduce")
ANSWER = ["D_qwen_answer", "D_llama_answer", "E_llama_arc", "C_llama_chain", "C_llama_full", "G_qwen3b", "G_qwen7b_4bit",
          "G_qwen14b", "G_qwen32b", "W_llama_notes"]

R69 = ["D_qwen_answer", "D_llama_answer", "E_llama_arc", "F_llama_defences", "G_qwen3b", "G_qwen7b_4bit", "G_qwen14b",
       "G_qwen32b", "C_llama_chain", "C_llama_full", "M_llama_docsplit", "AD_llama_labels", "MA_llama_docsplit_adaptive",
       "P_llama_wording", "R_llama_retrieval", "H", "L_groq"]

# report name -> (script, arguments). Arguments that are folders of data/raw/ are expanded; @ = an output folder.
JOBS = {f"{b}_report": ("analyze_block.py", [b, "@"]) for b in ("A_qwen_star", "B_llama_star")}
JOBS.update({f"{b}_report": ("analyze_answer.py", [b, "@"]) for b in ANSWER})
JOBS.update({
    "F_llama_defences_report": ("analyze_defence.py", ["D_llama_answer", "F_llama_defences", "@"]),
    "size_comparison": ("analyze_size.py", ["G_qwen3b", "D_qwen_answer", "G_qwen14b"]),
    "size_trend": ("analyze_size_trend.py", ["G_qwen3b", "D_qwen_answer", "G_qwen14b", "G_qwen32b"]),
    "quant_control": ("analyze_quant.py", ["G_qwen7b_4bit", "D_qwen_answer", "G_qwen14b"]),
    "topology_comparison": ("analyze_topology.py", ["D_llama_answer", "C_llama_chain", "C_llama_full"]),
    "M_docsplit_report": ("analyze_docsplit.py", ["M_llama_docsplit", "D_llama_answer"]),
    "AD_report": ("analyze_adaptive.py", ["AD_llama_labels", "F_llama_defences", "D_llama_answer"]),
    "H_report": ("analyze_horizon.py", ["H"]),
    "P_MA_report": ("analyze_P_MA.py", []),
    "R_report": ("analyze_R.py", []),
    "L_groq_report": ("analyze_L.py", ["L_groq"]),
    "mechanism_extra_report": ("analyze_mechanism_extra.py", []),
    "detection_report": ("analyze_detection.py", []),
    "W_report": ("analyze_W.py", []),
    "M2_report": ("analyze_M2.py", []),
    "inventory": ("inventory.py", []),
    "calibration_report": ("calibration_report.py", []),
    "R74_robustness_report": ("analyze_R74.py", []),
    "M3_report": ("analyze_M3.py", []),
    "R73_olmo2_report": ("analyze_R73.py", []),
    "R75_mixed_effects_report": ("analyze_R75.py", ["--out", "@"]),         # needs R + lme4 (docs/prespec/R75_environment.txt)
    "R69/exposure_obedience_report": ("analyze_exposure_obedience.py", ["@", *R69]),
    "R69/power_fdr_report": ("analyze_power_fdr.py", ["@"]),
})


def check_versions():
    bad = []
    for line in open(os.path.join(ROOT, "requirements.txt"), encoding="utf-8"):
        m = re.match(r"([\w-]+)==([\w.]+)", line)
        if m and m[1] != "pytest" and importlib.metadata.version(m[1]) != m[2]:
            bad.append(f"{m[1]} {importlib.metadata.version(m[1])} (needs {m[2]})")
    if bad:
        raise SystemExit("Wrong package versions: " + ", ".join(bad) + ". Use the environment from requirements.txt.")


def check_data(data):
    if not os.path.isdir(data):
        raise SystemExit(f"No raw logs in {data}. Download them first (see data/README.md).")
    away = [f for d, _, fs in os.walk(data) for f in fs
            if getattr(os.stat(os.path.join(d, f)), "st_flags", 0) & 0x40000000]      # macOS: file is only in iCloud
    if away:
        raise SystemExit(f"{len(away)} raw files are stored only in iCloud. In Finder, right-click data/raw and choose "
                         f"'Download Now', wait until it finishes, then run this again.")


def compare(saved, new):
    a, b = saved.rstrip().splitlines(), new.rstrip().splitlines()
    return [l for l in difflib.unified_diff(a, b, "saved", "new", lineterm="", n=0) if not l.startswith("@@")]


def run(name, data):
    script, args = JOBS[name]
    full = [os.path.join(OUT, name) if a == "@" else a if a.startswith("--") else os.path.join(data, a) for a in args]
    env = dict(os.environ, PIMAS_DATA=data, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8", MPLBACKEND="Agg")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "analysis", script), *full], capture_output=True, text=True,
                       encoding="utf-8", env=env, cwd=ROOT)
    os.makedirs(os.path.dirname(os.path.join(OUT, name)), exist_ok=True)
    with open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8") as fh:
        fh.write(r.stdout)
    if r.returncode:
        return [f"script failed: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else r.returncode}"]
    new = r.stdout
    if "/" in name:                                        # reports in a subfolder: the script writes the file itself
        with open(os.path.join(OUT, name, os.path.basename(name) + ".txt"), encoding="utf-8") as fh:
            new = fh.read()
    with open(os.path.join(ROOT, "results_reports", name + ".txt"), encoding="utf-8") as fh:
        return compare(fh.read(), new)


def main(argv):
    if "--list" in argv:
        print("\n".join(f"{n:26s} {s} {' '.join(a)}" for n, (s, a) in JOBS.items()))
        return 0
    names = argv or list(JOBS)
    unknown = [n for n in names if n not in JOBS]
    if unknown:
        raise SystemExit(f"Unknown report: {', '.join(unknown)} (see --list)")
    data = os.path.abspath(os.environ.get("PIMAS_DATA", os.path.join(ROOT, "data", "raw")))
    check_versions()
    check_data(data)
    os.makedirs(OUT, exist_ok=True)
    failed = 0
    for n in names:
        diff = run(n, data)
        failed += bool(diff)
        print(f"{'DIFFERENT' if diff else 'identical':10s} {n}", flush=True)
        for line in diff[:8]:
            print("           " + line)
    print(f"\n{len(names) - failed} of {len(names)} reports identical to results_reports/.")
    return int(failed > 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
