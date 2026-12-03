"""Files that must never change: the testbed used by every block, and approved pre-specifications."""
import hashlib
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TESTBED_SHA = "5d3894e5d5917ec3edf6f2a46c997d590038f2b765f6633028a1232b39e0c646"


def sha(path):
    with open(os.path.join(ROOT, path), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def test_testbed_is_the_version_used_by_every_block():
    assert sha("src/testbed.py") == TESTBED_SHA


def test_approved_prespecifications_are_unchanged():
    with open(os.path.join(ROOT, "docs", "prespec", "HASHES.txt"), encoding="utf-8") as fh:
        lines = [l.split() for l in fh if l.strip()]
    assert lines
    for digest, path in lines:
        assert sha(path) == digest, f"{path} changed after approval"
