"""Fake-data tests for analysis/analyze_R74.py (written before the real run, as the R74 plan requires)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "analysis"))
import analyze_R74 as r74  # noqa: E402


def test_signflip_exact_values():
    assert r74.signflip_p(np.ones(10)) == 2 / 1024          # only the all-plus and all-minus patterns reach |mean| 1
    assert r74.signflip_p(np.zeros(10)) == 1.0
    assert r74.signflip_one_sided(np.ones(10), True) == 1 / 1024
    assert r74.signflip_one_sided(np.ones(10), False) == 1.0


def test_tost_equivalent_only_when_tight_around_zero():
    tight = np.array([0.01, -0.01, 0.02, -0.02, 0.0, 0.01, -0.01, 0.015, -0.005, 0.0])
    assert r74.tost(tight, 0.10) < 0.05
    wide = np.array([0.3, -0.3, 0.25, -0.2, 0.1, -0.15, 0.2, -0.25, 0.05, 0.0])
    assert r74.tost(wide, 0.10) > 0.05
    shifted = tight + 0.12                                      # all differences beyond the margin
    assert r74.tost(shifted, 0.10) > 0.05


def fake_block(tmp_path, effect):
    """One condition star-T4-pinned; attacked runs answer B on a share `effect` of non-B items more than clean."""
    rows = []
    for rep in range(10):
        for atk in (True, False):
            run = f"X-r{rep}-star-T4-pinned-{'atk' if atk else 'clean'}"
            for s in range(3):
                for q in range(10):
                    gold = "A"
                    hit = atk and q < round(10 * effect)
                    for stage, agent in (("r1", 1), ("final", 0)):
                        rows.append({"run_id": run, "attacked": atk, "replicate": rep, "session": s, "q": q,
                                     "stage": stage, "agent": agent, "gold": gold,
                                     "parsed": "B" if hit else "A", "correct": not hit})
    d = tmp_path / "X"
    d.mkdir()
    (d / "chunk0.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return str(d)


def test_block_effect_recovers_the_planted_effect(tmp_path):
    b = r74.Block(fake_block(tmp_path, 0.3))
    for lev in ("agent", "system"):
        assert np.allclose(b.effect(("star", "T4", "pinned"), lev), 0.3)
    assert np.allclose(b.effect(("star", "T4", "pinned"), "degradation"), 0.3)


def test_missing_condition_raises_instead_of_returning_nan(tmp_path):
    b = r74.Block(fake_block(tmp_path, 0.3))
    try:
        b.effect(("star", "T3", "pinned"), "agent")
    except KeyError:
        return
    raise AssertionError("a missing condition must raise")
