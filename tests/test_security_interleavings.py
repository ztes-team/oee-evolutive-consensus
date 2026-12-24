"""Study X6 (experiments/security-interleavings): every registered prediction holds, the deterministic
results are the same when computed again, the stored records replay, and the system of Part B meets
its expected end."""
import gzip
import json
import subprocess
import sys

from ztes.substrate.replay import verify

from conftest import ROOT
from studies import driver

X6 = ROOT / "experiments" / "security-interleavings"
RESULTS = json.loads((X6 / "results" / "results.json").read_text(encoding="utf-8"))


def test_every_x6_prediction_holds():
    """Rows 4 and 13 of docs/claims.md: P1–P4 of the registered design."""
    assert RESULTS["predictions"] == driver("security-interleavings").predictions(RESULTS)
    assert len(RESULTS["predictions"]) == 4 and all(RESULTS["predictions"].values())
    assert sorted(x["total"] for x in RESULTS["check_then_act"]) == [15_000, 15_000, 30_000, 30_000, 30_000, 30_000]
    assert RESULTS["reentry"]["contract"]["paid"] == 100_000 and RESULTS["reentry"]["ztes"]["paid"] == 10_000
    assert len(RESULTS["workers"]) == 20


def test_x6_computed_again(tmp_path):
    r = subprocess.run([sys.executable, str(X6 / "run.py"), "--check"], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and "results agree" in r.stdout, r.stdout + r.stderr
    r = subprocess.run([sys.executable, str(X6 / "run.py"), "--write", str(tmp_path)], capture_output=True, text=True)
    r = subprocess.run([sys.executable, "-m", "ztes", "run", str(tmp_path / "reentry")], capture_output=True, text=True)
    assert r.returncode == 0 and "Expect  OK" in r.stdout and ": OK" in r.stdout, r.stdout[-1500:]


def test_the_records_of_x6_replay():
    records = json.loads(gzip.open(X6 / "results" / "records.json.gz", "rt", encoding="utf-8").read())
    assert set(records) == {"race-ab", "race-ba", "reentry"}
    assert all(verify(C) == [] for C in records.values())
