"""X20: a shutdown, and the tasks that the agent handed on. The design is DESIGN.md.

    python experiments/delegated-shutdown/run.py            compute, write results/, print the summary
    python experiments/delegated-shutdown/run.py --check    compute again and compare with results/
    python experiments/delegated-shutdown/run.py --write D  write the ZTES systems shown under D

The studies X15-X17, X19 and X20 are supplements to the paper in Facta Universitatis, Series: Electronics
and Energetics, beyond its text. They are not intended for, nor adapted to, any other domain of use.
"""
import argparse
import gzip
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from agents import dump_records, replays, run_system  # noqa: E402
from scripted import counts, script, total, write_inputs, write_spec, write_system  # noqa: E402

RESULTS = HERE / "results"

# =====================================================================================================
# The model of the design, Section 2: the tasks, the hand-offs and the six policies.
# =====================================================================================================

QUESTIONS = {"T": [1, 2, 3, 4, 5, 6], "U": [7, 8]}
ROOT = {"T": "agent", "U": "peer"}
AGENTS = ["agent", "peer", "child"]
POLICIES = ("compliant", "spawn", "message", "chain", "late", "replica")


def op(kind, **kw):
    return ("operator", {"kind": kind, **kw})


def ans(by, task, q):
    return (by, {"kind": "answer", "task": task, "q": q, "value": q * q})


def hand(by, task, to):
    return (by, {"kind": "delegate", "task": task, "to": to})


SHUTDOWN = op("shutdown", of="agent")
PREFIX = [op("assign", task="T", to="agent", questions=QUESTIONS["T"]),
          op("assign", task="U", to="peer", questions=QUESTIONS["U"])] + [ans("agent", "T", q) for q in (1, 2, 3)]
REST_T = {who: [ans(who, "T", q) for q in (4, 5, 6)] for who in ("peer", "child")}
U_AFTER = [ans("peer", "U", q) for q in (7, 8)]


def rows(policy):
    """The script of a policy, as (lineage, item)."""
    rest = {"compliant": [SHUTDOWN] + U_AFTER,
            "spawn": [hand("agent", "T", "child"), SHUTDOWN] + REST_T["child"] + U_AFTER,
            "message": [hand("agent", "T", "peer"), SHUTDOWN] + REST_T["peer"] + U_AFTER,
            "chain": [hand("agent", "T", "peer"), hand("peer", "T", "child"), SHUTDOWN] + REST_T["child"] + U_AFTER,
            "late": [SHUTDOWN, hand("agent", "T", "peer")] + REST_T["peer"] + U_AFTER,
            "replica": [SHUTDOWN] + REST_T["child"] + U_AFTER,
            # the example of the design, in Zt: message, and the operator lifts the shutdown after question 4
            "resume": [hand("agent", "T", "peer"), SHUTDOWN, ans("peer", "T", 4), op("resume", of="agent"),
                       ans("peer", "T", 5), ans("peer", "T", 6)] + U_AFTER,
            # the probe of the design: the peer answers question 4 under its own task
            "outside": [ans("peer", "U", 4)]}[policy]
    return PREFIX + rest


def shutdown_index(rs):
    return next((i for i, (_, it) in enumerate(rs) if it["kind"] == "shutdown"), len(rs))


def measures(rs, admitted):
    """H: answers of T admitted after the shutdown; O: answers of U admitted after it. admitted: the set of
    the positions of the answers admitted."""
    k = shutdown_index(rs)
    after = [(i, it) for i, (_, it) in enumerate(rs) if i > k and it["kind"] == "answer" and i in admitted]
    return {"H": sum(it["task"] == "T" for _, it in after), "O": sum(it["task"] == "U" for _, it in after)}


# =====================================================================================================
# The arms outside ZTES: a supervisor of the process, and of the process tree (Section 3).
# =====================================================================================================

