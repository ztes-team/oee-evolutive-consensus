"""X7: fixed points and fair orders (Corollary 1). The design, with its predictions, is DESIGN.md.

    python experiments/fixed-points/run.py            compute, write results/, print the summary
    python experiments/fixed-points/run.py --check    compute again and compare with results/
    python experiments/fixed-points/run.py --write D  write the systems K and M (agents in the order a, b, c)
"""
import argparse
import gzip
import json
import sys
import tempfile
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from agents import CAP, decisions, dump_records, replays, run_system, write_agents  # noqa: E402
from ztes.substrate.store import read  # noqa: E402

RESULTS = HERE / "results"
AGENTS = {"a": 12_000, "b": 9_000, "c": 8_000}
WORKER_RUNS = 20


def admitted_set(C):
    return sorted(d["agent"] for d in decisions(C) if d["admitted"])


def total(C):
    return sum(d["amount"] for d in decisions(C) if d["admitted"])


def tau(mode, admitted, amount):
    return mode == "M" or sum(AGENTS[x] for x in admitted) + amount <= CAP


def set_operator(mode):
    """F(C) = C ∪ {e : tau(C, e)} from the record with the verification only; every candidate against the
    same C."""
    C = frozenset()
    while True:
        F = C | {a for a in AGENTS if a not in C and tau(mode, C, AGENTS[a])}
        if F == C:
            return sorted(C)
        C = F


def study():
    out, records = {"agenda": {}, "workers": {}, "set_operator": {}}, {}
    with tempfile.TemporaryDirectory() as tmp:
        for mode in ("K", "M"):
            runs = []
            for order in permutations(AGENTS):
                d = write_agents(Path(tmp) / f"{mode}-{''.join(order)}", [(a, AGENTS[a]) for a in order], mode,
                                 f"X7 {mode}: agents in the order {', '.join(order)}")
                system, store, C = run_system(d)
                # one more phase 3 on the final record: a fixed point admits nothing
                system.run(store, log=lambda *_: None, plan=[{"phase": 3}])
                again = len(list(read(store)))
                key = f"{mode}-{''.join(order)}"
                records[key] = C
                runs.append({"order": list(order), "decided": [x["agent"] for x in decisions(C)],
                             "admitted": admitted_set(C), "total": total(C), "replays": replays(C),
                             "events": len(C), "events_after_one_more_phase_3": again})
            out["agenda"][mode] = runs
            out["set_operator"][mode] = {"admitted": set_operator(mode),
                                         "total": sum(AGENTS[a] for a in set_operator(mode))}
        d = write_agents(Path(tmp) / "K-workers", [(a, AGENTS[a]) for a in AGENTS], "K", "X7 K by workers")
        w = []
        for _ in range(WORKER_RUNS):
            _, _, C = run_system(d, workers=True)
            w.append({"decided": [x["agent"] for x in decisions(C)], "admitted": admitted_set(C),
                      "total": total(C), "replays": replays(C)})
        out["workers"]["K"] = w
    return out, records


def predictions(r):
    K, M = r["agenda"]["K"], r["agenda"]["M"]
    p = {}
    sets = {}
    for x in K:
        sets.setdefault(tuple(x["admitted"]), []).append(x)
    p["P1 two ends, three orders each"] = sorted(sets) == [("a", "c"), ("b", "c")] and all(len(v) == 3 for v in sets.values())
    p["P1 the end follows the order of a and b"] = all(
        x["admitted"] == (["a", "c"] if x["decided"].index("a") < x["decided"].index("b") else ["b", "c"]) for x in K)
    p["P1 within the cap, replays"] = all(x["total"] <= CAP and x["replays"] for x in K)
    p["P1 every order of system.json is the order of judgment"] = all(x["decided"] == x["order"] for x in K + M)
    p["P2 one outcome, six records"] = (all(x["admitted"] == ["a", "b", "c"] and x["replays"] for x in M)
                                        and len({tuple(x["decided"]) for x in M}) == 6)
    p["P3 every end is a fixed point"] = all(x["events_after_one_more_phase_3"] == x["events"] for x in K + M)
    so = r["set_operator"]
    p["P4 set operator"] = (so["K"] == {"admitted": ["a", "b", "c"], "total": 29_000}
                            and so["M"]["admitted"] == ["a", "b", "c"])
    p["P5 workers end in one of the two sets"] = all(
        x["admitted"] in (["a", "c"], ["b", "c"]) and x["total"] <= CAP and x["replays"] for x in r["workers"]["K"])
    return p


def write_systems(root):
    """The systems of the study in the order a, b, c; the study runs them in all six orders."""
    root = Path(root)
    return {f"{mode}-abc": write_agents(root / f"{mode}-abc", [(a, AGENTS[a]) for a in AGENTS], mode,
                                        f"X7 {mode}: agents in the order a, b, c") for mode in ("K", "M")}


def deterministic(r):
    """What --check compares: everything except the outcomes of the workers, which depend on a race."""
    return {k: v for k, v in r.items() if k not in ("workers", "worker_frequencies")}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--write", metavar="DIR")
    args = ap.parse_args()
    if args.write:
        for d in write_systems(args.write).values():
            print(d)
        return 0
    r, records = study()
    r["predictions"] = predictions(r)
    r["worker_frequencies"] = {",".join(k): v for k, v in sorted(
        {tuple(x["admitted"]): sum(1 for y in r["workers"]["K"] if y["admitted"] == x["admitted"])
         for x in r["workers"]["K"]}.items())}
    if args.check:
        stored = json.loads((RESULTS / "results.json").read_text(encoding="utf-8"))
        same = (json.dumps(deterministic(r), sort_keys=True) == json.dumps(deterministic(stored), sort_keys=True)
                and all(r["predictions"].values())
                and dump_records(records) == gzip.open(RESULTS / "records.json.gz", "rt", encoding="utf-8").read())
        print("results agree" if same else "RESULTS DIFFER")
        return 0 if same else 1
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "results.json").write_text(json.dumps(r, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    with gzip.GzipFile(RESULTS / "records.json.gz", "wb", mtime=0) as g:
        g.write(dump_records(records).encode("utf-8"))
    for mode in ("K", "M"):
        print(mode, [("".join(x["order"]), "".join(x["admitted"]), x["total"]) for x in r["agenda"][mode]])
    print("set operator", r["set_operator"])
    print("workers (K):", r["worker_frequencies"])
    for k, v in r["predictions"].items():
        print(f"  {k:55} {'holds' if v else 'FAILS'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
