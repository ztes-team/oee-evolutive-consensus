"""Study X7 (experiments/fixed-points): every registered prediction holds, the deterministic results are
the same when computed again, and the stored records replay."""
import gzip
import json
import subprocess
import sys

from ztes.substrate.replay import verify

from conftest import ROOT
from studies import driver

X7 = ROOT / "experiments" / "fixed-points"
RESULTS = json.loads((X7 / "results" / "results.json").read_text(encoding="utf-8"))


def test_every_x7_prediction_holds():
    """Rows 18 and 20 of docs/claims.md: P1–P5 of the registered design."""
    assert RESULTS["predictions"] == driver("fixed-points").predictions(RESULTS)
    assert len(RESULTS["predictions"]) == 8 and all(RESULTS["predictions"].values())
    assert sorted({tuple(x["admitted"]) for x in RESULTS["agenda"]["K"]}) == [("a", "c"), ("b", "c")]
    assert RESULTS["set_operator"]["K"]["total"] == 29_000
    assert sum(RESULTS["worker_frequencies"].values()) == 20


def test_x7_computed_again():
    r = subprocess.run([sys.executable, str(X7 / "run.py"), "--check"], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and "results agree" in r.stdout, r.stdout + r.stderr


def test_the_records_of_x7_replay():
    records = json.loads(gzip.open(X7 / "results" / "records.json.gz", "rt", encoding="utf-8").read())
    assert len(records) == 12 and all(verify(C) == [] for C in records.values())
