"""Number-provenance linter: every number in the paper must come from a results report.

CLAUDE.md rule 1: "Every number in the paper comes from a script run on the raw logs."
This tool checks that rule mechanically. It extracts each decimal number and percentage from the
paper (Markdown) and searches the report files for a value that rounds to it, either on the same
scale (0.330 -> 0.330) or as a percentage (33 points -> 0.330; 18.3 points -> 0.183).

A number without a match is NOT necessarily wrong: it may be derived (e.g. "85% reduction",
computed from two reported values) or come from a source outside results_reports (calibration
tables, the data inventory). Each unmatched number needs either a report line or a note in
docs/number_sources.md. The aim is that a reviewer can trace every figure.

Skipped: headings, the References section, citation years, section/table/figure numbers,
model sizes (3B, 120B), SHA/revision strings, and plain integers below 21 (counts like 10/10
are checked only when written with a decimal point or %).

Usage: python tools/check_numbers.py <paper.md> <reports_dir> [--allow docs/number_sources.md]
Exit code 1 if anything is unmatched (so it can run in CI).
"""
import argparse
import os
import re
import sys

NUM = re.compile(r"(?<![\w.,\-])(?:(?<![A-Za-z])[+\-−])?(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)"
                 r"(\s?%| percentage points| points| pp)?(?![\w.]|,\d)")
SKIP_LINE = re.compile(r"^\s*(#|<img|<div|\|\s*-)")
SKIP_CTX = re.compile(r"(Section|Table|Figure|Fig\.|Appendix|Sections|Block|R\d|H\d|T\d|arXiv|doi|PMLR|"
                      r"revision|SHA|seed|Vol|pages|\d{4}\)|et al\.,)\s*$")


def report_values(reports_dir):
    vals = set()
    for root, _, files in os.walk(reports_dir):
        if "superseded" in root or "version_sensitivity" in root:
            continue
        for f in files:
            if f.endswith((".txt", ".json", ".md")):
                for m in re.finditer(r"[+\-]?\d+\.\d+|\d+", open(os.path.join(root, f), errors="ignore").read()):
                    try:
                        vals.add(abs(float(m.group())))
                    except ValueError:
                        pass
    return vals


def matches(value, decimals, is_pct, vals):
    for r in vals:
        if round(r, decimals) == value:
            return True
        if round(r * 100, decimals) == value:  # 0.183 -> 18.3 points / 18.3%
            return True
        if is_pct and decimals == 0 and round(r * 100) == value:
            return True
    return False


def extract(paper_text):
    out = []
    in_refs = False
    for ln, line in enumerate(paper_text.splitlines(), 1):
        if line.strip().startswith("## References"):
            in_refs = True
        elif line.startswith("## ") and in_refs and "Appendix" in line:
            in_refs = False
        if in_refs or SKIP_LINE.match(line):
            continue
        for m in NUM.finditer(line):
            raw, unit = m.group(1).replace(",", ""), m.group(2) or ""
            if re.search(r"[A-Za-z][\-−]$", line[:m.start(1)]):  # model names: Llama-3.1, gpt-oss-120b
                continue
            before = line[max(0, m.start() - 12):m.start()]
            after = line[m.end():m.end() + 2]
            if SKIP_CTX.search(before) or after[:1] in ("B",) or re.match(r"[A-Za-z]", after[:1] or " "):
                continue
            if 1900 <= float(raw) <= 2099 and "." not in raw:
                continue
            is_pct = bool(unit.strip())
            if "." not in raw and not is_pct and float(raw) < 21:
                continue
            decimals = len(raw.split(".")[1]) if "." in raw else 0
            out.append((ln, raw + unit, float(raw), decimals, is_pct, line.strip()))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("paper")
    ap.add_argument("reports_dir")
    ap.add_argument("--allow", help="file listing allowed numbers with their source, one per line: '<number> <source>'")
    a = ap.parse_args(argv)
    vals = report_values(a.reports_dir)
    allowed = set()
    if a.allow and os.path.exists(a.allow):
        for line in open(a.allow):
            if line.strip() and not line.startswith("#"):
                allowed.add(line.split()[0])
    found = extract(open(a.paper).read())
    bad = [f for f in found if f[1].split()[0].rstrip("%") not in allowed
           and not matches(f[2], f[3], f[4], vals)]
    print(f"{len(found)} numbers checked, {len(found) - len(bad)} traced to a report, {len(bad)} unmatched.")
    for ln, tok, *_rest, ctx in bad:
        print(f"  line {ln:4d}: {tok:>10s}   {ctx[:110]}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
