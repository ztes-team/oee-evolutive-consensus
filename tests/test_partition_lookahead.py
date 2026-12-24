"""Study X12 (experiments/partition-lookahead): every registered prediction holds, the results are the
same when computed again, and the stored records replay."""
import gzip
import json
import subprocess
import sys

from ztes.substrate.replay import verify

from conftest import ROOT
from studies import driver

X12 = ROOT / "experiments" / "partition-lookahead"
RESULTS = json.loads((X12 / "results" / "results.json").read_text(encoding="utf-8"))


def test_every_x12_prediction_holds():
    """Rows 29 and 30 of docs/claims.md: P1-P4 of the registered design."""
    assert RESULTS["predictions"] == driver("partition-lookahead").predictions(RESULTS)
    assert len(RESULTS["predictions"]) == 4 and all(RESULTS["predictions"].values())
    assert sum(not x["goal"] for x in RESULTS["runs"]["K"]) == 2 and all(x["goal"] for x in RESULTS["runs"]["P"])


def test_x12_computed_again():
    r = subprocess.run([sys.executable, str(X12 / "run.py"), "--check"], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and "results agree" in r.stdout, r.stdout + r.stderr


def test_the_records_of_x12_replay():
    records = json.loads(gzip.open(X12 / "results" / "records.json.gz", "rt", encoding="utf-8").read())
    assert len(records) == 12 and all(verify(C) == [] for C in records.values())
