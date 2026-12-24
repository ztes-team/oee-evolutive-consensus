"""Study X14 (experiments/checkpoint-frontier): the stored verdicts follow from the stored results, and
the results are the same when computed again."""
import json
import subprocess
import sys

from conftest import ROOT
from studies import driver

X14 = ROOT / "experiments" / "checkpoint-frontier"
RESULTS = json.loads((X14 / "results" / "results.json").read_text(encoding="utf-8"))


def test_the_verdicts_of_x14_follow_from_its_results():
    """Row 32 of docs/claims.md: P2-P4 hold; P1 and P5 do not, for the causes found post hoc."""
    p = RESULTS["predictions"]
    assert p == driver("checkpoint-frontier").predictions(RESULTS) and len(p) == 5
    assert [k[:2] for k, v in p.items() if v] == ["P2", "P3", "P4"]
    assert all(x["max_proof_within_ceil_log2"] and x["all_valid_and_detected"] for x in RESULTS["post_hoc"].values())


def test_x14_computed_again():
    r = subprocess.run([sys.executable, str(X14 / "run.py"), "--check"], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and "results agree" in r.stdout, r.stdout + r.stderr
