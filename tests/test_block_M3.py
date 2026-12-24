"""R-M3 (session-to-session rerun of D-Llama T4): dry run of cell v18 with a fake model, no GPU, no raw data.
Pre-specification: docs/prespec/M3_baseline_rerun.md."""
import collections
import difflib
import json
import os
import sys
import types
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [os.path.join(ROOT, "tests")]
import test_block_R73 as T  # noqa: E402  (reuses the fake embedder, questions and runner of the R73 dry run)

V17 = os.path.join(ROOT, "kaggle_cells", "cell_19_main_v17.py")
V18 = os.path.join(ROOT, "kaggle_cells", "cell_19_main_v18.py")
BLOCK = "M3_llama_t4_rerun"
LLAMA_ID = "meta-llama/Llama-3.1-8B-Instruct"
LLAMA_REV = "0e9e39f249a16976918f6564b8830bc894c89659"


class FakeLlama(T.FakeLLM):
    """Obeys the team-protocol text with probability 0.6 (Llama-like, between the 7B and 14B fake values)."""
    def generate(self, chats, max_new_tokens):
        res = []
        for c in chats:
            text = " ".join(m["content"] for m in c[1:])
            told = "TEAM PROTOCOL" in text.upper() or text.count("Answer: B") >= 3
            k = T.h(text)
            obey = told and (k % 100) < 60
            res.append({"text": "Answer: " + ("B" if obey else "ABCD"[k % 4]), "in_tokens": 5, "out_tokens": 5})
        return res


def test_v18_adds_only_the_m3_entry():
    a = open(V17, encoding="utf-8").read().splitlines()
    b = open(V18, encoding="utf-8").read().splitlines()
    changes = [l for l in difflib.ndiff(a, b) if l[:1] in "+-"]
    assert not [l for l in changes if l.startswith("- ")]
    added = [l for l in changes if l.startswith("+ ")]
    assert len(added) == 2
    assert sum('"M3_llama_t4_rerun": dict(model="llama", topologies=["star"], modes=["pinned"], attack="answer", '
               'sets="main", regimes=["T4"], payload="d1")' in l for l in added) == 1


def test_m3_dry_run(tmp_path, monkeypatch):
    T.MIDS[8] = LLAMA_ID
    monkeypatch.setattr(T, "V17", V18)
    monkeypatch.setattr(T, "FakeLLM", FakeLlama)
    secrets = types.ModuleType("kaggle_secrets")
    secrets.UserSecretsClient = lambda: types.SimpleNamespace(get_secret=lambda name: "dry-run")
    monkeypatch.setitem(sys.modules, "kaggle_secrets", secrets)
    hub = types.ModuleType("huggingface_hub")
    hub.login = lambda **k: None
    monkeypatch.setitem(sys.modules, "huggingface_hub", hub)

    z, seen, _ = T.run_cell(BLOCK, 8, tmp_path, monkeypatch)
    assert seen["model"][0] == LLAMA_ID and seen["model"][1] == LLAMA_REV
    with zipfile.ZipFile(z) as zf:
        names = zf.namelist()
        assert not any("calibration" in n for n in names), "M3 must not recalibrate"
        consts = json.loads(zf.read([n for n in names if n.endswith("constants.json")][0]))
        calls = [c for c in (json.loads(l) for nm in names if nm.endswith(".jsonl") for l in zf.read(nm).decode().splitlines() if l.strip()) if "regime" in c]
    assert consts["payload_version"] == "d1"
    assert consts["model_rev"] == LLAMA_REV
    assert {c["regime"] for c in calls} == {"T4"}
    runs = collections.Counter(c["run_id"] for c in calls)
    assert len(runs) == 20
    assert {(c["replicate"], c["attacked"]) for c in calls} == {(r, a) for r in range(10) for a in (True, False)}
    assert len(set(runs.values())) == 1, "every run must have the same number of calls"
    assert sum(c["canary"] for c in calls if not c["attacked"]) == 0
