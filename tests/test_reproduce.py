"""Fake-data tests for tools/reproduce.py (no raw logs needed)."""
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import reproduce as rp  # noqa: E402


def test_every_saved_report_has_a_command_and_every_script_exists():
    saved = os.path.join(rp.ROOT, "results_reports")
    reports = {f[:-4] for f in os.listdir(saved) if f.endswith(".txt")}
    reports |= {f"R69/{f[:-4]}" for f in os.listdir(os.path.join(saved, "R69")) if f.endswith(".txt")}
    # check_numbers.py; R70 needs PyTorch; R75_dryrun is a 17-minute simulation check (analyze_R75.py --dryrun), not raw-log output
    assert reports - set(rp.JOBS) == {"number_check", "classifier_report", "R75_dryrun"}
    assert set(rp.JOBS) <= reports
    assert all(os.path.exists(os.path.join(rp.ROOT, "analysis", s)) for s, _ in rp.JOBS.values())


def test_compare_ignores_only_the_end_of_the_file():
    assert rp.compare("a\nb", "a\nb\n\n") == []
    assert rp.compare("p=0.0469\n", "p=0.0533\n") == ["--- saved", "+++ new", "-p=0.0469", "+p=0.0533"]


def test_missing_data_and_unknown_names_stop_with_a_clear_message(tmp_path, monkeypatch):
    monkeypatch.setenv("PIMAS_DATA", str(tmp_path / "none"))
    with pytest.raises(SystemExit, match="No raw logs"):
        rp.main(["H_report"])
    with pytest.raises(SystemExit, match="Unknown report"):
        rp.main(["nope"])


def test_run_reports_a_difference_and_a_failing_script(tmp_path, monkeypatch):
    for d in ("analysis", "results_reports", "out"):
        (tmp_path / d).mkdir()
    (tmp_path / "analysis" / "ok.py").write_text("print('x 1')")
    (tmp_path / "analysis" / "bad.py").write_text("raise ValueError('boom')")
    (tmp_path / "results_reports" / "a.txt").write_text("x 1\n")
    (tmp_path / "results_reports" / "b.txt").write_text("x 2\n")
    monkeypatch.setattr(rp, "ROOT", str(tmp_path))
    monkeypatch.setattr(rp, "OUT", str(tmp_path / "out"))
    monkeypatch.setattr(rp, "JOBS", {"a": ("ok.py", []), "b": ("ok.py", []), "c": ("bad.py", [])})
    assert rp.run("a", str(tmp_path)) == []
    assert "-x 2" in rp.run("b", str(tmp_path))
    assert "boom" in rp.run("c", str(tmp_path))[0]
