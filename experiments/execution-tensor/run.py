"""X8: the execution tensor, its spectrum and continuous representations. The design is DESIGN.md.

    python experiments/execution-tensor/run.py            compute, write results/, print the summary
    python experiments/execution-tensor/run.py --check    compute again and compare with results/
    python experiments/execution-tensor/run.py --write D  write the metronome (tag "a") under D

Plain Python (cmath): the tests need nothing beyond the substrate. plot.py draws the figures.
"""
import argparse
import cmath
import gzip
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path

from ztes.substrate.replay import verify
from ztes.substrate.store import MemoryStore, read
from ztes.system.authoring import read_directory
from ztes.system.system import System

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
LEVELS = ("work", "audit", "rule")
GRID = 1080                       # ξ = k/1080, k = 0..540: every multiple of 1/9 and 1/6
WINDOWS = {"before": (0, 108), "after": (109, 217)}
DIGITS = 9                        # stored floats are rounded, so that a check does not depend on the last bit of libm


def r(x):
    return round(x, DIGITS) + 0.0


# ---- the system --------------------------------------------------------------------------------------

def write_system(root, tag):
    d = Path(root) / f"metronome-{tag}"
    shutil.copytree(HERE / "system", d, ignore=shutil.ignore_patterns("__pycache__", "system.base.json"))
    base = json.loads((HERE / "system" / "system.base.json").read_text(encoding="utf-8"))
    base["constants"] = {**base["constants"], "TAG": tag}
    base["title"] += f' (tag "{tag}")'
    (d / "system.json").write_text(json.dumps(base, indent=1) + "\n", encoding="utf-8")
    return d


def run_metronome(tag):
    with tempfile.TemporaryDirectory() as tmp:
        d = write_system(tmp, tag)
        system, store = System.from_dict(read_directory(d)), MemoryStore()
        system.run(store, log=lambda *_: None)
        return list(read(store))


def executions(C):
    return [e for e in C if e["coord"]["kind"] == "exec"]


# ---- κ_C, two readings ---------------------------------------------------------------------------------

def kappa_counts(levels):
    """Reading A: the number of events of each level up to and including e."""
    count, out = dict.fromkeys(LEVELS, 0), []
    for lv in levels:
        count[lv] += 1
        out.append(tuple(count[x] for x in LEVELS))
    return out


def kappa_latest(levels):
    """Reading B: the position, within its level subsequence, of the latest event of each level up to and
    including e; 0 when there is none (the range {0, …, n−1} of Definition C.2)."""
    latest, seen, out = dict.fromkeys(LEVELS, 0), dict.fromkeys(LEVELS, 0), []
    for lv in levels:
        latest[lv] = seen[lv]
        seen[lv] += 1
        out.append(tuple(latest[x] for x in LEVELS))
    return out


def collisions(kappa):
    first, pairs = {}, []
    for t, k in enumerate(kappa):
        if k in first:
            pairs.append([first[k], t])
        else:
            first[k] = t
    return pairs


# ---- spectra ---------------------------------------------------------------------------------------------

def spectrum(positions, start, xi):
    """F(ξ) = Σ exp(−2πi ξ (t − start)) over the given positions: a trigonometric polynomial in ξ."""
    return sum(cmath.exp(-2j * math.pi * xi * (t - start)) for t in positions)


def window_positions(levels, level, window):
    u, v = window
    return [t for t in range(u, v) if levels[t] == level]


