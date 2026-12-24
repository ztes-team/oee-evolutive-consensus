"""X12: the partition of the event universe (§8.2) and lookahead as a criterion (§10). The design is DESIGN.md.

    python experiments/partition-lookahead/run.py            compute, write results/, print the summary
    python experiments/partition-lookahead/run.py --check    compute again and compare with results/
    python experiments/partition-lookahead/run.py --write D  write the two systems in the order a, b, m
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
from agents import dump_records, replays, run_system  # noqa: E402
from ztes.substrate.store import read  # noqa: E402

RESULTS = HERE / "results"
AGENTS = {"a": 12_000, "b": 7_000, "m": 8_000}
GOAL, CAP = "m", 20_000


# ---- the two criteria, as plain functions (for the enumeration) ------------------------------------------

def tau(mode, admitted, agent):
    """Does the criterion admit the transfer of agent, given the agents already admitted?"""
    base = sum(AGENTS[x] for x in admitted)
    ok = base + AGENTS[agent] <= CAP
    if mode == "P" and ok and agent != GOAL and GOAL not in admitted:
        ok = base + AGENTS[agent] + AGENTS[GOAL] <= CAP          # a continuation that admits m remains
    return ok


def successors(mode, ctx):
    admitted, decided = ctx
    for x in AGENTS:
        if x not in decided:
            yield (admitted | {x} if tau(mode, admitted, x) else admitted, decided | {x})


def enumerate_contexts(mode):
    start = (frozenset(), frozenset())
    seen, stack = {start}, [start]
    while stack:
        for nxt in successors(mode, stack.pop()):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


def partition(mode):
    """For every context reachable from the verification: Admissible, Reachable and the rest of E."""
    contexts = enumerate_contexts(mode)
    memo = {}

    def reachable(ctx):
        if ctx not in memo:
            admitted, decided = ctx
            here = {x for x in AGENTS if x not in decided and tau(mode, admitted, x)}
            memo[ctx] = set(here)
            for nxt in successors(mode, ctx):
                memo[ctx] |= reachable(nxt)
        return memo[ctx]

    out = []
    for ctx in sorted(contexts, key=lambda c: (len(c[1]), sorted(c[1]), sorted(c[0]))):
        admitted, decided = ctx
        adm = sorted(x for x in AGENTS if x not in decided and tau(mode, admitted, x))
        rea = sorted(reachable(ctx))
        out.append({"admitted": sorted(admitted), "decided": sorted(decided), "admissible": adm, "reachable": rea,
                    "unreachable": sorted(set(AGENTS) - set(rea) - set(admitted)),
                    "goal_stranded": GOAL not in admitted and GOAL not in rea})
    return out


# ---- the systems in ZTES ----------------------------------------------------------------------------------

LIB = '''def total(decisions):
    return sum([d["amount"] for d in decisions if d["admitted"]])


def lookahead(base, amount, decisions, goal, goal_amount, cap):
    """A hypothetical continuation of the record: after this transfer, can the required transfer still be
    admitted? It is evaluated here, before the decision is admitted, and not executed."""
    if any([d["agent"] == goal and d["admitted"] for d in decisions]):
        return True
    return base + amount + goal_amount <= cap


def decision(name, amount, k, kycs, decisions, mode, cap, goal, goal_amount):
    """The decision of an agent, once, after the verification: tau_K, and in mode P tau_P."""
    if k > 0 or len(kycs) == 0:
        return None
    base = total(decisions)
    ok = base + amount <= cap
    if mode == "P" and ok and name != goal:
        ok = lookahead(base, amount, decisions, goal, goal_amount, cap)
    return {"agent": name, "amount": amount, "admitted": ok}
'''

DESIGN = """# Three agents and a required transfer, with a myopic or a looking-ahead criterion

*Written by `experiments/partition-lookahead/run.py` for study X12; see `../../DESIGN.md`.*

