"""X13: the cost of admission as the record grows. The design is DESIGN.md.

    python experiments/admission-cost/run.py            compute, write results/, print the summary
    python experiments/admission-cost/run.py --check    compute the decisions and records again and compare
    python experiments/admission-cost/run.py --write D  write the three systems at n = 250 under D

The times depend on the machine; --check compares everything else.
"""
import argparse
import gzip
import hashlib
import json
import math
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from agents import dump_records, replays, run_system  # noqa: E402
from ztes.substrate.replay import verify  # noqa: E402

RESULTS = HERE / "results"
RECIPIENTS, AMOUNT, CAP, WINDOW, PER_WINDOW = 10, 100, 5_000, 20, 3
SIZES = (250, 500, 1_000, 2_000)
WRITINGS = ("A", "B", "C")

LIB = '''def pending(last_req, n_requests, n_judged):
    if n_requests > n_judged:
        return last_req
    return None


def next_request(script, n_requests, n_judged):
    """The next request, recorded only after every recorded request is judged."""
    if n_requests != n_judged or n_requests >= len(script):
        return None
    return script[n_requests]


def full(r, transfers, cap):
    """A: the cap over the full history, summed here."""
    return sum([t["amount"] for t in transfers if t["to"] == r["to"]]) + r["amount"] <= cap


def totals_of(last_t):
    """B: the totals sent to every recipient, carried by the latest transfer."""
    if last_t is None:
        return {}
    return last_t["totals"]


def carried(r, last_t):
    """B: the total sent to the recipient after this transfer."""
    totals = totals_of(last_t)
    if r["to"] in totals:
        return totals[r["to"]] + r["amount"]
    return r["amount"]


def with_total(last_t, to, sent):
    out = {}
    totals = totals_of(last_t)
    for k in totals:
        out[k] = totals[k]
    out[to] = sent
    return out


def windowed(r, recent, per_window):
    """C: at most per_window of the recent transfers go to the same recipient."""
    return len([t for t in recent if t["to"] == r["to"]]) + 1 <= per_window
'''

DESIGN = """# One policy, written {w}

*Written by `experiments/admission-cost/run.py` for study X13; see `../../DESIGN.md`.*

`requests` records the next request once every earlier request is judged. `transfer` admits it and
`refuse` records it with its cause, according to the policy. {how}
"""

HOW = {"A": "The criterion reads every admitted transfer and sums those to the recipient (cap 5,000).",
       "B": "Every admitted transfer carries the totals sent to every recipient after it; the criterion reads the "
            "latest transfer with `last` (cap 5,000).",
       "C": "The criterion reads the last 20 admitted transfers and admits at most 3 to the same recipient."}
NAMES = {"A": "over the full history", "B": "with an aggregate carried by the events", "C": "with a bounded window"}


def script(n):
    return [{"id": i + 1, "to": f"r{i % RECIPIENTS}", "amount": AMOUNT} for i in range(n)]


