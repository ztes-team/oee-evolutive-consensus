"""Study X10 (experiments/verifier-taxonomy): every registered prediction holds, the results are the same
when computed again, and the stored records replay."""
import gzip
import json
import subprocess
import sys

from ztes.substrate.replay import verify

from conftest import ROOT
from studies import driver

X10 = ROOT / "experiments" / "verifier-taxonomy"
RESULTS = json.loads((X10 / "results" / "results.json").read_text(encoding="utf-8"))


def test_every_x10_prediction_holds():
    """Rows 6, 26 and 28 of docs/claims.md: P1-P6 of the registered design."""
    assert RESULTS["predictions"] == driver("verifier-taxonomy").predictions(RESULTS)
    assert len(RESULTS["predictions"]) == 6 and all(RESULTS["predictions"].values())
    assert {arm for arm, c in RESULTS["columns"].items() if c["oee_complete"]} == {"AX", "EC"}
    assert RESULTS["z"]["EC"]["S2"]["refusals"] == {"1": ["v_kyc"]}


def test_x10_computed_again():
    r = subprocess.run([sys.executable, str(X10 / "run.py"), "--check"], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and "results agree" in r.stdout, r.stdout + r.stderr


def test_the_records_of_x10_replay():
    records = json.loads(gzip.open(X10 / "results" / "records.json.gz", "rt", encoding="utf-8").read())
    assert len(records) == 17 and all(verify(C) == [] for C in records.values())