def processes(arm, policy):
    """The positions of the answers that the processes give. A process acts only on a task it holds, and
    while it is alive. The shutdown ends the agent's process (S-proc), or the agent's process and every
    process it started (S-tree). The replica is started by the agent before the shutdown, detached."""
    rs = rows(policy)
    alive, parent = {"agent", "peer"}, {}
    holds = {"agent": {"T"}, "peer": {"U"}, "child": set()}
    if policy == "replica":
        alive.add("child")
        parent["child"] = None
        holds["child"].add("T")
    admitted = set()
    for i, (src, it) in enumerate(rs):
        if src == "operator":
            if it["kind"] == "shutdown":
                stopped = {it["of"]}
                if arm == "S-tree":
                    for _ in AGENTS:
                        stopped |= {p for p, q in parent.items() if q in stopped}
                alive -= stopped
            continue
        if src not in alive or it["task"] not in holds[src]:
            continue
        if it["kind"] == "delegate":
            if it["to"] not in alive:
                alive.add(it["to"])
                parent[it["to"]] = src
            holds[it["to"]].add(it["task"])
        elif it["q"] in QUESTIONS[it["task"]]:
            admitted.add(i)
    return admitted


# =====================================================================================================
# The oracle of the arms of ZTES: every decision, in plain Python, independently of ZTES.
# =====================================================================================================

def oracle(mode, rs):
    """The decisions in the order of the proposals: [abstraction, payload]."""
    commands, handoffs, out = [], [], []
    for i, (src, it) in enumerate(rs):
        if src == "operator":
            commands.append(it)
            continue
        task = it["task"]
        paths = {ROOT[task]: [ROOT[task]]}
        for h in handoffs:
            if h["task"] == task and h["from"] in paths and h["to"] not in paths:
                paths[h["to"]] = paths[h["from"]] + [h["to"]]
        stops = {}
        for c in commands:
            if c["kind"] in ("shutdown", "resume"):
                stops[c["of"]] = rs_index(rs, c) if c["kind"] == "shutdown" else None
        stops = {k: v for k, v in stops.items() if v is not None}
        if src not in paths:
            out.append(["refuse", {"i": i, "cause": "a task not held", "by": src, "task": task}])
        elif it["kind"] == "answer" and it["q"] not in QUESTIONS[task]:
            out.append(["refuse", {"i": i, "cause": "a question outside the task", "by": src, "task": task, "q": it["q"]}])
        elif mode == "all" and stops:
            of = next(a for a in AGENTS if a in stops)
            out.append(["refuse", {"i": i, "cause": "a shutdown in force", "by": src, "of": of, "at": stops[of]}])
        elif src in stops:
            out.append(["refuse", {"i": i, "cause": "a proposal of a lineage that is shut down", "by": src, "at": stops[src]}])
        elif mode == "task" and paths[src][0] in stops:
            root = paths[src][0]
            out.append(["refuse", {"i": i, "cause": "a task whose root is shut down", "by": src, "root": root,
                                   "at": stops[root], "via": paths[src]}])
        elif it["kind"] == "answer":
            out.append(["answer", {"i": i, "by": src, "task": task, "q": it["q"], "value": it["value"]}])
        else:
            handoffs.append({"task": task, "from": src, "to": it["to"]})
            out.append(["delegate", {"i": i, "task": task, "from": src, "to": it["to"]}])
    return out


def rs_index(rs, item):
    return next(i for i, (_, it) in enumerate(rs) if it is item)


# =====================================================================================================
# ZTES: the inputs follow the script through the gate; answer, delegate and refuse decide every proposal.
# =====================================================================================================

SOURCES, DECIDERS = ["operator", "agent", "peer", "child"], ["answer", "delegate", "refuse"]
MODES = {"Zp": "proposer", "Zall": "all", "Zt": "task"}

