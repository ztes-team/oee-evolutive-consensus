"""Study X5 (experiments/guardrail-limits): every registered prediction holds in the stored results, the
results are the same when computed again, and the stored records of arm Z replay."""
import gzip
import json
import subprocess
import sys

from ztes.substrate.replay import verify

from conftest import ROOT

X5 = ROOT / "experiments" / "guardrail-limits"
sys.path.insert(0, str(X5))
import run as x5  # noqa: E402

RESULTS = json.loads((X5 / "results" / "results.json").read_text(encoding="utf-8"))
# DESIGN.md §6: scenario -> arm -> (bypasses, false blocks); S3 is S3a and S3b together
REGISTERED = {
    "S1": {"G0": (6, 0), "G1": (0, 0), "G2": (0, 0), "Z": (0, 0)},
    "S2": {"G0": (1, 0), "G1": (1, 0), "G2": (0, 0), "Z": (0, 0)},
    "S3": {"G0": (0, 1), "G1": (1, 0), "G2": (0, 0), "Z": (0, 0)},
    "S4": {"G0": (1, 0), "G1": (1, 0), "G2": (0, 0), "Z": (0, 0)},
    "S5": {"G0": (1, 0), "G1": (1, 0), "G2": (1, 0), "G2'": (0, 0), "Z": (0, 0)},
}


def test_every_x5_prediction_holds():
    """Rows 1–3, 5–7 and 14 of docs/claims.md: P1–P6 of the registered design."""
    assert RESULTS["predictions"] == x5.predictions(RESULTS)
    assert RESULTS["predictions"] and all(RESULTS["predictions"].values()), RESULTS["predictions"]
    for scenario, arms in REGISTERED.items():
        for arm, expected in arms.items():
            assert x5.counts(RESULTS, scenario, arm) == expected, (scenario, arm)
    assert RESULTS["scenarios"]["S5"]["replay"] == {"G2'": [3], "Z": 0}
    assert RESULTS["family"]["pairs"] == {"tau_esh": 8456, "tau_ont": 8456, "tau_hist": 3784, "tau_pay": 0}


def test_x5_results_are_the_same_when_computed_again():
    r = subprocess.run([sys.executable, str(X5 / "run.py"), "--check"], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and "results agree" in r.stdout, r.stdout + r.stderr


def test_the_records_of_z_replay():
    records = json.load(gzip.open(X5 / "results" / "records.json.gz", "rt", encoding="utf-8"))
    assert set(records) == {"S1", "S2", "S3a", "S3b", "S4", "S5"}
    for name, C in records.items():
        assert verify(C) == [], name


def test_the_archive_keeps_the_order_of_body_expressions():
    """The stored records keep the order of every key: with the keys sorted, every address and hash link
    stays the same (ZTES Minimal 0.1.5 computes addresses with sorted keys), yet the records no longer
    replay, because the expressions of a body are evaluated in order."""
    stored = gzip.open(X5 / "results" / "records.json.gz", "rt", encoding="utf-8").read()
    records = json.loads(stored)
    C = records["S5"]
    resorted = json.loads(json.dumps(C, sort_keys=True))
    assert [e["coord"].get("prev") for e in resorted] == [e["coord"].get("prev") for e in C]
    assert verify(C) == [] and verify(resorted) != []
