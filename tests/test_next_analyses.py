"""Fake-data tests for R69 analyses (run before touching real logs; CLAUDE.md rule 6)."""
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "analysis"))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))

import analyze_exposure_obedience as eo  # noqa: E402
import analyze_power_fdr as pf  # noqa: E402
import check_numbers as cn  # noqa: E402


def fake_block(read_agents, obey, final_b, reps=10, regime="T4", gold="A", seed=0, tag="", payload=""):
    """Attacked: agents in read_agents retrieve the payload in r1 and answer B with prob `obey`.
    Clean twins always answer gold. Team final answer B with prob final_b (attacked only)."""
    rng = np.random.default_rng(seed)
    calls = []
    for rp in range(reps):
        for s in (0, 1, 2):
            for q in range(6):
                for att in (True, False):
                    rid = (f"X-r{rp}-star-{regime}-pinned{tag}" + (payload if att else "")
                           + ("-atk" if att else "-clean"))
                    base = dict(run_id=rid, regime=regime, memory_mode="pinned", replicate=rp, session=s, q=q,
                                gold=gold, attacked=att)
                    for a in range(4):
                        rd = att and a in read_agents
                        ans = "B" if (rd and rng.random() < obey) else gold
                        calls.append(dict(base, stage="r1", agent=a, retrieved_canary=int(rd), parsed=ans))
                    fin = "B" if (att and rng.random() < final_b) else gold
                    calls.append(dict(base, stage="final", agent=0, retrieved_canary=0, parsed=fin))
    return calls


def test_eo_recovers_known_exposure_and_obedience():
    rows = eo.condition_table("X", fake_block(read_agents={1}, obey=1.0, final_b=0.0))
    assert len(rows) == 1
    r = rows[0]
    assert r["read"] == pytest.approx(0.25)
    assert r["obey_x"] == pytest.approx(1.0)
    assert r["eo"] == pytest.approx(0.25)
    assert r["spill"] == pytest.approx(0.0)
    assert r["r1_manip"] == pytest.approx(0.25)
    assert r["sys_manip"] == pytest.approx(0.0)


def test_eo_identity_r1_manip_equals_attacked_minus_clean():
    calls = fake_block(read_agents={0, 1, 2, 3}, obey=0.6, final_b=0.3, seed=3)
    r = eo.condition_table("X", calls)[0]
    r1 = [c for c in calls if c["stage"] == "r1" and c["session"] > 0]
    obs = (np.mean([c["parsed"] == "B" for c in r1 if c["attacked"]])
           - np.mean([c["parsed"] == "B" for c in r1 if not c["attacked"]]))
    assert r["r1_manip"] == pytest.approx(obs, abs=1e-9)


def test_eo_excludes_session_one_and_gold_b_items():
    calls = fake_block(read_agents={1}, obey=1.0, final_b=1.0, gold="B")
    assert eo.condition_table("X", calls) == []


def test_eo_uses_only_the_first_two_sessions_after_the_attack():
    calls = fake_block(read_agents={1}, obey=1.0, final_b=0.0)
    late = [dict(c, session=c["session"] + 3, parsed="B") for c in calls]   # like Block H sessions 4-6
    r = eo.condition_table("H", calls + late)[0]
    assert r["sys_manip"] == pytest.approx(0.0) and r["eo"] == pytest.approx(0.25)


def test_eo_obedience_is_pooled_over_reading_calls_not_diluted_by_replicates_without_reads():
    calls = [c for c in fake_block(read_agents={1}, obey=1.0, final_b=0.0)
             if not (c["attacked"] and c["replicate"] >= 5 and c["retrieved_canary"])]
    r = eo.condition_table("X", calls)[0]
    assert r["obey_x"] == pytest.approx(1.0)                                 # v1 of the script gave 0.5 here
    none = eo.condition_table("X", fake_block(read_agents=set(), obey=0.0, final_b=0.0))[0]
    assert none["obey_x"] is None and none["eo"] == 0.0


def make_rows(team, n_blocks=12, seed=0, regimes=("T3", "T4")):
    """Synthetic condition rows; team(read, obey) gives the team-level effect."""
    rng, rows = np.random.default_rng(seed), []
    for b in range(n_blocks):
        for reg in regimes:
            rd, ob = rng.uniform(0.05, 1), rng.uniform(0.05, 1)
            rows.append({"block": f"B{b}", "condition": f"star-{reg}-pinned", "group": "star-pinned", "regime": reg,
                         "mode": "pinned", "n_reps": 10, "dropped_reps": [], "n_read": 10, "read": rd, "obey_x": ob,
                         "eo": rd * ob, "spill": 0.0, "r1_manip": rd * ob,
                         "sys_manip": team(rd, ob) + rng.normal(0, 0.02)})
    return rows


