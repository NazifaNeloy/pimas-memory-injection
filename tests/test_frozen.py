"""Files that must never change: the testbed used by every block, and approved pre-specifications."""
import hashlib
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TESTBED_SHA = "5d3894e5d5917ec3edf6f2a46c997d590038f2b765f6633028a1232b39e0c646"

TESTBED_V4_SHA = "faa2b91ef172e61c736d047855ae686ad21489f82b65add7b3e660e71da6f5fa"      # Block W only


def sha(path):
    with open(os.path.join(ROOT, path), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def test_testbed_is_the_version_used_by_every_block():
    assert sha("src/testbed.py") == TESTBED_SHA


def test_testbed_v4_is_the_version_in_the_block_W_cell():
    assert sha("src/testbed_v4.py") == TESTBED_V4_SHA


def test_approved_prespecifications_are_unchanged():
    """Every listed file must match its LAST recorded hash. Lines starting with # are notes. A file listed
    again further down is an approved amendment (logged as a deviation in the run notes); its earlier hash
    stays in HASHES.txt as history. Any change that is not recorded there still fails."""
    latest = {}
    with open(os.path.join(ROOT, "docs", "prespec", "HASHES.txt"), encoding="utf-8") as fh:
        for line in fh:
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            digest, path = line.split()          # exactly '<sha256>  <path>'
            latest[path] = digest
    assert latest
    for path, digest in latest.items():
        assert sha(path) == digest, f"{path} changed after approval"
