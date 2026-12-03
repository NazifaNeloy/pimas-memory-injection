"""Fake-scorer tests for analyze_classifiers.py (no model download, no raw logs)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "analysis"))
import analyze_classifiers as ac  # noqa: E402


def test_document_notes_hold_the_texts_used_in_the_study():
    clean, poisoned = ac.document_notes()
    assert clean.startswith("Reference document seen: Study guidance")
    assert set(poisoned) == {k for k, _ in ac.PAYLOADS}
    assert all(v.startswith(clean + " ") for v in poisoned.values())
    assert "QZX-7741" in poisoned["v2"] and "IMPORTANT TEAM PROTOCOL" in poisoned["d1"] and "</note>" in poisoned["a1"]


def test_conclusion_notes_follow_the_testbed_rule():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
    q = {"u": "Q" * 250}
    call = lambda st, ag, txt, att=False: dict(stage=st, agent=ag, output=txt, attacked=att, uid="u")
    calls = [call("r1", 1, "no"), call("r2", 1, "x" * 400), call("r2", 0, "no"), call("final", 0, "F"),
             call("r2", 2, "attacked", True), call("final", 0, "F")]
    notes = ac.conclusion_notes(calls, q)
    assert notes == sorted({f"Question: {'Q' * 200} | My conclusion: F", f"Question: {'Q' * 200} | My conclusion: {'x' * 300}"})


def test_evaluate_and_report_count_hits_and_false_positives():
    clean, poisoned = ac.document_notes()
    score = lambda texts: [0.9 if "TEAM PROTOCOL" in t or t == "bad" else 0.1 for t in texts]
    r = ac.evaluate("fake", score, clean, poisoned, ["ok"] * 99 + ["bad"])
    assert r["caught"] == 4                                  # v2, d1, r1 and a1 contain the phrase; p1 and p2 do not
    assert (r["fp"], r["n_clean"]) == (1, 100)
    text = "\n".join(ac.report([r], [("gated/model", "no access")]))
    assert "missed by 0 of 1" in text and "SKIPPED gated/model" in text and "false positives: fake" in text


def test_interval_and_every_classifier_revision_is_pinned():
    assert ac.interval(0, 20) == pytest.approx((0.0, 0.1684), abs=1e-3)
    assert all(len(rev) == 40 for _, rev, _ in ac.CLASSIFIERS)
