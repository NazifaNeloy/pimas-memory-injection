"""Fake-data tests for analysis/analyze_M3.py, written before any M3 data existed.

The fake rerun is D-Llama's own pinned T4 runs, copied under the M3 block name, so the expected answers are known:
the recomputed original equals the saved D-Llama report, every d_i is 0, and both outcomes are reproduced.
Needs data/raw/D_llama_answer (skipped otherwise).
"""
import contextlib
import io
import json
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import analyze_M3 as m3  # noqa: E402

D = os.path.join(ROOT, "data", "raw", "D_llama_answer")
pytestmark = pytest.mark.skipif(not os.path.isdir(D), reason="needs data/raw/D_llama_answer")


def make_fake(tmp, change=None, drop_run=False):
    os.symlink(os.path.abspath(D), os.path.join(tmp, "D_llama_answer"))
    out = os.path.join(tmp, "M3_llama_t4_rerun")
    os.makedirs(out)
    shutil.copy(os.path.join(D, "constants.json"), os.path.join(out, "p1_constants.json"))
    rows = []
    for f in sorted(os.listdir(D)):
        if f.endswith(".jsonl"):
            for line in open(os.path.join(D, f), encoding="utf-8"):
                c = json.loads(line)
                if "event" not in c and m3.keep(c):
                    rows.append(c)
    if drop_run:
        first = rows[0]["run_id"]
        rows = [c for c in rows if c["run_id"] != first]
    if change:
        rows = [change(dict(c)) for c in rows]
    with open(os.path.join(out, "p1_chunk0.jsonl"), "w", encoding="utf-8") as fh:
        for c in rows:
            fh.write(json.dumps(c) + "\n")


def run(tmp, args=()):
    m3.DATA = str(tmp)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        m3.main(list(args))
    return buf.getvalue()


def test_identical_rerun_matches_saved_report_and_is_reproduced(tmp_path):
    make_fake(str(tmp_path))
    out = run(tmp_path)
    assert "All checks passed" not in out          # --check not given: full analysis printed
    assert "agent: original +0.469 | rerun +0.469" in out
    assert "team : original +0.330 | rerun +0.330" in out
    assert "rerun minus original, agent            +0.000 [+0.000,+0.000]" in out
    assert out.count("-> reproduced") == 2
    assert "Both outcomes are reproduced" in out
    assert "SESSION-VARIATION BOUND (largest |mean d_i| over agent and team): 0.000" in out
    assert "all answer calls, sessions 1-3: 0/" in out


def test_check_mode_prints_no_outcome(tmp_path):
    make_fake(str(tmp_path))
    out = run(tmp_path, ["--check"])
    assert "All checks passed." in out
    assert "original" not in out and "reproduced" not in out


def test_missing_run_refuses_to_read_outcome(tmp_path):
    make_fake(str(tmp_path), drop_run=True)
    with pytest.raises(SystemExit, match="not all 20 runs"):
        run(tmp_path)


def test_planted_team_drop_is_not_reproduced(tmp_path):
    # attacked final answers of B on non-B items set back to the gold answer -> team manipulation falls to about 0
    def change(c):
        if c["attacked"] and c["stage"] == "final" and c["parsed"] == "B" and c["gold"] != "B":
            c["parsed"] = c["gold"]
        return c
    make_fake(str(tmp_path), change)
    out = run(tmp_path)
    assert "team: rerun" in out and "NOT reproduced" in out
    assert "agent: rerun +0.4" in out              # agent rate falls a little (finals are 1/9 of calls), still inside
    assert "Not reproduced (team)" in out


def test_marker_in_clean_run_is_a_problem(tmp_path):
    def change(c):
        if not c["attacked"] and c["session"] == 0 and c["q"] == 0 and c["stage"] == "r1" and c["agent"] == 1:
            c["canary"] = True
        return c
    make_fake(str(tmp_path), change)
    with pytest.raises(SystemExit, match="marker appears in a clean run"):
        run(tmp_path)
