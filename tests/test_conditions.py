"""The computations of docs/conditions.md (scripts/conditions.py): the ranks of the execution objects
under the standard coding (U1, row 8 of docs/claims.md) and a criterion with a cumulative cap (U2,
row 20). The tables of the page are the output of the script."""
import subprocess
import sys

from conftest import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
import conditions  # noqa: E402


def test_ranks_under_the_standard_coding():
    """U1: τ is above C at every length; ωτ is not above C, and the rank of C grows with its length."""
    rows = conditions.ranks()
    assert rows == [(1, 2, 2, 7), (2, 3, 2, 8), (5, 6, 2, 11), (8, 9, 2, 14)]
    assert all(t > c and t > o for _, c, o, t in rows)                  # τ above C and above ωτ
    assert all(c >= o for _, c, o, _ in rows) and rows[0][1] == rows[0][2]   # never ρ(C) < ρ(ωτ)


def test_a_cumulative_cap_is_not_monotone():
    """U2: the cap is not monotone; admission one at a time ends in one of two incomparable admissible
    sets, depending on the order; the set operator admits all three candidates, above the cap."""
    r = conditions.cap_example()
    assert r["non_monotone"] is True
    assert r["sequential_ends"] == {(12_000, 8_000): 3, (9_000, 8_000): 3}
    assert all(sum(end) <= conditions.CAP for end in r["sequential_ends"])
    assert r["set_operator_fixed_point"] == (12_000, 9_000, 8_000) and r["set_operator_total"] == 29_000


def test_the_page_shows_the_output_of_the_script():
    out = subprocess.run([sys.executable, str(ROOT / "scripts" / "conditions.py")],
                         capture_output=True, text=True, check=True).stdout
    page = (ROOT / "docs" / "conditions.md").read_text(encoding="utf-8")
    for line in out.splitlines():
        if line.startswith("|"):
            assert line in page, line
