"""The systems in examples/ are copies of ZTES Minimal 0.1.6 and OEE Heuristic Agents 1.1.0: their
digests are those listed in examples/SHA256SUMS.txt, and each runs to the end stated in its
system.json and replays (R2)."""
import hashlib
import subprocess
import sys

import pytest

from conftest import EXAMPLES, SYSTEMS

OWN = {"SHA256SUMS.txt", "README.md"}          # the two files of examples/ written here


def listed():
    out = {}
    for line in (EXAMPLES / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, path = line.split(maxsplit=1)
        out[path] = digest
    return out


def test_the_copies_have_the_listed_digests():
    digests = listed()
    present = {p.relative_to(EXAMPLES).as_posix() for p in EXAMPLES.rglob("*")
               if p.is_file() and "__pycache__" not in p.parts}
    assert present - OWN == set(digests)
    for path, digest in digests.items():
        assert hashlib.sha256((EXAMPLES / path).read_bytes()).hexdigest() == digest, path


@pytest.mark.parametrize("name", SYSTEMS)
def test_the_system_meets_its_expected_end_and_replays(name):
    r = subprocess.run([sys.executable, "-m", "ztes", "run", str(EXAMPLES / name)],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    assert "R2  replay of" in r.stdout and ": OK" in r.stdout
    assert "Expect  OK" in r.stdout
