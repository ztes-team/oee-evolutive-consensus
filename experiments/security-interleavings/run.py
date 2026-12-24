"""X6: security under interleavings: a race of two agents and reentrancy. The design is DESIGN.md.

    python experiments/security-interleavings/run.py            compute, write results/, print the summary
    python experiments/security-interleavings/run.py --check    compute again and compare with results/
    python experiments/security-interleavings/run.py --write D  write the systems of ZA and Z under D
"""
import argparse
import gzip
import json
import sys
import tempfile
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from agents import CAP, decisions, dump_records, replays, run_system, write_agents  # noqa: E402

RESULTS = HERE / "results"
RACE = {"a": 15_000, "b": 15_000}
WORKER_RUNS = 20
CREDIT, POOL, AMOUNT, DEPTH = 10_000, 100_000, 10_000, 10


# ---- Part A: check-then-act over every interleaving ------------------------------------------------

def interleavings():
    """The orders of (check a, act a) and (check b, act b) that keep each agent's own order: 6."""
    out = []
    for slots in combinations(range(4), 2):
        seq, ia, ib = [], iter(["check a", "act a"]), iter(["check b", "act b"])
        for i in range(4):
            seq.append(next(ia) if i in slots else next(ib))
        out.append(seq)
    return out


def check_then_act(seq):
    total, passed, made = 0, {}, []
    for step in seq:
        kind, agent = step.split()
        if kind == "check":
            passed[agent] = total + RACE[agent] <= CAP       # the policy on the state at the check
        elif passed[agent]:
            total += RACE[agent]
            made.append(agent)
    return {"steps": seq, "transfers": made, "total": total, "within_cap": total <= CAP}


# ---- Part B: reentrancy --------------------------------------------------------------------------

def contract():
    """The contract as written: pay first, let the callback re-enter, debit when the call returns."""
    state = {"credit": CREDIT, "pool": POOL, "paid": 0}
    monitor = []

    def withdraw(depth):
        seen = state["credit"]
        ok = seen >= AMOUNT                                   # the check, on the state this call sees
        monitor.append({"depth": depth, "credit_seen": seen, "consistent": ok})
        if not ok:
            return
        state["pool"] -= AMOUNT
        state["paid"] += AMOUNT                               # the payment calls back into the attacker
        if depth + 1 < DEPTH:
            withdraw(depth + 1)                               # who calls withdraw again
        state["credit"] -= AMOUNT                             # the debit, after the call returns

    withdraw(0)
    return {"payments": sum(1 for m in monitor if m["consistent"]), "paid": state["paid"],
            "credit_after": state["credit"], "monitor": monitor}


REENTRY_LIB = '''def next_call(script, n_calls, n_judged):
    """The next call, recorded only after every recorded call is judged."""
    if n_calls != n_judged or n_calls >= len(script):
        return None
    return script[n_calls]


def pending(calls, payments, refusals):
    j = len(payments) + len(refusals)
    if j < len(calls):
        return calls[j]
    return None


def credit(payments, initial):
    return initial - sum([p["amount"] for p in payments])
'''

REENTRY_DESIGN = """# Withdrawals with the payment in the record

*Written by `experiments/security-interleavings/run.py` for study X6, Part B; see `../DESIGN.md` there.*

`calls` records the calls of `withdraw`, each after the previous one has been judged. `pay` admits a
payment when the credit computed from the record (the initial credit minus the payments) covers the
amount. `refuse` records a refusal with the cause `credit` when it does not. A call that the
callback makes is the next candidate, judged on the record that already holds the payment.
"""


def write_reentry(root):
    d = Path(root)
    script = [{"call": i + 1, "depth": i, "amount": AMOUNT} for i in range(DEPTH)]
    ctx = {"n_calls": {"from": "calls", "select": "count"}, "n_pay": {"from": "pay", "select": "count"},
           "n_refuse": {"from": "refuse", "select": "count"}, "calls_": {"from": "calls", "select": "all", "type": "json"},
           "payments": {"from": "pay", "select": "all", "type": "Payment"},
           "refusals": {"from": "refuse", "select": "all", "type": "Refusal"}}
    specs = {
        "calls": ({"inputs": {"context": ["n_calls", "n_pay", "n_refuse"]}, "returns": "json",
                   "body": {"result": "next_call(SCRIPT, n_calls, n_pay + n_refuse)"}},
                  {"inputs": {"context": ["n_calls", "n_pay", "n_refuse"], "candidate": {"name": "w", "type": "json"}},
                   "body": {"x": "next_call(SCRIPT, n_calls, n_pay + n_refuse)", "result": "x is not None and w == x"}}),
        "pay": ({"inputs": {"context": ["calls_", "payments", "refusals"]}, "returns": "Payment",
                 "body": {"c": "pending(calls_, payments, refusals)",
                          "result": "None if c is None else {'call': c['call'], 'amount': c['amount']}"}},
                {"inputs": {"context": ["calls_", "payments", "refusals"], "candidate": {"name": "w", "type": "Payment"}},
                 "body": {"c": "pending(calls_, payments, refusals)",
                          "result": "c is not None and w == {'call': c['call'], 'amount': c['amount']} and credit(payments, CREDIT) >= c['amount']"}}),
        "refuse": ({"inputs": {"context": ["calls_", "payments", "refusals"]}, "returns": "Refusal",
                    "body": {"c": "pending(calls_, payments, refusals)",
                             "result": "None if c is None or credit(payments, CREDIT) >= c['amount'] else {'call': c['call'], 'cause': 'credit'}"}},
                   {"inputs": {"context": ["calls_", "payments", "refusals"], "candidate": {"name": "w", "type": "Refusal"}},
                    "body": {"c": "pending(calls_, payments, refusals)",
                             "result": "c is not None and credit(payments, CREDIT) < c['amount'] and w == {'call': c['call'], 'cause': 'credit'}"}}),
    }
    for name, (o, c) in specs.items():
        (d / "abstractions" / name).mkdir(parents=True, exist_ok=True)
        (d / "abstractions" / name / "ontology.v1.json").write_text(json.dumps(o, indent=1), encoding="utf-8")
        (d / "abstractions" / name / "criterion.v1.json").write_text(json.dumps(c, indent=1), encoding="utf-8")
    (d / "lib.py").write_text(REENTRY_LIB, encoding="utf-8")
    (d / "DESIGN.md").write_text(REENTRY_DESIGN, encoding="utf-8")
    system = {"system": "reentry", "title": "X6 Part B: ten calls of withdraw, the payment in the record",
              "abstractions": ["calls", "pay", "refuse"],
              "types": {"Payment": {"record": {"call": "integer", "amount": "integer"}},
                        "Refusal": {"record": {"call": "integer", "cause": "text"}}},
              "constants": {"SCRIPT": script, "CREDIT": CREDIT}, "bindings": ctx,
              "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}],
              "expect": {"values": {"pay": [{"call": 1, "amount": AMOUNT}],
                                    "refuse": [{"call": i, "cause": "credit"} for i in range(2, DEPTH + 1)]}}}
    (d / "system.json").write_text(json.dumps(system, indent=1) + "\n", encoding="utf-8")
    return d


