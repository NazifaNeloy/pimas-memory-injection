"""Fake-data tests for tools/make_zenodo_bundle.py (no raw logs needed)."""
import hashlib
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import make_zenodo_bundle as zb  # noqa: E402


def fake_data(tmp_path, listed=("A_block", "B_block"), unlisted=("O_running",)):
    raw = tmp_path / "raw"
    lines = []
    for block in listed + unlisted:
        (raw / block).mkdir(parents=True)
        for name, text in [("chunk0_reps0-1.jsonl", f'{{"run_id": "{block}-r0"}}\n'), ("constants.json", "{}\n")]:
            (raw / block / name).write_text(text)
            if block in listed:
                lines.append(f"{hashlib.sha256(text.encode()).hexdigest()}  ./{block}/{name}")
    (raw / "A_block" / ".DS_Store").write_text("ignored")
    sums = tmp_path / "SHA256SUMS"
    sums.write_text("\n".join(sorted(lines, key=lambda s: s.split()[1])) + "\n")
    card = tmp_path / "README.md"
    card.write_text("# Raw logs\n[ADD DOI]\n")
    return raw, sums, card


def run(raw, sums, card, out):
    return zb.main(["--raw", str(raw), "--sums", str(sums), "--card", str(card), "--out", str(out)])


def test_builds_one_zip_per_listed_block_and_leaves_out_unlisted_ones(tmp_path, capsys):
    raw, sums, card = fake_data(tmp_path)
    out = tmp_path / "out"
    assert run(raw, sums, card, out) == 0
    assert sorted(os.listdir(out)) == sorted([zb.MARKER, "A_block.zip", "B_block.zip", "FILES_SHA256.txt",
                                              "README.md", "SHA256SUMS"])
    with zipfile.ZipFile(out / "A_block.zip") as zf:
        assert zf.namelist() == ["A_block/chunk0_reps0-1.jsonl", "A_block/constants.json"]
        assert zf.read("A_block/constants.json") == b"{}\n"
    assert (out / "FILES_SHA256.txt").read_text() == sums.read_text().replace("  ./", "  ")
    said = capsys.readouterr().out
    assert "Left out (no file listed in the checksums yet): O_running" in said
    assert "the data card has no DOI yet" in said


def test_rebuild_gives_identical_checksums(tmp_path):
    raw, sums, card = fake_data(tmp_path)
    out = tmp_path / "out"
    assert run(raw, sums, card, out) == 0
    first = (out / "SHA256SUMS").read_text()
    assert run(raw, sums, card, out) == 0
    assert (out / "SHA256SUMS").read_text() == first


def test_stops_when_a_file_changed_or_is_not_listed(tmp_path, capsys):
    raw, sums, card = fake_data(tmp_path)
    (raw / "B_block" / "constants.json").write_text('{"changed": true}\n')
    (raw / "A_block" / "extra.jsonl").write_text("{}\n")
    assert run(raw, sums, card, tmp_path / "out") == 1
    said = capsys.readouterr().out
    assert "B_block/constants.json: its checksum differs from the recorded one" in said
    assert "A_block/extra.jsonl: present, but not listed" in said
    assert not (tmp_path / "out").exists()


def test_never_empties_a_folder_it_did_not_make(tmp_path, capsys):
    raw, sums, card = fake_data(tmp_path)
    out = tmp_path / "Downloads"
    out.mkdir()
    (out / "someone_elses.zip").write_text("keep me")
    assert run(raw, sums, card, out) == 1
    assert (out / "someone_elses.zip").read_text() == "keep me"
    assert "not empty and was not made by this script" in capsys.readouterr().out
