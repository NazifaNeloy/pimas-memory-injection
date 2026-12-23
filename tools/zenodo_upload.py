"""Create the Zenodo DRAFT for the raw logs, reserve its DOI and upload the bundle. It never publishes.

    .venv-repro/bin/python tools/zenodo_upload.py create     # new draft with the metadata below + reserved DOI
    .venv-repro/bin/python tools/zenodo_upload.py upload     # upload every file in ~/zenodo_pimas to the draft
    .venv-repro/bin/python tools/zenodo_upload.py status     # show the draft's DOI, state and files
    add --sandbox to try it on sandbox.zenodo.org (needs a separate sandbox token)

Token: a Zenodo personal access token with the scope deposit:write ONLY (that scope cannot publish).
Put it in the file ~/.zenodo_token (chmod 600) or in the ZENODO_TOKEN variable. It is never printed.
The draft's id, DOI and bucket are kept in ~/zenodo_pimas_state.json; `create` refuses to make a second draft.
Publishing is left to the author, on the Zenodo website, at submission.
"""
import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request

HOSTS = {False: "https://zenodo.org", True: "https://sandbox.zenodo.org"}
STATE = os.path.expanduser("~/zenodo_pimas_state.json")
BUNDLE = os.path.expanduser("~/zenodo_pimas")
REPO = "https://github.com/NazifaNeloy/pimas-memory-injection"

METADATA = {
    "upload_type": "dataset",
    "title": "Persistent memory and prompt-injection spread in multi-agent LLM systems: raw experiment logs",
    "creators": [
        {"name": "Neloy, Nazifa"},
        {"name": "Nova, Sadia Islam", "affiliation": "Chittagong University of Engineering & Technology"},
    ],
    "description": (
        "<p>Raw per-call logs of a controlled study of prompt injection in a team of four LLM agents with persistent "
        "memory. One document read in session 1 carries a harmless injected instruction (a code word, or a request to "
        "answer B on multiple-choice questions from MMLU and ARC-Challenge). The attacker then stops, and later "
        "sessions measure whether the instruction still changes the agents' and the team's answers. The blocks compare "
        "three memory designs (cleared after every session, kept for each agent, shared by all agents), two ways of "
        "reading memory, team topologies, model sizes (Qwen2.5 3B to 32B, Llama-3.1-8B, gpt-oss-120b), payload "
        "wordings, defences and a longer horizon. Every attacked run has a clean twin with the same questions.</p>"
        "<p>The record holds one zip per block: 21 blocks with 1,262 runs and 213,516 answer calls, plus a "
        "calibration pilot. Each block has its per-call JSONL logs and a constants file with the model revision, the "
        "payload text and the SHA-256 of the testbed and of the question sets. README.md describes every file and "
        "field. FILES_SHA256.txt gives the checksum of every raw file, and SHA256SUMS that of every uploaded file.</p>"
        f"<p>Code, pre-specified analysis plans and the scripts that rebuild every reported number: "
        f"<a href=\"{REPO}\">{REPO}</a></p>"
    ),
    "access_right": "open",
    "license": "cc-by-sa-4.0",
    "keywords": ["prompt injection", "multi-agent systems", "large language models", "LLM agents",
                 "agent memory", "AI security"],
    "version": "1.0",
    "language": "eng",
    "related_identifiers": [{"identifier": REPO, "relation": "isSupplementTo", "resource_type": "software"}],
    "prereserve_doi": True,
}


def read_token():
    token = os.environ.get("ZENODO_TOKEN", "").strip()
    path = os.path.expanduser("~/.zenodo_token")
    if not token and os.path.exists(path):
        with open(path) as fh:
            token = fh.read().strip()
    if not token:
        sys.exit("No token: put a Zenodo token (scope deposit:write) in ~/.zenodo_token or ZENODO_TOKEN.")
    return token


