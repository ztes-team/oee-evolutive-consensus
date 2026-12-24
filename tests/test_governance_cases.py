"""Study X11 (experiments/governance-cases): every registered prediction holds, the results are the same
when computed again, and the stored records replay."""
import gzip
import json
import subprocess
import sys

from ztes.substrate.replay import verify

from conftest import ROOT
from studies import driver

X11 = ROOT / "experiments" / "governance-cases"
RESULTS = json.loads((X11 / "results" / "results.json").read_text(encoding="utf-8"))


def test_every_x11_prediction_holds():
    """Rows 6 and 26 of docs/claims.md: K1-K4 and E1-E3 of the registered design."""
    assert RESULTS["predictions"] == driver("governance-cases").predictions(RESULTS)
    assert len(RESULTS["predictions"]) == 7 and all(RESULTS["predictions"].values())
    assert RESULTS["knight"]["O"]["over"] == 9_000 and RESULTS["knight"]["Z"]["held"] == 100
    assert RESULTS["equifax"]["O"]["exploits_admitted"] == 10 and RESULTS["equifax"]["Z"]["exploits_admitted"] == 0


def test_x11_computed_again():
    r = subprocess.run([sys.executable, str(X11 / "run.py"), "--check"], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and "results agree" in r.stdout, r.stdout + r.stderr


def test_the_records_of_x11_replay():
    records = json.loads(gzip.open(X11 / "results" / "records.json.gz", "rt", encoding="utf-8").read())
    assert set(records) == {"knight", "equifax", "equifax-certificate-renewed", "equifax-certificate-lapse"}
    assert all(verify(C) == [] for C in records.values())


def test_the_certificate_as_an_abstraction_of_its_own():
    """The example added after the run (Change 2): with renewal the monitor never lapses and every request
    is decided under a verdict; without renewal the expiry is an event and the next request waits."""
    renewed, lapse = RESULTS["certificate_example"]["renewed"], RESULTS["certificate_example"]["lapse"]
    assert renewed["decided"] == 20 and renewed["expired"] == [] and renewed["every_decision_monitored"]
    assert (renewed["ordinary_served"], renewed["exploits_refused"], renewed["exploits_served"]) == (10, 10, 0)
    assert len(renewed["certificate_events"]) == 4 and renewed["replays"]
    assert lapse["decided"] == 8 and lapse["requests_recorded"] == 9 and lapse["expired"] == [1] and lapse["replays"]