def continuous_spectrum(levels, level, window):
    pos = window_positions(levels, level, window)
    return [abs(spectrum(pos, window[0], k / GRID)) for k in range(GRID // 2 + 1)]


def maximizers(mags, tol=1e-9):
    top = max(mags)
    return top, [k for k, m in enumerate(mags) if abs(m - top) < tol]


def coherence(levels, xi):
    """Q after every event once the first audit is recorded: |Σ exp(−2πi ξ t)| / m over the audits so far."""
    s, m, out = 0j, 0, []
    for t, lv in enumerate(levels):
        if lv == "audit":
            s += cmath.exp(-2j * math.pi * xi * t)
            m += 1
        out.append(abs(s) / m if m else None)
    return out


def dft(x):
    N = len(x)
    return [sum(x[t] * cmath.exp(-2j * math.pi * k * t / N) for t in range(N)) for k in range(N)]


def idft(X):
    N = len(X)
    return [sum(X[k] * cmath.exp(2j * math.pi * k * t / N) for k in range(N)) / N for t in range(N)]


# ---- forensic queries ------------------------------------------------------------------------------------

class Counted:
    """A sorted list whose binary searches count their comparisons."""

    def __init__(self, items):
        self.items, self.comparisons = sorted(items), 0

    def bisect_left(self, x):
        lo, hi = 0, len(self.items)
        while lo < hi:
            mid = (lo + hi) // 2
            self.comparisons += 1
            if self.items[mid] < x:
                lo = mid + 1
            else:
                hi = mid
        return lo

    def range(self, lo, hi):
        a, b = self.bisect_left(lo), self.bisect_left(hi)
        return self.items[a:b]


def rhythm(c1, c2, p1=8, p2=5):
    """The level sequence of the metronome with c1 cycles of p1 and c2 cycles of p2, in plain Python."""
    return (["work"] * p1 + ["audit"]) * c1 + ["rule"] + (["work"] * p2 + ["audit"]) * c2


def queries(levels):
    """The three queries over the level index (a sorted list of (level, position)), with their comparisons."""
    n = len(levels)
    index = [(lv, t) for t, lv in enumerate(levels)]
    out = {"n": n, "bound": 2 * math.ceil(math.log2(n + 1)), "scan": n}
    lo = n // 4
    q = Counted(index)
    res = q.range(("audit", lo), ("audit", lo + 64))
    out["audits_in_range"] = {"result": len(res), "comparisons": q.comparisons}
    q = Counted(index)
    change = q.range(("rule", -1), ("rule", n))
    out["governed_change"] = {"result": [t for _, t in change], "comparisons": q.comparisons}
    t0 = change[0][1]
    q = Counted(index)
    res = q.range(("audit", t0), ("audit", n))
    out["audits_after_change"] = {"result": len(res), "comparisons": q.comparisons}
    # the same answers by scanning every event
    assert len(res) == sum(1 for t, lv in enumerate(levels) if lv == "audit" and t > t0)
    return out


# ---- the study -------------------------------------------------------------------------------------------

def study():
    records = {tag: run_metronome(tag) for tag in ("a", "b")}
    E = executions(records["a"])
    levels = [e["coord"]["abstraction"] for e in E]
    res = {"events": len(E), "per_level": {lv: levels.count(lv) for lv in LEVELS},
           "positions": {lv: [t for t, x in enumerate(levels) if x == lv][:3] + ["…"] for lv in LEVELS},
           "rule_at": levels.index("rule"), "replays": {t: verify(C) == [] for t, C in records.items()}}
    # κ
    kA, kB = kappa_counts(levels), kappa_latest(levels)
    res["kappa"] = {"A": {"distinct": len(set(kA)), "collisions": collisions(kA)},
                    "B": {"distinct": len(set(kB)), "collisions": collisions(kB)}}
    # continuous spectra, peaks and cross-level correlation
    res["spectra"] = {}
    for w, window in WINDOWS.items():
        mags = continuous_spectrum(levels, "audit", window)
        top, at = maximizers(mags)
        fundamental = min(k for k in at if k > 0)
        xi = fundamental / GRID
        Fw = spectrum(window_positions(levels, "work", window), window[0], xi)
        Fa = spectrum(window_positions(levels, "audit", window), window[0], xi)
        corr = Fw * Fa.conjugate()
        res["spectra"][w] = {"window": list(window), "max": r(top), "maximizers": [f"{k}/{GRID}" for k in at],
                             "fundamental": f"{fundamental}/{GRID}", "corr_real": r(corr.real), "corr_imag": r(corr.imag),
                             "magnitude": [r(m) for m in mags]}
    # phase coherence at the rhythm of the first regime
    Q = coherence(levels, 1 / 9)
    dQ = [None if (t == 0 or Q[t - 1] is None) else Q[t] - Q[t - 1] for t in range(len(Q))]
    first = next(t for t in range(len(dQ)) if dQ[t] is not None and abs(dQ[t]) > 1e-12)
    res["coherence"] = {"Q": [None if q is None else r(q) for q in Q],
                        "audits_with_Q_1": sum(1 for t, lv in enumerate(levels) if lv == "audit" and abs(Q[t] - 1) < 1e-12),
                        "max_abs_change_9_to_113": r(max(abs(dQ[t]) for t in range(9, 114))),
                        "first_change_at": first, "first_change": r(dQ[first]),
                        "change_at_rule": r(dQ[res["rule_at"]])}
    # Parseval and the inverse, per level
    N = len(levels)
    res["parseval"] = {}
    for lv in LEVELS:
        x = [1 if v == lv else 0 for v in levels]
        X = dft(x)
        back = idft(X)
        res["parseval"][lv] = {"energy": r(sum(abs(c) ** 2 for c in X)), "N_times_count": N * sum(x),
                               "max_inverse_error": r(max(abs(b - v) for b, v in zip(back, x)))}
    # the two records: same coordinates, different payloads
    Eb = executions(records["b"])
    levels_b = [e["coord"]["abstraction"] for e in Eb]
    res["payloads"] = {"same_levels": levels_b == levels, "same_kappa": kappa_counts(levels_b) == kA,
                       "same_spectra": all(continuous_spectrum(levels_b, "audit", w) == continuous_spectrum(levels, "audit", w)
                                           for w in WINDOWS.values()),
                       "records_differ": records["a"] != records["b"],
                       "payloads_differ": [e["payload"] for e in E] != [e["payload"] for e in Eb]}
    # forensic queries, on the record and on longer rhythms generated in Python
    res["queries"] = {"record": queries(levels), "generated_equals_record": rhythm(12, 18) == levels,
                      "longer": [queries(rhythm(c, c)) for c in (17, 68, 273, 1092)]}
    return res, records


def predictions(res):
    p = {}
    p["setup: 217 events, 186/30/1, rule at 108, both replay"] = (
        res["events"] == 217 and res["per_level"] == {"work": 186, "audit": 30, "rule": 1} and res["rule_at"] == 108
        and all(res["replays"].values()))
    p["P1 reading A: 217 distinct coordinates"] = res["kappa"]["A"] == {"distinct": 217, "collisions": []}
    p["P2 reading B: exactly two collisions"] = (res["kappa"]["B"]["distinct"] == 215
                                                  and res["kappa"]["B"]["collisions"] == [[7, 8], [107, 108]])
    b, a = res["spectra"]["before"], res["spectra"]["after"]
    p["P3 the spectrum shows the rhythm"] = (
        b["max"] == 12 and b["maximizers"] == ["0/1080", "120/1080", "240/1080", "360/1080", "480/1080"]
        and b["fundamental"] == "120/1080"
        and a["max"] == 18 and a["maximizers"] == ["0/1080", "180/1080", "360/1080", "540/1080"]
        and a["fundamental"] == "180/1080")
    p["P4 levels in antiphase"] = (b["corr_real"] == -144 and abs(b["corr_imag"]) < 1e-9
                                   and a["corr_real"] == -324 and abs(a["corr_imag"]) < 1e-9)
    c = res["coherence"]
    expected = abs(12 + cmath.exp(2j * math.pi * 2 / 9)) / 13 - 1
    p["P5 continuity and the phase transition"] = (
        c["audits_with_Q_1"] == 12 and c["max_abs_change_9_to_113"] == 0 and c["change_at_rule"] == 0
        and c["first_change_at"] == 114 and round(c["first_change"], 4) == -0.0605
        and abs(c["first_change"] - expected) < 1e-9)
    p["P6 Parseval and the inverse"] = all(
        x["energy"] == x["N_times_count"] and x["max_inverse_error"] < 1e-9 for x in res["parseval"].values())
    p["P6 spectra see coordinates, not payloads"] = res["payloads"] == {
        "same_levels": True, "same_kappa": True, "same_spectra": True, "records_differ": True, "payloads_differ": True}
    qs = [res["queries"]["record"]] + res["queries"]["longer"]
    p["P7 forensic queries in logarithmic comparisons"] = res["queries"]["generated_equals_record"] and all(
        q[k]["comparisons"] <= q["bound"] for q in qs for k in ("audits_in_range", "governed_change", "audits_after_change"))
    return p


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--write", metavar="DIR")
    args = ap.parse_args()
    if args.write:
        print(write_system(args.write, "a"))
        return 0
    res, records = study()
    res["predictions"] = predictions(res)
    text = json.dumps(res, indent=1, sort_keys=True) + "\n"
    rec = json.dumps(records, ensure_ascii=False)                 # the order of every key kept (see X5)
    if args.check:
        same = (text == (RESULTS / "results.json").read_text(encoding="utf-8")
                and rec == gzip.open(RESULTS / "records.json.gz", "rt", encoding="utf-8").read())
        print("results agree" if same else "RESULTS DIFFER")
        return 0 if same else 1
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "results.json").write_text(text, encoding="utf-8")
    with gzip.GzipFile(RESULTS / "records.json.gz", "wb", mtime=0) as g:
        g.write(rec.encode("utf-8"))
    print("events", res["events"], res["per_level"], "rule at", res["rule_at"], "replays", res["replays"])
    print("kappa", res["kappa"])
    for w, s in res["spectra"].items():
        print(w, {k: v for k, v in s.items() if k != "magnitude"})
    print("coherence", {k: v for k, v in res["coherence"].items() if k != "Q"})
    print("parseval", res["parseval"])
    print("payloads", res["payloads"])
    print("queries", [(q["n"], q["bound"], q["audits_in_range"]["comparisons"], q["governed_change"]["comparisons"],
                       q["audits_after_change"]["comparisons"]) for q in [res["queries"]["record"]] + res["queries"]["longer"]])
    for k, v in res["predictions"].items():
        print(f"  {k:55} {'holds' if v else 'FAILS'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