def write_system(root, writing, n, cap=CAP):
    d = Path(root)
    counts = ["n_requests", "n_transfer", "n_refuse"]
    judged = "n_transfer + n_refuse"
    spec = {"requests": ({"note": "[ω] the next request", "inputs": {"context": counts}, "returns": "json",
                          "body": {"result": f"next_request(SCRIPT, n_requests, {judged})"}},
                         {"note": "[τ] the next request, once every earlier one is judged",
                          "inputs": {"context": counts, "candidate": {"name": "w", "type": "json"}},
                          "body": {"x": f"next_request(SCRIPT, n_requests, {judged})", "result": "x is not None and w == x"}})}
    look = ["last_req"] + counts + {"A": ["transfers"], "B": ["last_t"], "C": ["recent"]}[writing]
    r = f"pending(last_req, n_requests, {judged})"
    if writing == "A":
        ok, transfer, cause = "full(r, transfers, CAP)", "{'id': r['id'], 'to': r['to'], 'amount': r['amount']}", "cap"
    elif writing == "B":
        ok, transfer, cause = ("carried(r, last_t) <= CAP",
                               "{'id': r['id'], 'to': r['to'], 'amount': r['amount'], "
                               "'totals': with_total(last_t, r['to'], carried(r, last_t))}", "cap")
    else:
        ok, transfer, cause = "windowed(r, recent, PER_WINDOW)", "{'id': r['id'], 'to': r['to'], 'amount': r['amount']}", "window"
    spec["transfer"] = ({"note": "[ω] the pending request as a transfer", "inputs": {"context": look}, "returns": "Transfer",
                         "body": {"r": r, "result": f"{transfer} if r is not None and {ok} else None"}},
                        {"note": "[τ] the policy over the record", "inputs": {"context": look, "candidate": {"name": "w", "type": "Transfer"}},
                         "body": {"r": r, "result": f"r is not None and {ok} and w == {transfer}"}})
    spec["refuse"] = ({"note": "[ω] the pending request, refused", "inputs": {"context": look}, "returns": "Refusal",
                       "body": {"r": r, "result": f"{{'id': r['id'], 'cause': '{cause}'}} if r is not None and not ({ok}) else None"}},
                      {"note": "[τ_comp] a refusal when the policy fails", "inputs": {"context": look, "candidate": {"name": "w", "type": "Refusal"}},
                       "body": {"r": r, "result": f"r is not None and not ({ok}) and w == {{'id': r['id'], 'cause': '{cause}'}}"}})
    for name, (o, c) in spec.items():
        (d / "abstractions" / name).mkdir(parents=True, exist_ok=True)
        (d / "abstractions" / name / "ontology.v1.json").write_text(json.dumps(o, indent=1), encoding="utf-8")
        (d / "abstractions" / name / "criterion.v1.json").write_text(json.dumps(c, indent=1), encoding="utf-8")
    (d / "lib.py").write_text(LIB, encoding="utf-8")
    (d / "DESIGN.md").write_text(DESIGN.format(w=NAMES[writing], how=HOW[writing]), encoding="utf-8")
    transfer_type = {"id": "integer", "to": "text", "amount": "integer"} | ({"totals": "json"} if writing == "B" else {})
    bindings = {"n_requests": {"from": "requests", "select": "count"}, "n_transfer": {"from": "transfer", "select": "count"},
                "n_refuse": {"from": "refuse", "select": "count"},
                "last_req": {"from": "requests", "select": "last", "type": "json", "default": None}}
    if writing == "A":
        bindings["transfers"] = {"from": "transfer", "select": "all", "type": "Transfer"}
    elif writing == "B":
        bindings["last_t"] = {"from": "transfer", "select": "last", "type": "json", "default": None}
    else:
        bindings["recent"] = {"from": "transfer", "select": "all", "type": "Transfer", "window": WINDOW}
    system = {"system": f"cost-{writing.lower()}-{n}", "title": f"X13 {writing}: one policy {NAMES[writing]}, {n} requests",
              "abstractions": ["requests", "transfer", "refuse"],
              "types": {"Transfer": {"record": transfer_type}, "Refusal": {"record": {"id": "integer", "cause": "text"}}},
              "constants": {"SCRIPT": script(n), "CAP": cap, "PER_WINDOW": PER_WINDOW}, "bindings": bindings,
              "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}]}
    (d / "system.json").write_text(json.dumps(system, indent=1) + "\n", encoding="utf-8")
    return d


def decisions(C):
    out = {}
    for e in C:
        c = e["coord"]
        if c["kind"] == "exec" and c["abstraction"] in ("transfer", "refuse"):
            out[e["payload"]["id"]] = c["abstraction"] == "transfer"
    return [out[i] for i in sorted(out)]


def expected(writing, n):
    if writing == "C":
        return [True] * n
    return [(i // RECIPIENTS) < CAP // AMOUNT for i in range(n)]


def slope(xs, ys):
    lx, ly = [math.log(x) for x in xs], [math.log(y) for y in ys]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def write_systems(root):
    return {f"{w.lower()}-250": write_system(Path(root) / f"{w.lower()}-250", w, 250) for w in WRITINGS}


def study(timed=True):
    det, timing, records = {}, {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        for w in WRITINGS:
            for n in SIZES:
                d = write_system(Path(tmp) / f"{w}-{n}", w, n)
                start = time.perf_counter()
                _, _, C = run_system(d)
                t = time.perf_counter() - start
                start = time.perf_counter()
                ok = verify(C) == []
                v = time.perf_counter() - start
                ds = decisions(C)
                det[f"{w}-{n}"] = {"events": len(C), "admitted": sum(ds), "as_expected": ds == expected(w, n), "replays": ok,
                                   "bytes_per_event": round(len(json.dumps(C)) / len(C), 1),
                                   "decisions_sha256": hashlib.sha256(json.dumps(ds).encode()).hexdigest()}
                timing[f"{w}-{n}"] = {"run_s": round(t, 4), "replay_s": round(v, 4)}
                if n == SIZES[0]:
                    records[f"{w}-{n}"] = C
    return det, timing, records


REPEATS, LARGE = 5, (4_000, 8_000)


def timed_run(d):
    start = time.perf_counter()
    _, _, C = run_system(d)
    t = time.perf_counter() - start
    start = time.perf_counter()
    ok = verify(C) == []
    return t, time.perf_counter() - start, C, ok


def post_hoc():
    """After the predictions were checked (Change 2), labelled as such: the median of 5 runs per size, for
    A, for A with a cap that is never reached (so that the list of transfers grows with n), for B and C,
    and for B and C also at 4,000 and 8,000 requests; the exponents and the marginal time per request."""
    out = {"repeats": REPEATS, "median_run_s": {}, "median_replay_s": {}, "exponents": {}, "marginal_ms_per_request": {}}
    plans = {"A": (SIZES, CAP), "A_open": (SIZES, 10 ** 9), "B": (SIZES + LARGE, CAP), "C": (SIZES + LARGE, CAP)}
    with tempfile.TemporaryDirectory() as tmp:
        for name, (sizes, cap) in plans.items():
            runs, replays_ = {}, {}
            for n in sizes:
                d = write_system(Path(tmp) / f"{name}-{n}", name[0], n, cap=cap)
                ts = sorted(timed_run(d)[:2] for _ in range(REPEATS))
                runs[str(n)] = round(sorted(x[0] for x in ts)[REPEATS // 2], 4)
                replays_[str(n)] = round(sorted(x[1] for x in ts)[REPEATS // 2], 4)
            out["median_run_s"][name], out["median_replay_s"][name] = runs, replays_
            out["exponents"][name] = {"run": round(slope(sizes, [runs[str(n)] for n in sizes]), 3),
                                      "replay": round(slope(sizes, [replays_[str(n)] for n in sizes]), 3)}
            out["marginal_ms_per_request"][name] = [round((runs[str(b)] - runs[str(a)]) / (b - a) * 1000, 3)
                                                    for a, b in zip(sizes, sizes[1:])]
    return out


def marginal(timing):
    """Seconds per added request between consecutive sizes, by writing."""
    return {w: [round((timing[f"{w}-{b}"]["run_s"] - timing[f"{w}-{a}"]["run_s"]) / (b - a) * 1000, 3)
                for a, b in zip(SIZES, SIZES[1:])] for w in WRITINGS}


def summarize(det, timing):
    ex = {}
    for w in WRITINGS:
        ex[w] = {"run": round(slope(SIZES, [timing[f"{w}-{n}"]["run_s"] for n in SIZES]), 3),
                 "replay": round(slope(SIZES, [timing[f"{w}-{n}"]["replay_s"] for n in SIZES]), 3)}
    return ex


def predictions(r):
    det, ex = r["deterministic"], r["exponents"]
    p = {}
    p["P1 A and B decide alike, C admits all, every record replays"] = all(
        det[f"{w}-{n}"]["as_expected"] and det[f"{w}-{n}"]["replays"] for w in WRITINGS for n in SIZES) and all(
        det[f"A-{n}"]["decisions_sha256"] == det[f"B-{n}"]["decisions_sha256"] for n in SIZES)
    p["P2 the exponent of T: A in [1.6, 2.4], B in [0.8, 1.3]"] = 1.6 <= ex["A"]["run"] <= 2.4 and 0.8 <= ex["B"]["run"] <= 1.3
    p["P3 the exponent of T for C lies strictly between B and A"] = ex["B"]["run"] < ex["C"]["run"] < ex["A"]["run"]
    p["P4 the exponent of V: A in [1.6, 2.4], B in [0.8, 1.3]"] = 1.6 <= ex["A"]["replay"] <= 2.4 and 0.8 <= ex["B"]["replay"] <= 1.3
    sizes = {w: [det[f"{w}-{n}"]["bytes_per_event"] for n in SIZES] for w in WRITINGS}
    p["P5 the bytes per event vary by less than 25 %; B's are larger than A's"] = all(
        max(v) < 1.25 * min(v) for v in sizes.values()) and all(b > a for a, b in zip(sizes["A"], sizes["B"]))
    return p


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--write", metavar="DIR")
    args = ap.parse_args()
    if args.write:
        for d in write_systems(args.write).values():
            print(d)
        return 0
    det, timing, records = study()
    if args.check:
        stored = json.loads((RESULTS / "results.json").read_text(encoding="utf-8"))
        same = (json.dumps(det, sort_keys=True) == json.dumps(stored["deterministic"], sort_keys=True)
                and stored["predictions"] == predictions(stored)
                and dump_records(records) == gzip.open(RESULTS / "records.json.gz", "rt", encoding="utf-8").read())
        print("results agree" if same else "RESULTS DIFFER")
        print("exponents on this machine:", summarize(det, timing))
        return 0 if same else 1
    r = {"deterministic": det, "timing": timing, "exponents": summarize(det, timing),
         "machine_note": "times measured once per size on the machine that wrote these results"}
    r["predictions"] = predictions(r)
    r["post_hoc"] = post_hoc()
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "results.json").write_text(json.dumps(r, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    with gzip.GzipFile(RESULTS / "records.json.gz", "wb", mtime=0) as g:
        g.write(dump_records(records).encode("utf-8"))
    for w in WRITINGS:
        print(w, [(n, timing[f"{w}-{n}"]["run_s"], timing[f"{w}-{n}"]["replay_s"], det[f"{w}-{n}"]["admitted"]) for n in SIZES])
    print("exponents", r["exponents"])
    print("post hoc", r["post_hoc"])
    for k, v in r["predictions"].items():
        print(f"  {k:70} {'holds' if v else 'FAILS'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