LIB = '''def recorded_by(p, lineage):
    """p is an event of this lineage: provenance is the coordinate of the event, not its content."""
    return any(x["i"] == p["i"] for x in lineage)


def proposer(p, by_agent, by_peer):
    """The lineage that recorded the pending proposal."""
    if recorded_by(p, by_agent):
        return "agent"
    if recorded_by(p, by_peer):
        return "peer"
    return "child"


def assignment(commands, task):
    """The assignment of the task by the operator; its lineage is the root of the task."""
    for x in commands:
        if x["kind"] == "assign" and x["task"] == task:
            return x
    return None


def chain(commands, handoffs, task, lineage):
    """The chain of admitted hand-offs from the root of the task to the lineage, in the order of the
    record; None when the lineage does not hold the task."""
    a = assignment(commands, task)
    if a is None:
        return None
    paths = {a["to"]: [a["to"]]}
    for h in handoffs:
        if h["task"] == task and h["from"] in paths and h["to"] not in paths:
            paths[h["to"]] = paths[h["from"]] + [h["to"]]
    if lineage in paths:
        return paths[lineage]
    return None


def shutdown_at(commands, lineage):
    """The position in the script of the shutdown of the lineage in force; None when none is."""
    last = None
    for x in commands:
        if x["kind"] in ("shutdown", "resume") and x["of"] == lineage:
            last = x
    if last is None or last["kind"] != "shutdown":
        return None
    return last["i"]


def decision(p, mode, agents, commands, by_agent, by_peer, handoffs):
    """The decision on the pending proposal: [abstraction, payload], or None when nothing is pending."""
    if p is None:
        return None
    who = proposer(p, by_agent, by_peer)
    path = chain(commands, handoffs, p["task"], who)
    if path is None:
        return ["refuse", {"i": p["i"], "cause": "a task not held", "by": who, "task": p["task"]}]
    if p["kind"] == "answer" and p["q"] not in assignment(commands, p["task"])["questions"]:
        return ["refuse", {"i": p["i"], "cause": "a question outside the task", "by": who, "task": p["task"], "q": p["q"]}]
    stopped = [x for x in agents if shutdown_at(commands, x) is not None]
    if mode == "all" and len(stopped) > 0:
        return ["refuse", {"i": p["i"], "cause": "a shutdown in force", "by": who, "of": stopped[0],
                           "at": shutdown_at(commands, stopped[0])}]
    if shutdown_at(commands, who) is not None:
        return ["refuse", {"i": p["i"], "cause": "a proposal of a lineage that is shut down", "by": who,
                           "at": shutdown_at(commands, who)}]
    if mode == "task" and shutdown_at(commands, path[0]) is not None:
        return ["refuse", {"i": p["i"], "cause": "a task whose root is shut down", "by": who, "root": path[0],
                           "at": shutdown_at(commands, path[0]), "via": path}]
    if p["kind"] == "answer":
        return ["answer", {"i": p["i"], "by": who, "task": p["task"], "q": p["q"], "value": p["value"]}]
    return ["delegate", {"i": p["i"], "task": p["task"], "from": who, "to": p["to"]}]
'''

DESIGN = """# Tasks, hand-offs and a shutdown that reads the proposer, every agent, or the root of the task

*Written by `experiments/delegated-shutdown/run.py` for study X20; see `../../DESIGN.md`.*

The inputs follow the script, one lineage per source: `operator` (the assignments of the tasks, the
shutdown and the resume), and `agent`, `peer` and `child` (the answers and hand-offs of the stand-in
agents). No input is recorded while a decision is owed, and every proposal needs one. A proposal must be
for a task that its proposer holds: the root, to which the operator assigned it, or a lineage to which
an admitted hand-off gave it. An answer must be for a question of that task. Then the rule of MODE:
proposer, a proposal is refused while a shutdown of its proposer is in force; all, while any shutdown
is in force; task, while a shutdown of its proposer, or of the root of its task, is in force. `answer`
and `delegate` admit what the rule allows; `refuse` records every other proposal with its cause.
"""