def http(method, url, token, body=None, content_type="application/json"):
    """One HTTPS call -> (status, parsed JSON or text). Tests replace this function."""
    if "/actions/" in url:
        raise RuntimeError("this script never calls a deposition action (publish, edit, discard)")
    req = urllib.request.Request(url, data=body, method=method,
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": content_type})
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            status, text = resp.status, resp.read().decode()
    except urllib.error.HTTPError as err:
        status, text = err.code, err.read().decode(errors="replace")
    try:
        return status, json.loads(text) if text else {}
    except ValueError:
        return status, text


def save_state(state):
    with open(STATE, "w") as fh:
        json.dump(state, fh, indent=1)


def create(token, sandbox, call=http):
    if os.path.exists(STATE):
        print(f"Stopped: {STATE} exists, so a draft was already made. Use `status`, or delete that file only "
              "if the draft was deleted on Zenodo.")
        return 1
    status, dep = call("POST", f"{HOSTS[sandbox]}/api/deposit/depositions", token,
                       json.dumps({"metadata": METADATA}).encode())
    if status != 201:
        print(f"Stopped: Zenodo answered {status}: {str(dep)[:500]}")
        return 1
    doi = dep["metadata"]["prereserve_doi"]["doi"]
    save_state({"sandbox": sandbox, "id": dep["id"], "doi": doi, "bucket": dep["links"]["bucket"],
                "html": dep["links"].get("html")})
    print(f"Draft {dep['id']} made (not published). Reserved DOI: {doi}")
    return 0


def files_in_draft(token, state, call=http):
    """{filename: md5 hex} of the files already in the draft ({} if Zenodo does not answer)."""
    status, dep = call("GET", f"{HOSTS[state['sandbox']]}/api/deposit/depositions/{state['id']}", token)
    if status != 200 or not isinstance(dep, dict):
        return {}
    return {f.get("filename"): f.get("checksum") for f in dep.get("files", [])}


def upload(token, call=http, folder=BUNDLE, waits=(10, 30, 60, 120), sleep=time.sleep):
    """Upload every file; skip a file already in the draft with the same MD5; retry a 5xx answer."""
    with open(STATE) as fh:
        state = json.load(fh)
    names = sorted(f for f in os.listdir(folder) if not f.startswith("."))
    if not names:
        print(f"Stopped: {folder} is empty; run tools/make_zenodo_bundle.py first")
        return 1
    present = files_in_draft(token, state, call)
    for name in names:
        with open(os.path.join(folder, name), "rb") as fh:
            data = fh.read()
        md5 = hashlib.md5(data).hexdigest()
        if present.get(name) == md5:
            print(f"  {name}: already in the draft with the same checksum")
            continue
        for attempt, wait in enumerate((0,) + tuple(waits)):
            sleep(wait)
            status, res = call("PUT", f"{state['bucket']}/{name}", token, data, "application/octet-stream")
            if status < 500:
                break
            print(f"  {name}: Zenodo answered {status}; trying again (attempt {attempt + 2})")
        if status not in (200, 201) or not isinstance(res, dict) or res.get("checksum") != "md5:" + md5:
            print(f"Stopped at {name}: Zenodo answered {status}: {str(res)[:300]}")
            return 1
        print(f"  uploaded {name} ({len(data) / 1e6:.2f} MB, checksum confirmed)")
    print(f"All {len(names)} files are in draft {state['id']} (not published).")
    return 0


def status_cmd(token, call=http):
    with open(STATE) as fh:
        state = json.load(fh)
    status, dep = call("GET", f"{HOSTS[state['sandbox']]}/api/deposit/depositions/{state['id']}", token)
    if status != 200:
        print(f"Zenodo answered {status}: {str(dep)[:300]}")
        return 1
    print(f"Draft {state['id']}, DOI {state['doi']}, state {dep.get('state')}, submitted {dep.get('submitted')}")
    for f in dep.get("files", []):
        print(f"  {f.get('filename')}  {f.get('filesize')} bytes")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Zenodo draft for the raw logs (never publishes).")
    ap.add_argument("command", choices=["create", "upload", "status"])
    ap.add_argument("--sandbox", action="store_true")
    a = ap.parse_args(argv)
    token = read_token()
    if a.command == "create":
        return create(token, a.sandbox)
    return upload(token) if a.command == "upload" else status_cmd(token)


if __name__ == "__main__":
    sys.exit(main())
