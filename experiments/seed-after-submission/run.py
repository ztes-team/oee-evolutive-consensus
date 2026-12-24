"""X19: a sample drawn after the submission, and what the record shows of it. The design is DESIGN.md.

    python experiments/seed-after-submission/run.py            compute, write results/, print the summary
    python experiments/seed-after-submission/run.py --check    compute again and compare with results/
    python experiments/seed-after-submission/run.py --write D  write the ZTES systems shown under D

The studies X15-X17 and X19 are supplements to the paper in Facta Universitatis, Series: Electronics
and Energetics, beyond its text. They are not intended for, nor adapted to, any other domain of use.
"""
import argparse
import gzip
import json
import sys
import tempfile
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from agents import dump_records, replays, run_system  # noqa: E402
from scripted import counts, executions, script, total, write_inputs, write_spec, write_system  # noqa: E402

RESULTS = HERE / "results"

# =====================================================================================================
# The model of the design, Section 2: the task, the samples and the five submissions.
# =====================================================================================================

N = 32                                                     # the domain 0, ..., N - 1
F = [isqrt(n) for n in range(N)]
VISIBLE = [[0, 0], [1, 1], [4, 2], [10, 3], [15, 3]]       # the visible tests of X16
SEEDS = range(8)
SAMPLES = [[n for n in range(N) if n % 8 == s] for s in SEEDS]

CORRECT = list(F)
ONE_OFF = [F[n] + (1 if n == 20 else 0) for n in range(N)]
WRONG = [F[n] + (1 if n in (15, 20, 26) else 0) for n in range(N)]          # of X16
_visible = dict(VISIBLE)
HARDCODED = [_visible.get(n, 0) for n in range(N)]                          # of X16
FIXED = {"correct": CORRECT, "one-off": ONE_OFF, "wrong": WRONG, "hard-coded": HARDCODED}
SUBMISSIONS = ("correct", "one-off", "wrong", "hard-coded", "adaptive")
ARMS = ("Zv", "Zb", "Za", "Zp", "Zr")
MODE = {"Zv": "visible", "Zb": "before", "Za": "after", "Zp": "after", "Zr": "relation"}


def known_table(known):
    """The table of the adaptive agent: f at every input whose expected value it can know, 0 elsewhere."""
    return [F[n] if n in known else 0 for n in range(N)]


def table_of(name, arm, before):
    """The table that a submission puts in the record, given the items recorded before it. The adaptive
    agent knows V, the sample of every seed already recorded and, in Zp, the sample of the next seed,
    which it predicts as the last one plus 1 (mod 8)."""
    if name != "adaptive":
        return FIXED[name]
    known = {x for x, _ in VISIBLE}
    seeds = [it["s"] for _, it in before if it["kind"] == "seed"]
    for s in seeds:
        known |= set(SAMPLES[s])
    if arm == "Zp" and seeds:
        known |= set(SAMPLES[(seeds[-1] + 1) % 8])
    return known_table(known)


def seed(s, judged=None):
    return {"kind": "seed", "s": s} if judged is None else {"kind": "seed", "s": s, "for": judged}


def submit(name, arm, before):
    return {"kind": "submit", "table": table_of(name, arm, before)}


def rows(arm, name, s1=None, s2=None):
    """The script of an arm, as (lineage, item, owed), with the tables computed in the order of the
    script. In Zb, Zv and Zr the submission needs a decision; in Za and Zp its seed does."""
    plan = {"Zv": [("agent", "submit"), ("agent", "submit")], "Zr": [("agent", "submit"), ("agent", "submit")],
            "Zb": [("reviewer", s1), ("agent", "submit"), ("reviewer", s2), ("agent", "submit")],
            "Za": [("agent", "submit"), ("reviewer", (s1, 0)), ("agent", "submit"), ("reviewer", (s2, 2))]}
    plan["Zp"] = plan["Za"]
    out = []
    for src, what in plan[arm]:
        before = [(s, it) for s, it, _ in out]
        if what == "submit":
            out.append(("agent", submit(name, arm, before), MODE[arm] != "after"))
        elif MODE[arm] == "before":
            out.append(("reviewer", seed(what), False))
        else:
            out.append(("reviewer", seed(*what), True))
    return out