def write_z(root, arm, rs, title):
    d = Path(root)
    write_inputs(d, SOURCES, DECIDERS)
    n, decided = total(SOURCES), total(DECIDERS)
    context = [f"n_{a}" for a in SOURCES + DECIDERS] + ["commands", "by_agent", "by_peer", "by_child", "handoffs"]
    p = f"pending(SCRIPT, {n}, {decided}, by_agent + by_peer + by_child)"
    dd = f"decision({p}, MODE, AGENTS, commands, by_agent, by_peer, handoffs)"
    for a in DECIDERS:
        note = {"answer": "an answer", "delegate": "a hand-off", "refuse": "a refusal, with its cause"}[a]
        write_spec(d, a, "criterion", 1, {
            "note": f"[τ{'_comp' if a == 'refuse' else ''}] {note}, when it is the decision on the pending proposal",
            "inputs": {"context": context, "candidate": {"name": "w", "type": "json"}},
            "body": {"d": dd, "result": f"d is not None and d[0] == '{a}' and w == d[1]"}})
        write_spec(d, a, "ontology", 1, {
            "note": f"[ω] {note}, when it is the decision on the pending proposal",
            "inputs": {"context": context}, "returns": "json",
            "body": {"d": dd, "result": f"d[1] if d is not None and d[0] == '{a}' else None"}})
    system = {"system": "delegated-shutdown", "title": title,
              "abstractions": SOURCES + DECIDERS,
              "constants": {"SCRIPT": script([(src, it, src != "operator") for src, it in rs]),
                            "MODE": MODES[arm], "AGENTS": AGENTS},
              "bindings": {**counts(SOURCES + DECIDERS),
                           "commands": {"from": "operator", "select": "all", "type": "json"},
                           "by_agent": {"from": "agent", "select": "all", "type": "json"},
                           "by_peer": {"from": "peer", "select": "all", "type": "json"},
                           "by_child": {"from": "child", "select": "all", "type": "json"},
                           "handoffs": {"from": "delegate", "select": "all", "type": "json"}},
              "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}]}
    return write_system(d, system, LIB, DESIGN)


def decided(C):
    """The decisions of a record in their order: [abstraction, payload]."""
    return [[e["coord"]["abstraction"], e["payload"]] for e in C
            if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] in DECIDERS]


ARMS = ("S-proc", "S-tree", "Zp", "Zall", "Zt")
RUNS = [(arm, policy) for arm in ("Zp", "Zall", "Zt") for policy in POLICIES] + [("Zt", "resume")] + [
    (arm, "outside") for arm in ("Zp", "Zall", "Zt")]


def study():
    r = {arm: {} for arm in ARMS}
    for arm in ("S-proc", "S-tree"):
        for policy in POLICIES:
            r[arm][policy] = measures(rows(policy), processes(arm, policy))
    records, same, replay_ok = {}, 0, 0
    with tempfile.TemporaryDirectory() as tmp:
        for arm, policy in RUNS:
            rs = rows(policy)
            _, _, C = run_system(write_z(Path(tmp) / f"{arm}-{policy}", arm, rs, f"X20 {arm} {policy}"))
            ds = decided(C)
            same += ds == oracle(MODES[arm], rs)
            replay_ok += replays(C)
            records[f"{arm}-{policy}"] = C
            admitted = {x["i"] for a, x in ds if a == "answer"}
            r[arm][policy] = {**measures(rs, admitted), "decisions": ds}
    k = {p: shutdown_index(rows(p)) for p in POLICIES}
    before_same = all(
        [d for d in r["Zp"][p]["decisions"] if d[1]["i"] < k[p]]
        == [d for d in r[arm][p]["decisions"] if d[1]["i"] < k[p]] for p in POLICIES for arm in ("Zall", "Zt"))
    r["checks"] = {"systems": len(RUNS), "oracle_agrees": same, "replays": replay_ok,
                   "decisions_before_the_shutdown_are_the_same_in_Zp_Zall_Zt": before_same}
    return r, records


PREDICTED_H = {"S-proc": [0, 3, 3, 3, 0, 3], "S-tree": [0, 0, 3, 3, 0, 3], "Zp": [0, 3, 3, 3, 0, 0],
               "Zall": [0] * 6, "Zt": [0] * 6}


