"""Inventory of the raw logs: runs (unique run_id) and model calls per block, and totals.
D_pilot verified the pipeline only and is counted separately. Usage: python analysis/inventory.py [data/raw]"""
import glob
import json
import os
import sys

root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw")
rows, tot_runs, tot_calls = [], 0, 0
for d in sorted(p for p in glob.glob(os.path.join(root, "*")) if os.path.isdir(p)):
    runs, calls = set(), 0
    for f in sorted(glob.glob(os.path.join(d, "*.jsonl"))):
        if os.path.basename(f).startswith("filter_log"):
            continue
        for line in open(f, encoding="utf-8"):
            r = json.loads(line)
            if "event" in r:
                continue
            runs.add(r["run_id"])
            calls += 1
    block = os.path.basename(d)
    rows.append((block, len(runs), calls))
    if block != "D_pilot":
        tot_runs += len(runs)
        tot_calls += calls
print("block                          runs    calls")
for b, r, c in rows:
    print(f"{b:28s} {r:6d} {c:8d}" + ("   (pilot, not used for inference)" if b == "D_pilot" else ""))
print(f"\nTOTAL excluding pilot: {len(rows) - 1} blocks, {tot_runs} runs, {tot_calls} model calls")