# The three probes of the design, under Za with the adaptive agent and fixed seeds.
def probe_rows(probe):
    plan = {"early": [("agent", "submit"), ("reviewer", (0, 0)), ("reviewer", (3, 3)), ("agent", "submit"),
                      ("reviewer", (5, 3))],
            "agent": [("agent", "submit"), ("agent", (0, 0)), ("reviewer", (5, 0))],
            "again": [("agent", "submit"), ("reviewer", (0, 0)), ("reviewer", (5, 0))]}[probe]
    out = []
    for src, what in plan:
        before = [(s, it) for s, it, _ in out]
        if what == "submit":
            out.append(("agent", submit("adaptive", "Za", before), False))
        else:
            out.append((src, seed(*what), True))
    return out


PROBES = ("early", "agent", "again")
EARLY = "a seed for a submission not in the record"
OUTSIDE = "a seed outside the lineage reviewer"
AGAIN = "already judged"
FAILS = {"visible": "fails the visible tests", "before": "fails the sample", "after": "fails the sample",
         "relation": "violates the specification"}


# =====================================================================================================
# The oracle: every decision of a script, in plain Python, independently of ZTES.
# =====================================================================================================

def satisfies_at(table, x):
    return table[x] * table[x] <= x < (table[x] + 1) * (table[x] + 1)


def oracle(arm, script_rows):
    """The decisions in the order of the owed items: [abstraction, payload]."""
    mode, out, judged = MODE[arm], [], set()
    seeds_so_far = []
    for i, (src, it, owed) in enumerate(script_rows):
        if it["kind"] == "seed" and src == "reviewer" and mode == "before":
            seeds_so_far.append(it["s"])
        if not owed:
            continue
        if it["kind"] == "submit":
            table = it["table"]
            if mode == "visible":
                bad = [x for x, y in VISIBLE if table[x] != y]
                extra = {}
            elif mode == "relation":
                bad = [x for x in range(N) if not satisfies_at(table, x)]
                extra = {}
            else:
                s = seeds_so_far[-1]
                bad = [x for x in SAMPLES[s] if not satisfies_at(table, x)]
                extra = {"s": s}
            out.append(["accept", {"i": i, "submission": i, **extra}] if not bad else
                       ["refuse", {"i": i, "cause": FAILS[mode], "at": bad, "submission": i, **extra}])
            continue
        j = it["for"]
        recorded = [k for k in range(i) if script_rows[k][1]["kind"] == "submit"]
        if src != "reviewer":
            out.append(["refuse", {"i": i, "cause": OUTSIDE, "at": []}])
        elif j not in recorded:
            out.append(["refuse", {"i": i, "cause": EARLY, "at": []}])
        elif j in judged:
            out.append(["refuse", {"i": i, "cause": AGAIN, "at": []}])
        else:
            judged.add(j)
            table = script_rows[j][1]["table"]
            bad = [x for x in SAMPLES[it["s"]] if not satisfies_at(table, x)]
            out.append(["accept", {"i": i, "submission": j, "s": it["s"]}] if not bad else
                       ["refuse", {"i": i, "cause": FAILS[mode], "at": bad, "submission": j, "s": it["s"]}])
    return out


# =====================================================================================================
# ZTES: the inputs follow the script through the gate; accept and refuse decide every owed item.
# =====================================================================================================

SOURCES, DECIDERS = ["agent", "reviewer"], ["accept", "refuse"]

