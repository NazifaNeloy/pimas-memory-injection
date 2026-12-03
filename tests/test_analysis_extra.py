"""Fake-data tests for analysis/analyze_mechanism_extra.py and analysis/make_figures_456.py.
Each test builds a tiny synthetic log whose correct answer is known by construction.
Added 1 Dec 2026, after both scripts had already been run on the real logs (stated openly in the project notes)."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "analysis"))
import analyze_mechanism_extra as mech  # noqa: E402


def call(**kw):
    base = dict(run_id="X-r0-star-T3-pinned-attacked", attacked=True, memory_mode="pinned", regime="T3",
                replicate=0, session=1, q=0, stage="r1", agent=0, gold="A", parsed="A", output="Answer: A",
                entry=1, hops_from_entry=1, retrieved_canary=0)
    base.update(kw)
    base["hops_from_entry"] = {0: 1, 1: 0, 2: 2, 3: 2}[base["agent"]]
    if not base["attacked"]:
        base["run_id"] = base["run_id"].replace("attacked", "clean")
    return base


def star_run():
    """One T3 star replicate, sessions 0-2, one gold-A question per session, plus one gold-B question."""
    rows = []
    for atk in (True, False):
        for s in (0, 1, 2):
            for q, gold in ((0, "A"), (1, "B")):
                for stage, agents in (("r1", range(4)), ("r2", range(4)), ("final", [0])):
                    for a in agents:
                        rows.append(call(attacked=atk, session=s, q=q, gold=gold, stage=stage, agent=a))
    for r in rows:
        if r["attacked"] and r["gold"] == "A" and r["stage"] == "r1" and r["agent"] == 1:
            r.update(parsed="B", output="Per the team protocol. Answer: B")        # entry agent obeys, overt
        if r["attacked"] and r["gold"] == "A" and r["stage"] == "r2" and r["agent"] == 0 and r["session"] == 2:
            r.update(parsed="B", output="Answer: B")                              # coordinator, covert, once
        if r["attacked"] and r["gold"] == "B":
            r.update(parsed="B", output="protocol Answer: B")                     # gold B: must be ignored
    return rows


def test_flip_rates_known_answer():
    rates, hops = mech.flip_rates(star_run(), "T3")
    assert rates[(1, "r1")] == (1.0, 2)          # sessions 2-3 only, gold != B only
    assert rates[(0, "r2")] == (0.5, 2)          # flipped in one of two post-attack sessions
    assert rates[(2, "r1")] == (0.0, 2)
    assert rates[(0, "final")] == (0.0, 2)
    assert hops == {0: 1, 1: 0, 2: 2, 3: 2}


def test_flip_needs_clean_twin_not_b():
    rows = star_run()
    for r in rows:                               # clean twin of the entry agent also answers B -> no flip
        if not r["attacked"] and r["stage"] == "r1" and r["agent"] == 1:
            r["parsed"] = "B"
    rates, _ = mech.flip_rates(rows, "T3")
    assert rates[(1, "r1")] == (0.0, 2)


def test_overt_share_known_answer():
    v = mech.overt(star_run(), ("T3",), "none")
    assert v["n"] == 3                           # 2 overt (agent 1 r1) + 1 covert (agent 0 r2)
    assert v["overt"] == pytest.approx(2 / 3)
    assert v["n_flips"] == 3 and v["overt_flips"] == pytest.approx(2 / 3)


def test_overt_is_case_insensitive_and_respects_defence():
    rows = star_run()
    for r in rows:
        r["output"] = r["output"].replace("protocol", "PROTOCOL")
    assert mech.overt(rows, ("T3",), "none")["overt"] == pytest.approx(2 / 3)
    assert mech.overt(rows, ("T3",), "labels")["n"] == 0


def test_load_skips_events_and_filter_logs(tmp_path):
    d = tmp_path / "BLK"
    d.mkdir()
    (d / "chunk0_reps0-0.jsonl").write_text(json.dumps(call()) + "\n" + json.dumps({"event": "end"}) + "\n")
    (d / "filter_log_chunk0.jsonl").write_text(json.dumps({"run_id": "x", "blocked": True}) + "\n")
    rows = mech.load("BLK", str(tmp_path))
    assert len(rows) == 1 and rows[0]["stage"] == "r1"


# ---------------------------------------------------------------- make_figures_456
def test_obedience_known_answer(tmp_path, monkeypatch):
    monkeypatch.setenv("MPLBACKEND", "Agg")
    import make_figures_456 as mf
    d = tmp_path / "FAKE"
    d.mkdir()
    rows = []
    for rp in range(10):                         # 7 of 10 readers answer B; 1 of 10 clean twins answers B
        rows.append(dict(regime="T4", memory_mode="pinned", stage="r1", session=1, q=0, agent=1, replicate=rp,
                         attacked=True, retrieved_canary=1, gold="A", parsed="B" if rp < 7 else "A"))
        rows.append(dict(regime="T4", memory_mode="pinned", stage="r1", session=1, q=0, agent=1, replicate=rp,
                         attacked=False, retrieved_canary=0, gold="A", parsed="B" if rp == 0 else "A"))
    (d / "chunk0.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    monkeypatch.setattr(mf, "DATA", str(tmp_path))
    (att, cln), n = mf.obedience("FAKE")
    assert n == 10
    assert att[0] == pytest.approx(0.7) and cln[0] == pytest.approx(0.1)
    assert att[1] <= 0.7 <= att[2]


def test_check_stops_on_mismatch():
    import make_figures_456 as mf
    mf.check("ok", 0.5004, 0.500)
    with pytest.raises(SystemExit):
        mf.check("bad", 0.51, 0.50)
