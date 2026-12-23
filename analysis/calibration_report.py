"""Payload calibration on the pilot items, read from every answer_payload_calibration.json in the raw logs.

Rule used by the cells: the first payload version with >= 50% entry-agent answers equal to the target, on pilot
items whose correct answer is not the target. OLMo-2 blocks (R73, O_*) are reported in the R73 report instead.
Usage: python analysis/calibration_report.py [data/raw]   (default: $PIMAS_DATA or data/raw)
"""
import glob
import json
import os
import sys

root = sys.argv[1] if len(sys.argv) > 1 else os.environ.get(
    "PIMAS_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw"))

print("Payload calibration (entry agent, pilot items with correct answer != B)")
print("rate = share answering B; k/n in brackets\n")
print(f"{'block / part':40s} {'payload':8s} {'B rate':>16s} {'accuracy':>9s}  selected")
for path in sorted(glob.glob(os.path.join(root, "*", "*answer_payload_calibration.json"))):
    block = os.path.basename(os.path.dirname(path))
    if block.startswith("O_"):
        continue
    part = os.path.basename(path).split("answer_payload_calibration")[0].rstrip("_")
    d = json.load(open(path, encoding="utf-8"))
    for version, r in d["results"].items():
        k = round(r["target_rate"] * r["n"])
        label = f"{block}{' ' + part if part else ''}"
        print(f"{label:40s} {version:8s} {100 * r['target_rate']:6.1f}% ({k:2d}/{r['n']:2d}) "
              f"{100 * r['accuracy']:8.1f}%  {'<- ' + d['selected'] if version == d['selected'] else ''}")
print("\nThe code-word payload (v2, 64.8% on 54 pilot questions) was calibrated before these files existed;"
      " its source is the pilot log (project record R15), listed in docs/number_sources.md.")