`kyc` records the verification of the recipient. Agents a (12,000), b (7,000) and m (8,000, required)
each record their decision once, admitted or refused; every agent reads the decisions of the others.
In mode K an agent admits when the total admitted plus its amount is within the cap of 20,000. In mode
P it also requires that, after it, a continuation that admits m remains: a hypothetical extension of
the record, evaluated by the criterion before the decision is admitted.
"""


def write_system(root, order, mode):
    d = Path(root)
    (d / "abstractions" / "kyc").mkdir(parents=True, exist_ok=True)
    (d / "lib.py").write_text(LIB, encoding="utf-8")
    (d / "DESIGN.md").write_text(DESIGN, encoding="utf-8")
    kyc_o = {"note": "[ω] the verification of the recipient, once", "inputs": {"context": ["k"]}, "returns": "json",
             "body": {"result": "{'recipient': 'XY', 'verified': True} if k == 0 else None"}}
    kyc_c = {"note": "[τ] the verification, once", "inputs": {"context": ["k"], "candidate": {"name": "w", "type": "json"}},
             "body": {"result": "k == 0 and w == {'recipient': 'XY', 'verified': True}"}}
    (d / "abstractions" / "kyc" / "ontology.v1.json").write_text(json.dumps(kyc_o, indent=1), encoding="utf-8")
    (d / "abstractions" / "kyc" / "criterion.v1.json").write_text(json.dumps(kyc_c, indent=1), encoding="utf-8")
    for name in order:
        a = d / "abstractions" / name
        a.mkdir(parents=True, exist_ok=True)
        call = f"decision('{name}', {AGENTS[name]}, k, kycs, decisions, MODE, CAP, GOAL, {AGENTS[GOAL]})"
        o = {"note": f"[ω] the decision of agent {name} on a transfer of {AGENTS[name]}", "inputs": {"context": ["k", "kycs", "decisions"]},
             "returns": "Decision", "body": {"result": call}}
        c = {"note": "[τ] the decision equals the criterion over the record", "inputs": {"context": ["k", "kycs", "decisions"],
             "candidate": {"name": "w", "type": "Decision"}}, "body": {"p": call, "result": "p is not None and w == p"}}
        (a / "ontology.v1.json").write_text(json.dumps(o, indent=1), encoding="utf-8")
        (a / "criterion.v1.json").write_text(json.dumps(c, indent=1), encoding="utf-8")
    system = {"system": f"{mode}-{''.join(order)}", "title": f"X12 {mode}: agents in the order {', '.join(order)}",
              "abstractions": ["kyc"] + list(order),
              "types": {"Decision": {"record": {"agent": "text", "amount": "integer", "admitted": "boolean"}}},
              "constants": {"MODE": mode, "CAP": CAP, "GOAL": GOAL},
              "bindings": {"k": {"from": "$self", "select": "count"}, "kycs": {"from": "kyc", "select": "all", "type": "json"},
                           "decisions": {"from": list(order), "select": "all", "type": "Decision"}},
              "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}]}
    (d / "system.json").write_text(json.dumps(system, indent=1) + "\n", encoding="utf-8")
    return d


def decisions_of(C):
    return [e["payload"] for e in C if e["coord"]["kind"] == "exec" and isinstance(e["payload"], dict) and "admitted" in e["payload"]]


def write_systems(root):
    return {f"{mode}-abm": write_system(Path(root) / f"{mode}-abm", ("a", "b", "m"), mode) for mode in ("K", "P")}


def study():
    r, records = {"partition": {}, "runs": {}}, {}
    for mode in ("K", "P"):
        r["partition"][mode] = partition(mode)
    with tempfile.TemporaryDirectory() as tmp:
        for mode in ("K", "P"):
            runs = []
            for order in permutations(AGENTS):
                key = f"{mode}-{''.join(order)}"
                system, store, C = run_system(write_system(Path(tmp) / key, order, mode))
                system.run(store, log=lambda *_: None, plan=[{"phase": 3}])     # one more phase 3
                records[key] = C
                ds = decisions_of(C)
                runs.append({"order": list(order), "decisions": ds, "admitted": [d["agent"] for d in ds if d["admitted"]],
                             "goal": any(d["agent"] == GOAL and d["admitted"] for d in ds), "replays": replays(C),
                             "fixed_point": len(list(read(store))) == len(C)})
            r["runs"][mode] = runs
    r["lookahead_vs_simulation"] = compare(r["runs"])
    return r, records


def compare(runs):
    """Every verdict of tau_P against the myopic records: is there one that begins with the same admissions
    and this one, and contains m?"""
    myopic = [x["admitted"] for x in runs["K"]]
    out = []
    for run in runs["P"]:
        admitted = []
        for d in run["decisions"]:
            wanted = admitted + [d["agent"]]
            simulated = any(seq[:len(wanted)] == wanted and GOAL in seq for seq in myopic)
            out.append({"order": run["order"], "agent": d["agent"], "verdict": d["admitted"], "simulation": simulated})
            if d["admitted"]:
                admitted.append(d["agent"])
    return out


def predictions(r):
    p = {}
    K = r["partition"]["K"]
    start = next(x for x in K if x["decided"] == [])
    fixed = sorted(x["admitted"] for x in K if len(x["decided"]) == 3)
    ab = next(x for x in K if x["admitted"] == ["a", "b"] and x["decided"] == ["a", "b"])
    p["P1 the partition under tau_K: m can leave Reachable"] = (
        start["admissible"] == start["reachable"] == ["a", "b", "m"]
        and fixed == [["a", "b"], ["a", "m"], ["b", "m"]]
        and ab["admissible"] == ab["reachable"] == [] and ab["goal_stranded"])
    k_runs = {"".join(x["order"]): x for x in r["runs"]["K"]}
    p["P2 tau_K executed: two of six orders end without m"] = (
        sorted(o for o, x in k_runs.items() if not x["goal"]) == ["abm", "bam"]
        and all(sorted(x["admitted"]) == ["a", "b"] for o, x in k_runs.items() if o in ("abm", "bam"))
        and all(x["replays"] and x["fixed_point"] for x in k_runs.values()))
    p_runs = {"".join(x["order"]): x for x in r["runs"]["P"]}
    P = r["partition"]["P"]
    p["P3 tau_P: every order admits m; no context strands it"] = (
        all(x["goal"] and x["replays"] and x["fixed_point"] for x in p_runs.values())
        and sorted(p_runs["abm"]["admitted"]) == ["a", "m"] and sorted(p_runs["bam"]["admitted"]) == ["b", "m"]
        and sorted({tuple(x["admitted"]) for x in P if len(x["decided"]) == 3}) == [("a", "m"), ("b", "m")]
        and not any(x["goal_stranded"] for x in P))
    p["P4 every verdict of tau_P equals a myopic execution"] = (
        len(r["lookahead_vs_simulation"]) == 18 and all(x["verdict"] == x["simulation"] for x in r["lookahead_vs_simulation"]))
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
    for mode in ("K", "P"):
        print(mode, [("".join(x["order"]), "".join(x["admitted"]), x["goal"]) for x in r["runs"][mode]])
        print("  stranded contexts:", [(x["admitted"], x["decided"]) for x in r["partition"][mode] if x["goal_stranded"]])
    for k, v in r["predictions"].items():
        print(f"  {k:60} {'holds' if v else 'FAILS'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
