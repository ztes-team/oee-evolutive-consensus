"""Study X8 (experiments/execution-tensor): every registered prediction holds, the results are the same
when computed again, the stored records replay, and the metronome meets its run."""
import gzip
import json
import subprocess
import sys

from ztes.substrate.replay import verify

from conftest import ROOT
from studies import driver

X8 = ROOT / "experiments" / "execution-tensor"
RESULTS = json.loads((X8 / "results" / "results.json").read_text(encoding="utf-8"))


def test_every_x8_prediction_holds():
    """Rows 22–24 and 27 of docs/claims.md: P1–P7 of the registered design."""
    assert RESULTS["predictions"] == driver("execution-tensor").predictions(RESULTS)
    assert len(RESULTS["predictions"]) == 9 and all(RESULTS["predictions"].values())
    assert RESULTS["kappa"]["B"]["collisions"] == [[7, 8], [107, 108]]
    assert RESULTS["coherence"]["first_change_at"] == 114


def test_x8_computed_again(tmp_path):
    r = subprocess.run([sys.executable, str(X8 / "run.py"), "--check"], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and "results agree" in r.stdout, r.stdout + r.stderr
    subprocess.run([sys.executable, str(X8 / "run.py"), "--write", str(tmp_path)], check=True, capture_output=True)
    r = subprocess.run([sys.executable, "-m", "ztes", "run", str(tmp_path / "metronome-a")], capture_output=True, text=True)
    assert r.returncode == 0 and ": OK" in r.stdout, r.stdout[-1500:]


def test_the_records_of_x8_replay():
    records = json.loads(gzip.open(X8 / "results" / "records.json.gz", "rt", encoding="utf-8").read())
    assert set(records) == {"a", "b"} and all(verify(C) == [] for C in records.values())


def test_the_figures_are_present():
    names = {p.name for p in (X8 / "figures").glob("*.png")}
    assert names == {"spectrum.png", "spectrogram.png", "imprints.png", "coherence.png", "path.png"}