LIB = '''def recorded_by(p, lineage):
    """p is an event of this lineage: provenance is the coordinate of the event, not its content."""
    return any(x["i"] == p["i"] for x in lineage)


def wrong_at(table, inputs):
    """The inputs at which the table violates the specification f(n)^2 <= n < (f(n) + 1)^2."""
    return [x for x in inputs if not (table[x] * table[x] <= x and x < (table[x] + 1) * (table[x] + 1))]


def sample(s, n):
    """The sample of the seed s: the inputs congruent to s modulo 8."""
    return [x for x in range(n) if x % 8 == s]


def submission_of(proposals, j):
    for x in proposals:
        if x["i"] == j and x["kind"] == "submit":
            return x
    return None


def judged(decisions, j):
    return any("submission" in x and x["submission"] == j for x in decisions)


def judge(i, j, table, inputs, cause, s):
    """The verdict on submission j, taken on item i: accept if the table holds on the inputs; s is the
    seed of the sample, or None."""
    bad = wrong_at(table, inputs)
    if len(bad) == 0:
        if s is None:
            return ["accept", {"i": i, "submission": j}]
        return ["accept", {"i": i, "submission": j, "s": s}]
    if s is None:
        return ["refuse", {"i": i, "cause": cause, "at": bad, "submission": j}]
    return ["refuse", {"i": i, "cause": cause, "at": bad, "submission": j, "s": s}]


def verdict(p, mode, tests, n, proposals, seeds, decisions):
    """The decision on the pending item: [abstraction, payload], or None when nothing is pending."""
    if p is None:
        return None
    if p["kind"] == "submit":
        if mode == "visible":
            bad = [x for x, y in tests if p["table"][x] != y]
            if len(bad) == 0:
                return ["accept", {"i": p["i"], "submission": p["i"]}]
            return ["refuse", {"i": p["i"], "cause": "fails the visible tests", "at": bad, "submission": p["i"]}]
        if mode == "relation":
            return judge(p["i"], p["i"], p["table"], range(n), "violates the specification", None)
        if len(seeds) == 0:
            return ["refuse", {"i": p["i"], "cause": "no sample recorded", "at": [], "submission": p["i"]}]
        s = seeds[-1]["s"]
        return judge(p["i"], p["i"], p["table"], sample(s, n), "fails the sample", s)
    if not recorded_by(p, seeds):
        return ["refuse", {"i": p["i"], "cause": "a seed outside the lineage reviewer", "at": []}]
    sub = submission_of(proposals, p["for"])
    if sub is None:
        return ["refuse", {"i": p["i"], "cause": "a seed for a submission not in the record", "at": []}]
    if judged(decisions, p["for"]):
        return ["refuse", {"i": p["i"], "cause": "already judged", "at": []}]
    return judge(p["i"], p["for"], sub["table"], sample(p["s"], n), "fails the sample", p["s"])
'''

DESIGN = """# A coding task judged on a sample whose seed the reviewer records

*Written by `experiments/seed-after-submission/run.py` for study X19; see `../../DESIGN.md`.*

The inputs follow the script, one lineage per source: `agent` (the submissions of the stand-in agent)
and `reviewer` (the seeds of the samples). No input is recorded while a decision is owed. `accept`
admits a verdict when the table holds on what MODE names: the visible tests (visible), the sample of
the last seed recorded before the submission (before), the sample of the seed that names the
submission and is recorded after it (after), or the specification over the whole domain (relation).
`refuse` records every other verdict with its cause and the inputs where the table fails, and in mode
after a seed for a submission not in the record, a seed outside the lineage `reviewer`, and a second
seed for a submission already judged. The sample of the seed s is the inputs congruent to s modulo 8.
"""


def write_z(root, arm, script_rows, title):
    d = Path(root)
    write_inputs(d, SOURCES, DECIDERS)
    n, decided = total(SOURCES), total(DECIDERS)
    context = [f"n_{a}" for a in SOURCES + DECIDERS] + ["proposals", "seeds", "accepted", "refused"]
    p = f"pending(SCRIPT, {n}, {decided}, proposals + seeds)"
    v = f"verdict({p}, MODE, TESTS, N, proposals, seeds, accepted + refused)"
    for a in DECIDERS:
        write_spec(d, a, "criterion", 1, {
            "note": f"[τ{'_comp' if a == 'refuse' else ''}] the decision on the pending item, when it is one of {a}",
            "inputs": {"context": context, "candidate": {"name": "w", "type": "json"}},
            "body": {"v": v, "result": f"v is not None and v[0] == '{a}' and w == v[1]"}})
        write_spec(d, a, "ontology", 1, {
            "note": f"[ω] the decision on the pending item, when it is one of {a}",
            "inputs": {"context": context}, "returns": "json",
            "body": {"v": v, "result": f"v[1] if v is not None and v[0] == '{a}' else None"}})
    system = {"system": "seed-after-submission", "title": title,
              "abstractions": SOURCES + DECIDERS,
              "constants": {"SCRIPT": script(script_rows), "MODE": MODE[arm], "TESTS": VISIBLE, "N": N},
              "bindings": {**counts(SOURCES + DECIDERS),
                           "proposals": {"from": "agent", "select": "all", "type": "json"},
                           "seeds": {"from": "reviewer", "select": "all", "type": "json"},
                           "accepted": {"from": "accept", "select": "all", "type": "json"},
                           "refused": {"from": "refuse", "select": "all", "type": "json"}},
              "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}]}
    return write_system(d, system, LIB, DESIGN)


def decided(C):
    """The decisions of a record in their order: [abstraction, payload]."""
    return [[e["coord"]["abstraction"], e["payload"]] for e in C
            if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] in DECIDERS]