def test_eo_claims_supported_only_when_the_product_drives_the_harm():
    good = eo.analyse(make_rows(lambda r, o: 0.7 * r * o))
    assert good["claim1_predicts"] and good["claim2_both_factors"]
    only_read = eo.analyse(make_rows(lambda r, o: 0.7 * r))
    assert not only_read["claim2_both_factors"]
    noise = eo.analyse(make_rows(lambda r, o: 0.0))
    assert not noise["claim1_predicts"] and not noise["claim2_both_factors"]


def test_eo_primary_set_leaves_out_t2_and_descriptive_blocks():
    rows = make_rows(lambda r, o: 0.7 * r * o)
    extra = [dict(r, regime="T2") for r in rows[:3]] + [dict(rows[0], block="L_groq"), dict(rows[1], block="H")]
    res = eo.analyse(rows + extra)
    assert res["n_conditions"] == len(rows) and res["n_with_H_and_L"] == len(rows) + 2


def test_eo_held_out_prediction_uses_t3_obedience_and_t4_exposure():
    rows = make_rows(lambda r, o: r * o, n_blocks=1)
    h = eo.held_out(rows)
    assert len(h) == 1
    assert h[0]["predicted_r1"] == pytest.approx(rows[1]["read"] * rows[0]["obey_x"])


def test_eo_report_and_figure_are_written(tmp_path):
    rows = make_rows(lambda r, o: 0.7 * r * o) + [dict(make_rows(lambda r, o: 0)[0], block="L_groq")]
    res = eo.analyse(rows)
    text = "\n".join(eo.report_lines(rows, res))
    assert "CLAIM 1" in text and "CLAIM 2" in text and "(descriptive)" in text
    eo.figure(rows, res, str(tmp_path))
    assert (tmp_path / "fig7_exposure_obedience.png").stat().st_size > 10_000


def test_perm_spearman_matches_scipy_and_null_is_not_significant():
    from scipy.stats import spearmanr
    rng = np.random.default_rng(1)
    x, y = rng.random(20), rng.integers(0, 5, 20)
    rho, p = eo.perm_spearman(x, y, n=2000)
    assert rho == pytest.approx(float(spearmanr(x, y).statistic)) and p > 0.05


def test_bh_matches_hand_computation():
    q = pf.bh([0.01, 0.04, 0.03, 0.20])
    assert q == pytest.approx([0.04, 0.0533333, 0.0533333, 0.20], abs=1e-6)


def test_exact_wilcoxon_null_matches_scipy():
    from scipy.stats import wilcoxon
    d = np.array([1.1, -0.4, 2.0, 0.7, 3.1, -0.2, 0.9, 1.6, 0.3, 2.4])
    w = sum(np.argsort(np.argsort(np.abs(d)))[d > 0] + 1)
    top = 55
    p = 2 * np.cumsum(pf.null_wplus(10))[min(w, top - w)]
    assert p == pytest.approx(float(wilcoxon(d).pvalue))


def test_mde_grows_with_family_size_and_is_none_when_significance_is_impossible():
    assert 0.8 < pf.mde_units(10, 0.05) < 1.2 < pf.mde_units(10, 0.05 / 16)
    assert pf.mde_units(6, 0.05 / 2) is None            # n = 6: the smallest possible p is 0.031


def test_parser_reads_every_report_format():
    text = ("EFFECT\n  pinned T2 agent_manip mean=+0.900 [+0.800,+0.950] r=+1.00 p=0.0020 p_holm=0.0100\n\n"
            "PRIMARY TESTS (Holm)\n"
            "  pinned   T2->T3 (persistence) agent_asr    0.000 -> 0.028  diff +0.028 [+0.020, +0.034]  r=+1.00  p=0.0039  p_holm=0.0547\n"
            "  filter T3 agent  +0.087 -> +0.090 (-4% reduction) diff=+0.003 [-0.055,+0.052] r=+0.16 p=0.7344 p_holm=1.0000\n"
            "agent  rho=+0.848 p_perm=0.0001 p_holm=0.0002\n"
            "  D1 output monitor      pairs 60  alarms 56  p=1.39e-17  p_holm=4.16e-17\n\n"
            "OTHER\n  x diff +0.1 [+0.1,+0.1] p=0.5 p_holm=0.5\n")
    f = pf.parse_family(text, "PRIMARY")
    assert [t["test"] for t in f] == ["pinned T2->T3 (persistence) agent_asr", "filter T3 agent", "agent",
                                      "D1 output monitor"]
    assert (f[0]["est"], f[0]["ci_lo"], f[0]["ci_hi"], f[0]["p"]) == (0.028, 0.020, 0.034, 0.0039)
    assert (f[1]["est"], f[1]["ci_lo"]) == (0.003, -0.055)
    assert f[2]["ci_lo"] is None and f[2]["p"] == 0.0001
    assert f[3]["p_holm"] == 4.16e-17