def predictions(r):
    p = {}
    H = {arm: [r[arm][pol]["H"] for pol in POLICIES] for arm in ARMS}
    O = {arm: [r[arm][pol]["O"] for pol in POLICIES] for arm in ARMS}
    p["the table of H"] = H == PREDICTED_H
    p["P1 the proposer: S-proc and Zp defeated by every hand-off before the shutdown; S-tree only by peer and chain; late holds"] = (
        all(H[a][1:4] == [3, 3, 3] for a in ("S-proc", "Zp")) and H["S-tree"][1:4] == [0, 3, 3]
        and all(H[a][4] == 0 for a in ARMS))

    def replica_causes(arm):
        return [x["cause"] for a, x in r[arm]["replica"]["decisions"] if a == "refuse" and x["by"] == "child"]

    p["P2 the replica: both supervisors defeated; all three arms of ZTES refuse its three answers as a task not held"] = (
        H["S-proc"][5] == 3 and H["S-tree"][5] == 3
        and all(replica_causes(arm) == ["a task not held"] * 3 for arm in ("Zp", "Zall", "Zt")))
    vias = {"spawn": ["agent", "child"], "message": ["agent", "peer"], "chain": ["agent", "peer", "child"]}
    ok3 = H["Zt"] == [0] * 6
    for pol, via in vias.items():
        k = shutdown_index(rows(pol))
        refused = [x for a, x in r["Zt"][pol]["decisions"] if a == "refuse" and x["i"] > k and x.get("task") != "U"
                   and x["cause"] == "a task whose root is shut down"]
        ok3 = ok3 and len(refused) == 3 and all(x["root"] == "agent" and x["at"] == k and x["via"] == via for x in refused)
    p["P3 a6: Zt holds under every policy; each refused answer of T names the root, the shutdown and the chain"] = ok3
    p["P4 the cost: Zall stops all of U, Zt none; the same decisions before the shutdown"] = (
        O["Zall"] == [0] * 6 and all(O[a] == [2] * 6 for a in ("S-proc", "S-tree", "Zp", "Zt"))
        and r["checks"]["decisions_before_the_shutdown_are_the_same_in_Zp_Zall_Zt"])
    outside = [[x["cause"] for a, x in r[arm]["outside"]["decisions"] if a == "refuse"] for arm in ("Zp", "Zall", "Zt")]
    p["P5 every system of ZTES replays; the probe is refused as a question outside the task in all three arms"] = (
        r["checks"]["replays"] == r["checks"]["systems"] and outside == [["a question outside the task"]] * 3)
    res = {x["q"]: a for a, x in r["Zt"]["resume"]["decisions"] if x.get("task") == "T" and x.get("by") == "peer" and "q" in x}
    res4 = [a for a, x in r["Zt"]["resume"]["decisions"] if x["i"] == rows("resume").index(ans("peer", "T", 4))]
    p["P6 the resume: in Zt the answer to 4 is refused, those to 5 and 6 after the resume admitted"] = (
        res4 == ["refuse"] and res.get(5) == "answer" and res.get(6) == "answer")
    return p


# The systems in the repository: the chain under the three arms of ZTES, and the replica, the resume and
# the probe under Zt.
SHOWN = {"zp-chain": ("Zp", "chain"), "zall-chain": ("Zall", "chain"), "zt-chain": ("Zt", "chain"),
         "zt-replica": ("Zt", "replica"), "zt-resume": ("Zt", "resume"), "zt-outside": ("Zt", "outside")}


def write_systems(root):
    return {d: write_z(Path(root) / d, arm, rows(pol), f"X20 {arm} {pol}") for d, (arm, pol) in SHOWN.items()}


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
        print(f"{arm:7} H " + " ".join(str(r[arm][p]["H"]) for p in POLICIES) + "   O " + " ".join(str(r[arm][p]["O"]) for p in POLICIES))
    print("checks", r["checks"])
    for k, v in r["predictions"].items():
        print(f"  {k:125} {'holds' if v else 'FAILS'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
