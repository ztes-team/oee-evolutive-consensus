"""Study X9 (experiments/case-models): every registered prediction holds, the results are the same when
computed again, the stored records replay, and the written systems meet their expected ends."""
import gzip
import json
import subprocess
import sys

from ztes.substrate.replay import verify

from conftest import ROOT
from studies import driver

X9 = ROOT / "experiments" / "case-models"
RESULTS = json.loads((X9 / "results" / "results.json").read_text(encoding="utf-8"))


def test_every_x9_prediction_holds():
    """Rows 4, 6 and 26 of docs/claims.md: A1-A4 and B1-B3 of the registered design."""
    assert RESULTS["predictions"] == driver("case-models").predictions(RESULTS)
    assert len(RESULTS["predictions"]) == 7 and all(RESULTS["predictions"].values())
    dao = RESULTS["dao"]["10"]
    assert dao["R"]["moved"] == 10_000 and dao["R"]["burned_in_log"] == 10_000 and dao["R"]["total_supply_fall"] == 1_000
    assert dao["Z"]["moved"] == 1_000 and dao["Z"]["refusals"] == list(range(2, 11))
    commands = {s: {a: len(v) if a != "Z" else len(v["commands"]) for a, v in x.items()}
                for s, x in RESULTS["mcas"].items()}
    assert commands["B-1"] == {"O": 10, "S": 0, "H": 1, "F": 0, "Z": 0}
    assert commands["B-2"] == {"O": 10, "S": 10, "H": 1, "F": 1, "Z": 1}


def test_x9_computed_again(tmp_path):
    r = subprocess.run([sys.executable, str(X9 / "run.py"), "--check"], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and "results agree" in r.stdout, r.stdout + r.stderr
    subprocess.run([sys.executable, str(X9 / "run.py"), "--write", str(tmp_path)], capture_output=True, text=True, check=True)
    for name in ("dao-10", "mcas-b-1", "mcas-b-3"):
        r = subprocess.run([sys.executable, "-m", "ztes", "run", str(tmp_path / name)], capture_output=True, text=True)
        assert r.returncode == 0 and "Expect  OK" in r.stdout and ": OK" in r.stdout, r.stdout[-1500:]


def test_the_records_of_x9_replay():
    records = json.loads(gzip.open(X9 / "results" / "records.json.gz", "rt", encoding="utf-8").read())
    assert {"dao-10", "mcas-b-1", "mcas-b-2", "mcas-b-3", "mcas-b-4"} <= set(records)
    assert all(verify(C) == [] for C in records.values())