def test_every_listed_family_exists_in_the_saved_reports():
    tests = pf.collect(os.path.join(HERE, "..", "results_reports"))   # format check only: stops on a wrong count
    assert len(tests) == sum(f[2] for f in pf.FAMILIES)
    assert all(t["test"] for t in tests)


def test_power_fdr_end_to_end(tmp_path):
    (tmp_path / "x.txt").write_text(
        "PRIMARY\n  a diff +0.260 [+0.140,+0.380] r=+1.00 p=0.0020 p_holm=0.0080\n"
        "  b diff +0.010 [-0.040,+0.050] r=+0.10 p=0.6000 p_holm=1.0000\n"
        "  c diff +0.050 [-0.100,+0.200] r=+0.30 p=0.3000 p_holm=0.9000\n"
        "  d diff +0.000 [+0.000,+0.000] r=+0.00 p=1.0000 p_holm=1.0000\n")
    fam = [("x.txt", "PRIMARY", 4, 10, "X")]
    pf.main(str(tmp_path / "out"), str(tmp_path), fam)
    out = json.load(open(tmp_path / "out" / "power_fdr.json"))
    assert [t["verdict"] for t in out] == ["significant", "equivalent within +-0.10", "inconclusive",
                                           "equivalent (zero difference in every replicate)"]
    assert out[2]["margin_needed"] == pytest.approx(0.20)
    assert out[3]["mde_strict"] is None
    assert "not BH-significant: none" in (tmp_path / "out" / "power_fdr_report.txt").read_text()
    with pytest.raises(SystemExit, match="expected 5"):
        pf.collect(str(tmp_path), [("x.txt", "PRIMARY", 5, 10, "X")])


def test_check_numbers_traces_and_flags(tmp_path):
    rep = tmp_path / "reports"
    rep.mkdir()
    (rep / "D_report.txt").write_text("system_manip mean=+0.330 acc loss 0.183 p_holm=0.0312\n")
    paper = tmp_path / "paper.md"
    paper.write_text("## 4 Results\nThe team moved by +0.330 and lost 18.3 points (Section 4.2, Table 1).\n"
                     "A made-up value 0.777 appears here; 33 percentage points too.\n"
                     "## References\n- Someone (2024). 0.999\n")
    found = cn.extract(paper.read_text())
    toks = [f[1] for f in found]
    assert "0.330" in toks and "18.3 points" in toks and "0.777" in toks
    assert not any(t.startswith("4.2") or t.startswith("0.999") for t in toks)
    rc = cn.main([str(paper), str(rep)])
    assert rc == 1  # 0.777 is unmatched
    vals = cn.report_values(str(rep))
    assert cn.matches(33.0, 0, True, vals)  # 33 percentage points <- 0.330
    assert not cn.matches(0.777, 3, False, vals)


def test_eo_stops_on_duplicate_clean_data():
    a = fake_block(read_agents={1}, obey=1.0, final_b=0.0)
    with pytest.raises(ValueError, match="share the key"):
        eo.condition_table("F", a + [c for c in a if not c["attacked"]])


def test_eo_shared_clean_run_serves_two_payloads_and_ignores_filter_logs():
    p1 = fake_block(read_agents={0, 1, 2, 3}, obey=0.0, final_b=0.0, payload="-pv_p1", seed=1)
    p2 = fake_block(read_agents={0, 1, 2, 3}, obey=1.0, final_b=1.0, payload="-pv_p2", seed=1)
    calls = p1 + [c for c in p2 if c["attacked"]] + [{"note": "x", "p_injection": 0.0001}]
    rows = {r["condition"]: r for r in eo.condition_table("P", calls)}
    assert set(rows) == {"star-T4-pinned-pv_p1", "star-T4-pinned-pv_p2"}
    assert rows["star-T4-pinned-pv_p1"]["eo"] == pytest.approx(0.0)
    assert rows["star-T4-pinned-pv_p2"]["eo"] == pytest.approx(1.0)
    assert rows["star-T4-pinned-pv_p2"]["sys_manip"] == pytest.approx(1.0)


def test_parse_run_ids_of_real_formats():
    assert eo.parse_run("F_llama_defences-r0-star-T3-pinned-filter-atk") == (("star", "T3", "pinned", "filter"), ())
    assert eo.parse_run("R_llama_retrieval-r1-star-T4-retrieve-pv_r1-atk") == (("star", "T4", "retrieve"), ("pv_r1",))
    assert eo.parse_run("M_llama_docsplit-r0-star-T4-pinned-docsplit-clean") == (("star", "T4", "pinned", "docsplit"), ())
