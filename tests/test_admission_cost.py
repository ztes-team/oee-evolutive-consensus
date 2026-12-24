"""Study X13 (experiments/admission-cost): the stored verdicts follow from the stored measurements, the
deterministic results are the same when computed again, and the stored records replay. Times depend on
the machine, so they are not measured again here."""
import gzip
import json
import subprocess
import sys

from ztes.substrate.replay import verify

from conftest import ROOT
from studies import driver

X13 = ROOT / "experiments" / "admission-cost"
RESULTS = json.loads((X13 / "results" / "results.json").read_text(encoding="utf-8"))


def test_the_verdicts_of_x13_follow_from_its_measurements():
    """Row 31 of docs/claims.md: P1-P5 of the registered design, as measured; P2 and P4 did not hold."""
    p = RESULTS["predictions"]
    assert p == driver("admission-cost").predictions(RESULTS) and len(p) == 5
    assert p["P1 A and B decide alike, C admits all, every record replays"]
    assert p["P5 the bytes per event vary by less than 25 %; B's are larger than A's"]
    marginal = RESULTS["post_hoc"]["marginal_ms_per_request"]
    assert max(marginal["B"]) < min(marginal["A_open"][1:])          # the carried aggregate stays cheap


def test_x13_computed_again():
    r = subprocess.run([sys.executable, str(X13 / "run.py"), "--check"], capture_output=True, text=True, timeout=900)
    assert r.returncode == 0 and "results agree" in r.stdout, r.stdout + r.stderr


def test_the_records_of_x13_replay():
    records = json.loads(gzip.open(X13 / "results" / "records.json.gz", "rt", encoding="utf-8").read())
    assert set(records) == {"A-250", "B-250", "C-250"} and all(verify(C) == [] for C in records.values())
