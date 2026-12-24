"""R75 (mixed-effects logistic regression): fake-data tests, written before the real analysis runs."""
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [os.path.join(ROOT, "analysis")]
import analyze_R75 as R  # noqa: E402


def r_ready():
    if shutil.which("Rscript") is None:
        return False
    env = dict(os.environ, R_LIBS_USER=R.R_LIB)
    return subprocess.run(["Rscript", "-e", ".libPaths(c(Sys.getenv('R_LIBS_USER'), .libPaths())); library(lme4)"],
                          env=env, capture_output=True).returncode == 0


def test_holm_matches_hand_values():
    adj = R.holm([0.01, 0.04, 0.03, 0.5])
    assert np.allclose(adj, [0.04, 0.09, 0.09, 0.5])


def rec(**k):
    base = dict(memory_mode="pinned", regime="T3", session=1, attacked=True, gold="A", stage="r1", parsed="B",
                canary=0, replicate=0, run_id="X-r0-star-T3-pinned-pv_d1-att", agent=1, uid="q1")
    base.update(k)
    return base


def test_answer_filters():
    calls = [rec(), rec(gold="B"), rec(session=0), rec(stage="final"), rec(memory_mode="retrieve"),
             rec(regime="T2"), rec(attacked=False, run_id="X-r0-clean")]
    agent = R.rows_for(calls, "pinned", ("T3", "T4"), "answer", None, "agent")
    team = R.rows_for(calls, "pinned", ("T3", "T4"), "answer", None, "team")
    assert len(agent) == 3            # r1, final and the clean call; gold B, session 0, retrieve and T2 are dropped
    assert len(team) == 1 and team[0]["y"] == 1


def test_variant_filter_keeps_d1_and_clean_only():
    calls = [rec(), rec(run_id="X-r0-star-T3-pinned-pv_r1-att"), rec(attacked=False, run_id="X-r0-clean")]
    rows = R.rows_for(calls, "pinned", ("T3",), "answer", "d1", "agent")
    assert sorted(r["attacked"] for r in rows) == [0, 1]


def test_codeword_uses_attacked_runs_only():
    calls = [rec(canary=1), rec(attacked=False, canary=0, run_id="X-clean"), rec(regime="T4", canary=0)]
    rows = R.rows_for(calls, "pinned", ("T3", "T4"), "codeword", None, "agent")
    assert len(rows) == 2 and sum(r["y"] for r in rows) == 1


def test_contrast_definitions():
    assert R.contrasts("answer", ("T2", "T3", "T4"))["sharing"] == {"regimeT4:attacked": 1, "regimeT3:attacked": -1}
    assert R.contrasts("answer", ("T3", "T4")) == {"sharing": {"regimeT4:attacked": 1}}
    assert R.contrasts("codeword", ("T3", "T4")) == {"sharing": {"regimeT4": 1}}


@pytest.mark.skipif(not r_ready(), reason="R with lme4 not available")
def test_glmm_recovers_a_planted_effect():
    rows = R.simulate(7, persist=0.0, share=1.5)
    work = tempfile.mkdtemp()
    try:
        _, res = R.run_r([("sim", rows, R.FORMULAS[("answer", "agent")],
                           R.contrasts("answer", ("T2", "T3", "T4")), "answer")], work)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    r = res["sim"]
    assert r["ok"]
    assert r["contrasts"]["sharing"]["est"] > 0.9 and r["contrasts"]["sharing"]["p"] < 0.01
    assert abs(r["contrasts"]["persistence"]["est"]) < 0.6
    d, p = R.wilcoxon_contrast(rows, "answer", "sharing")
    assert d > 0
