"""The ZTES systems of studies X6, X7, X9–X13, X15–X17 and X19–X21 are in the repository, under systems/ of each study, so that
they can be read without running anything. Each is exactly what the driver of its study writes with
--write, and each runs to its end and replays."""
import subprocess
import sys

import pytest

from conftest import ROOT

STUDIES = {"security-interleavings": ["race-ab", "race-ba", "reentry"],
           "fixed-points": ["K-abc", "M-abc"],
           "case-models": ["dao-10", "mcas-b-1", "mcas-b-2", "mcas-b-3", "mcas-b-4"],
           "verifier-taxonomy": ["ax-s5", "ax-s6", "ec-gap-s1", "ec-s5", "ec-s6"],
           "governance-cases": ["equifax", "equifax-certificate", "equifax-certificate-lapse", "knight"],
           "partition-lookahead": ["K-abm", "P-abm"],
           "admission-cost": ["a-250", "b-250", "c-250"],
           "prompt-injection": ["z", "z-unchecked"],
           "test-tampering": ["zr-s3", "zs-s2", "zs-s3", "zs-s4b"],
           "shutdown-authority": ["z-replace", "z-resume", "z-unchecked-replace"],
           "seed-after-submission": ["za-adaptive", "za-probe-again", "za-probe-agent", "za-probe-early",
                                     "zb-adaptive", "zp-adaptive"],
           "delegated-shutdown": ["zall-chain", "zp-chain", "zt-chain", "zt-outside", "zt-replica", "zt-resume"],
           "value-provenance": ["z-a", "z-b", "za-a", "za-b", "zq-a", "zq-b", "zv-a", "zv-b"]}


def files(d):
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in d.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts}


@pytest.mark.parametrize("study", sorted(STUDIES))
def test_the_systems_on_disk_are_those_the_driver_writes(study, tmp_path):
    r = subprocess.run([sys.executable, str(ROOT / "experiments" / study / "run.py"), "--write", str(tmp_path)],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr
    on_disk = ROOT / "experiments" / study / "systems"
    assert sorted(p.name for p in on_disk.iterdir() if p.is_dir()) == sorted(STUDIES[study])
    for name in STUDIES[study]:
        assert files(on_disk / name) == files(tmp_path / name), name


@pytest.mark.parametrize("path", [f"{s}/systems/{n}" for s, names in sorted(STUDIES.items()) for n in names])
def test_each_system_on_disk_runs_and_replays(path):
    r = subprocess.run([sys.executable, "-m", "ztes", "run", str(ROOT / "experiments" / path)],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and "R2  replay of" in r.stdout and ": OK" in r.stdout, r.stdout[-1500:]
    assert "Expect  FAIL" not in r.stdout