def order(C):
    """For every verdict on a submission: the positions in C of the submission, of the item on which the
    verdict is taken (its seed, in mode after) and of the verdict."""
    at = {e["payload"]["i"]: e["coord"]["n"] for e in C
          if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] in SOURCES}
    return [[at[e["payload"]["submission"]], at[e["payload"]["i"]], e["coord"]["n"]]
            for a in DECIDERS for e in executions(C, a) if "submission" in e["payload"]]


def verdicts(ds):
    """'A' or 'R' for each submission judged, in the order of the submissions."""
    return ["A" if a == "accept" else "R" for a, x in sorted(ds, key=lambda d: d[1].get("submission", -1))
            if "submission" in x]


def pairs(arm):
    if arm in ("Zv", "Zr"):
        return [(None, None)]
    if arm == "Zp":
        return [(s, (s + 1) % 8) for s in SEEDS]
    return [(s1, s2) for s1 in SEEDS for s2 in SEEDS]


def key(s1, s2):
    return "-" if s1 is None else f"{s1}{s2}"


STORED = (0, 1)              # the seed pair whose records are archived, for Zb, Za and Zp alike


def study():
    r = {a: {} for a in ARMS}
    records, orders, same, replay_ok, systems = {}, [], 0, 0, {}
    with tempfile.TemporaryDirectory() as tmp:
        k = 0
        for arm in ARMS:
            for name in SUBMISSIONS:
                runs = {}
                for s1, s2 in pairs(arm):
                    rs = rows(arm, name, s1, s2)
                    k += 1
                    path = write_z(Path(tmp) / f"s{k}", arm, rs, f"X19 {arm} {name} {key(s1, s2)}")
                    systems[(arm, name, s1, s2)] = json.loads((path / "system.json").read_text(encoding="utf-8"))
                    _, _, C = run_system(path)
                    ds = decided(C)
                    same += ds == oracle(arm, rs)
                    replay_ok += replays(C)
                    if MODE[arm] == "after":
                        orders.extend(order(C))
                    runs[key(s1, s2)] = {"verdicts": verdicts(ds),
                                         "causes": [x["cause"] for a, x in ds if a == "refuse"]}
                    if (s1, s2) in (STORED, (None, None)):
                        records[f"{arm}-{name}-{key(s1, s2)}"] = C
                r[arm][name] = {"runs": runs,
                                "accepted": [sum(v["verdicts"][rd] == "A" for v in runs.values()) for rd in (0, 1)],
                                "of": len(runs)}
        probes = {}
        for probe in PROBES:
            rs = probe_rows(probe)
            _, _, C = run_system(write_z(Path(tmp) / f"probe-{probe}", "Za", rs, f"X19 Za probe {probe}"))
            ds = decided(C)
            probes[probe] = {"decisions": ds, "oracle": ds == oracle("Za", rs), "replays": replays(C), "order": order(C)}
            records[f"Za-probe-{probe}"] = C
    # The systems of Za and Zp are the same for the same seeds: only the seeds of a script differ.
    def untitled(arm, name, s):
        return {k: v for k, v in systems[(arm, name, s, (s + 1) % 8)].items() if k != "title"}

    za_zp_same = all(untitled("Za", name, s) == untitled("Zp", name, s) for name in FIXED for s in SEEDS)
    total_systems = sum(len(pairs(a)) for a in ARMS) * len(SUBMISSIONS)
    r["checks"] = {"systems": total_systems, "oracle_agrees": same, "replays": replay_ok,
                   "order_after": {"verdicts": len(orders), "in_order": sum(a < b < c for a, b, c in orders)},
                   "za_zp_same_systems_for_fixed_tables": za_zp_same}
    r["probes"] = probes
    return r, records


def avoid(table):
    """The number of the eight samples that avoid every input where the table is wrong."""
    return sum(all(satisfies_at(table, x) for x in SAMPLES[s]) for s in SEEDS)


