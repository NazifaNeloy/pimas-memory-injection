"""Fake-HTTP tests for tools/zenodo_upload.py (no network, no token)."""
import hashlib
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import zenodo_upload as zu  # noqa: E402

TOKEN = "secret-token-123"


class FakeZenodo:
    def __init__(self):
        self.calls = []

    def __call__(self, method, url, token, body=None, content_type="application/json"):
        assert token == TOKEN and "/actions/" not in url
        self.calls.append((method, url, body))
        if method == "POST":
            meta = json.loads(body)["metadata"]
            assert meta["prereserve_doi"] is True and meta["upload_type"] == "dataset"
            return 201, {"id": 42, "metadata": {"prereserve_doi": {"doi": "10.5072/zenodo.42", "recid": 42}},
                         "links": {"bucket": "https://sandbox.zenodo.org/api/files/abc", "html": "h"}}
        if method == "PUT":
            return 201, {"key": url.rsplit("/", 1)[1], "checksum": "md5:" + hashlib.md5(body).hexdigest()}
        return 200, {"state": "inprogress", "submitted": False, "files": []}


@pytest.fixture
def state_file(tmp_path, monkeypatch):
    monkeypatch.setattr(zu, "STATE", str(tmp_path / "state.json"))
    return tmp_path / "state.json"


def test_create_reserves_a_doi_once_and_never_prints_the_token(state_file, capsys):
    fake = FakeZenodo()
    assert zu.create(TOKEN, True, call=fake) == 0
    assert json.loads(state_file.read_text())["doi"] == "10.5072/zenodo.42"
    assert zu.create(TOKEN, True, call=fake) == 1          # no second draft
    assert len([c for c in fake.calls if c[0] == "POST"]) == 1
    assert TOKEN not in capsys.readouterr().out


def test_upload_checks_every_checksum(state_file, tmp_path):
    fake = FakeZenodo()
    zu.create(TOKEN, True, call=fake)
    folder = tmp_path / "bundle"
    folder.mkdir()
    (folder / "A.zip").write_bytes(b"zipdata")
    (folder / ".pimas_zenodo_bundle").write_text("marker")
    assert zu.upload(TOKEN, call=fake, folder=str(folder), sleep=lambda w: None) == 0
    assert [c[1] for c in fake.calls if c[0] == "PUT"] == ["https://sandbox.zenodo.org/api/files/abc/A.zip"]

    def bad(method, url, token, body=None, content_type=None):
        return (201, {"checksum": "md5:wrong"}) if method == "PUT" else (200, {"files": []})
    assert zu.upload(TOKEN, call=bad, folder=str(folder), sleep=lambda w: None) == 1


def test_upload_retries_a_gateway_timeout_and_skips_files_already_there(state_file, tmp_path):
    fake = FakeZenodo()
    zu.create(TOKEN, True, call=fake)
    folder = tmp_path / "bundle"
    folder.mkdir()
    (folder / "A.zip").write_bytes(b"aaa")
    (folder / "B.zip").write_bytes(b"bbb")
    answers = iter([(504, "<html>"), (504, "<html>")])

    def flaky(method, url, token, body=None, content_type=None):
        if method == "GET":
            return 200, {"files": [{"filename": "A.zip", "checksum": hashlib.md5(b"aaa").hexdigest()}]}
        assert url.endswith("/B.zip")                      # A.zip is skipped
        return next(answers, None) or fake(method, url, token, body, content_type)
    waited = []
    assert zu.upload(TOKEN, call=flaky, folder=str(folder), sleep=waited.append) == 0
    assert waited == [0, 10, 30]


def test_the_real_http_function_refuses_any_action_such_as_publish():
    with pytest.raises(RuntimeError):
        zu.http("POST", "https://zenodo.org/api/deposit/depositions/1/actions/publish", TOKEN)