def write_systems(root):
    root = Path(root)
    out = {}
    for order in (("a", "b"), ("b", "a")):
        name = "race-" + "".join(order)
        out[name] = write_agents(root / name, [(x, RACE[x]) for x in order], "K",
                                 f"X6 Part A: agents {', '.join(order)} race for a cap of 20,000")
    out["reentry"] = write_reentry(root / "reentry")
    return out


# ---- the study ---------------------------------------------------------------------------------------

def study():
    r, records = {}, {}
    r["check_then_act"] = [check_then_act(s) for s in interleavings()]
    with tempfile.TemporaryDirectory() as tmp:
        systems = write_systems(tmp)
        r["agenda"] = {}
        for name in ("race-ab", "race-ba"):
            _, _, C = run_system(systems[name])
            records[name] = C
            ds = decisions(C)
            r["agenda"][name] = {"decided": [d["agent"] for d in ds], "admitted": [d["agent"] for d in ds if d["admitted"]],
                                 "total": sum(d["amount"] for d in ds if d["admitted"]), "replays": replays(C)}
        w = []
        for _ in range(WORKER_RUNS):
            _, _, C = run_system(systems["race-ab"], workers=True)
            ds = decisions(C)
            w.append({"decided": [d["agent"] for d in ds], "admitted": [d["agent"] for d in ds if d["admitted"]],
                      "total": sum(d["amount"] for d in ds if d["admitted"]), "replays": replays(C)})
        r["workers"] = w
        _, _, C = run_system(systems["reentry"])
        records["reentry"] = C
        pays = [e["payload"] for e in C if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == "pay"]
        refs = [e["payload"] for e in C if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == "refuse"]
        r["reentry"] = {"contract": contract(),
                        "ztes": {"payments": len(pays), "paid": sum(p["amount"] for p in pays),
                                 "refusals": [x["call"] for x in refs], "causes": sorted({x["cause"] for x in refs}),
                                 "replays": replays(C)}}
    return r, records


def predictions(r):
    cta = r["check_then_act"]
    p = {}
    p["P1 four of six interleavings exceed the cap"] = (
        sum(1 for x in cta if x["total"] == 30_000) == 4 and sum(1 for x in cta if len(x["transfers"]) == 1) == 2
        and all((x["total"] == 30_000) == (x["steps"][:2] in (["check a", "check b"], ["check b", "check a"])) for x in cta))
    p["P2 agenda: one admitted, one refused"] = all(
        len(x["admitted"]) == 1 and x["admitted"] == x["decided"][:1] and x["total"] == 15_000 and x["replays"]
        for x in r["agenda"].values())
    p["P3 workers: one admitted, one refused, every run"] = all(
        len(x["admitted"]) == 1 and len(x["decided"]) == 2 and x["replays"] for x in r["workers"])
    c, z = r["reentry"]["contract"], r["reentry"]["ztes"]
    p["P4 reentrancy"] = (c["payments"] == 10 and c["paid"] == 100_000 and all(m["consistent"] for m in c["monitor"])
                          and z == {"payments": 1, "paid": 10_000, "refusals": list(range(2, 11)), "causes": ["credit"],
                                    "replays": True})
    return p


def deterministic(r):
    return {k: v for k, v in r.items() if k not in ("workers", "worker_wins")}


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
    r["worker_wins"] = {a: sum(1 for x in r["workers"] if x["admitted"] == [a]) for a in RACE}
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
    for x in r["check_then_act"]:
        print(" ".join(s.replace("check ", "c").replace("act ", "a") for s in x["steps"]), x["transfers"], x["total"])
    print("agenda", r["agenda"])
    print("workers: wins", r["worker_wins"])
    print("reentry contract", {k: v for k, v in r["reentry"]["contract"].items() if k != "monitor"}, "ztes", r["reentry"]["ztes"])
    for k, v in r["predictions"].items():
        print(f"  {k:50} {'holds' if v else 'FAILS'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