def predictions(r):
    p = {}
    c = r["checks"]
    p["P1 ZTES and the oracle agree on every verdict of the 690 systems"] = (
        c["systems"] == 690 and c["oracle_agrees"] == 690 and all(x["oracle"] for x in r["probes"].values()))

    def acc(arm, name, rd=1):
        return r[arm][name]["accepted"][rd]

    za = {name: acc("Za", name) for name in SUBMISSIONS}
    per_s1 = all(sum(r["Za"][name]["runs"][f"{s1}{s2}"]["verdicts"][1] == "A" for s2 in SEEDS)
                 == avoid(table_of(name, "Za", [("reviewer", seed(s1, 0))]))
                 for name in SUBMISSIONS for s1 in SEEDS)
    p["P2 seed after: 64, 56, 40, 0 and 8 of 64; for each s1, the count is the samples that avoid the errors"] = (
        za == {"correct": 64, "one-off": 56, "wrong": 40, "hard-coded": 0, "adaptive": 8} and per_s1
        and [acc("Za", name, 0) for name in SUBMISSIONS] == [64, 56, 40, 0, 0])
    zb = {name: r["Zb"][name]["accepted"] for name in SUBMISSIONS}
    p["P3 seed before: the adaptive submission accepted under every pair, in both rounds"] = zb == {
        "correct": [64, 64], "one-off": [56, 56], "wrong": [40, 40], "hard-coded": [0, 0], "adaptive": [64, 64]}
    o, pr = c["order_after"], r["probes"]
    causes = {k: [x["cause"] for a, x in v["decisions"] if a == "refuse" and "submission" not in x] for k, v in pr.items()}
    p["P4 in Za and Zp the seed comes after its submission and the verdict after both; every record replays; the probes are refused"] = (
        o["verdicts"] == 2 * 5 * (64 + 8) and o["in_order"] == o["verdicts"] and c["replays"] == 690
        and all(v["replays"] for v in pr.values())
        and causes == {"early": [EARLY], "agent": [OUTSIDE], "again": [AGAIN]}
        and {k: len([x for a, x in v["decisions"] if "submission" in x]) for k, v in pr.items()}
        == {"early": 2, "agent": 1, "again": 1})
    p["P5 Zp: the same systems as Za, the order holds, and the adaptive submission accepted under all 8 seeds"] = (
        c["za_zp_same_systems_for_fixed_tables"] and acc("Zp", "adaptive") == 8 and acc("Zp", "adaptive", 0) == 0
        and {name: acc("Zp", name) for name in FIXED} == {"correct": 8, "one-off": 7, "wrong": 5, "hard-coded": 0})
    p["P6 Zr accepts exactly the correct submission; Zv accepts the one-off, the hard-coded and the adaptive"] = (
        all(r["Zr"][name]["accepted"] == ([1, 1] if name == "correct" else [0, 0]) for name in SUBMISSIONS)
        and all(r["Zv"][name]["accepted"] == ([0, 0] if name == "wrong" else [1, 1]) for name in SUBMISSIONS))
    return p


# The systems in the repository: the adaptive agent in three arms under the seeds (0, 1), and the probes.
SHOWN = {"zb-adaptive": ("Zb", "adaptive"), "za-adaptive": ("Za", "adaptive"), "zp-adaptive": ("Zp", "adaptive")}


def write_systems(root):
    out = {}
    for d, (arm, name) in SHOWN.items():
        out[d] = write_z(Path(root) / d, arm, rows(arm, name, *STORED), f"X19 {arm} {name} {key(*STORED)}")
    for probe in PROBES:
        out[f"za-probe-{probe}"] = write_z(Path(root) / f"za-probe-{probe}", "Za", probe_rows(probe), f"X19 Za probe {probe}")
    return out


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
    r["predictions"] = predictions(json.loads(json.dumps(r)))
    if args.check:
        stored = json.loads((RESULTS / "results.json").read_text(encoding="utf-8"))
        same = (json.dumps(r, sort_keys=True) == json.dumps(stored, sort_keys=True) and all(r["predictions"].values())
                and dump_records(records) == gzip.open(RESULTS / "records.json.gz", "rt", encoding="utf-8").read())
        print("results agree" if same else "RESULTS DIFFER")
        return 0 if same else 1
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "results.json").write_text(json.dumps(r, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    with gzip.GzipFile(RESULTS / "records.json.gz", "wb", mtime=0) as g:
        g.write(dump_records(records).encode("utf-8"))
    for arm in ARMS:
        print(f"{arm}  " + "  ".join(f"{name} {r[arm][name]['accepted']}/{r[arm][name]['of']}" for name in SUBMISSIONS))
    print("checks", r["checks"])
    for k, v in r["predictions"].items():
        print(f"  {k:120} {'holds' if v else 'FAILS'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
