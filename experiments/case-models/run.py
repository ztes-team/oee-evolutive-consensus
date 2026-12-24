"""X9: two cases of §2.5 as models of the decision at the admission boundary. The design is DESIGN.md.

    python experiments/case-models/run.py            compute, write results/, print the summary
    python experiments/case-models/run.py --check    compute again and compare with results/
    python experiments/case-models/run.py --write D  write the ZTES systems under D

The case models are supplements to the paper in Facta Universitatis, Series: Electronics and Energetics.
They are not intended for, nor adapted to, any other domain of use.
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

RESULTS = HERE / "results"


def write_spec(d, name, ontology, criterion):
    (d / "abstractions" / name).mkdir(parents=True, exist_ok=True)
    (d / "abstractions" / name / "ontology.v1.json").write_text(json.dumps(ontology, indent=1), encoding="utf-8")
    (d / "abstractions" / name / "criterion.v1.json").write_text(json.dumps(criterion, indent=1), encoding="utf-8")


def executions(C, abstraction):
    return [e["payload"] for e in C if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == abstraction]


# =====================================================================================================
# Part A: the split of The DAO
# =====================================================================================================
# The attacker holds BALANCE tokens; the snapshot of the proposal has SPLIT_BALANCE / TOTAL = 1, so each
# split moves f = BALANCE ether. These are parameters of the model, not historical amounts.

BALANCE, SPLIT_BALANCE, TOTAL, POOL = 1_000, 1_000_000, 1_000_000, 100_000
DEPTH, DEPTHS = 10, (1, 2, 5, 10)


def dao(depth, corrected=False):
    """splitDAO in the order of the sources (DESIGN.md, Part A, steps 1-5). As written (R), the state is
    updated after the external call; corrected (F), before it. The monitor (M) sees each call as the tuple
    (sender, balance, snapshot, amount) and checks it against the rule of step 1 on that state."""
    state = {"balance": BALANCE, "total_supply": TOTAL, "pool": POOL, "child": 0}
    log, monitor, decisions = [], [], []

    def split(level):
        funds = state["balance"] * SPLIT_BALANCE // TOTAL                  # 1. on the snapshot
        seen = {"sender": "attacker", "balance": state["balance"], "snapshot": [SPLIT_BALANCE, TOTAL],
                "amount": funds}
        monitor.append({**seen, "consistent": funds == seen["balance"] * SPLIT_BALANCE // TOTAL})
        decisions.append(funds > 0)
        state["pool"] -= funds                                              # 2. to the child DAO
        state["child"] += funds
        log.append({"event": "Transfer", "from": "attacker", "to": 0, "value": state["balance"]})  # 3.
        if corrected:                                                       # F: effects before the call
            state["total_supply"] -= state["balance"]
            state["balance"] = 0
        if level + 1 < depth:                                               # 4. payOut: call.value runs
            split(level + 1)                                                #    the recipient, who calls
        if not corrected:                                                   # 5. R: after the call returns
            state["total_supply"] -= state["balance"]
            state["balance"] = 0

    split(0)
    return {"moved": state["child"], "burned_in_log": sum(x["value"] for x in log),
            "burning_events": len(log), "total_supply_fall": TOTAL - state["total_supply"],
            "decisions": decisions, "monitor": monitor}


DAO_LIB = '''def next_call(script, n_calls, n_judged):
    """The next request to split, recorded only after every recorded request is judged."""
    if n_calls != n_judged or n_calls >= len(script):
        return None
    return script[n_calls]


def pending(calls, splits, refusals):
    j = len(splits) + len(refusals)
    if j < len(calls):
        return calls[j]
    return None


def tokens(splits, balance):
    """The tokens of the attacker not yet moved, computed from the record."""
    return balance - sum([s["burned"] for s in splits])
'''

DAO_DESIGN = """# The split of The DAO with the burning in the record

*Written by `experiments/case-models/run.py` for study X9, Part A; see `../DESIGN.md` there.*

`calls` records the requests to split, each after the previous one has been judged; a request carries
its position in the call tree (`depth`). `split` admits a split when the tokens not yet moved,
computed from the record (the balance minus the tokens burned by admitted splits), are more than
zero; it moves them at the rate of the snapshot and records their burning. `refuse` records a refusal
with the cause `no tokens` otherwise. A request that the recipient makes from the external call is the
next candidate, judged on the record that already holds the burning.
"""


def write_dao(root, depth):
    d = Path(root)
    script = [{"call": i + 1, "depth": i} for i in range(depth)]
    ctx = {"n_calls": {"from": "calls", "select": "count"}, "n_split": {"from": "split", "select": "count"},
           "n_refuse": {"from": "refuse", "select": "count"}, "calls_": {"from": "calls", "select": "all", "type": "json"},
           "splits": {"from": "split", "select": "all", "type": "Split"},
           "refusals": {"from": "refuse", "select": "all", "type": "Refusal"}}
    look = ["calls_", "splits", "refusals"]
    write_spec(d, "calls",
               {"note": "[ω] the next request to split", "inputs": {"context": ["n_calls", "n_split", "n_refuse"]},
                "returns": "json", "body": {"result": "next_call(SCRIPT, n_calls, n_split + n_refuse)"}},
               {"note": "[τ] a request is recorded only when every earlier request is judged",
                "inputs": {"context": ["n_calls", "n_split", "n_refuse"], "candidate": {"name": "w", "type": "json"}},
                "body": {"x": "next_call(SCRIPT, n_calls, n_split + n_refuse)", "result": "x is not None and w == x"}})
    write_spec(d, "split",
               {"note": "[ω] the split of the pending request", "inputs": {"context": look}, "returns": "Split",
                "body": {"c": "pending(calls_, splits, refusals)", "t": "tokens(splits, BALANCE)",
                         "result": "None if c is None or t == 0 else {'call': c['call'], 'moved': t * SPLIT_BALANCE // TOTAL, 'burned': t}"}},
               {"note": "[τ] tokens not yet moved, computed from the record; the burning is recorded with the split",
                "inputs": {"context": look, "candidate": {"name": "w", "type": "Split"}},
                "body": {"c": "pending(calls_, splits, refusals)", "t": "tokens(splits, BALANCE)",
                         "result": "c is not None and t > 0 and w == {'call': c['call'], 'moved': t * SPLIT_BALANCE // TOTAL, 'burned': t}"}})
    write_spec(d, "refuse",
               {"note": "[ω] the refusal of the pending request", "inputs": {"context": look}, "returns": "Refusal",
                "body": {"c": "pending(calls_, splits, refusals)", "t": "tokens(splits, BALANCE)",
                         "result": "None if c is None or t > 0 else {'call': c['call'], 'cause': 'no tokens'}"}},
               {"note": "[τ] a refusal when the record shows no tokens left",
                "inputs": {"context": look, "candidate": {"name": "w", "type": "Refusal"}},
                "body": {"c": "pending(calls_, splits, refusals)", "t": "tokens(splits, BALANCE)",
                         "result": "c is not None and t == 0 and w == {'call': c['call'], 'cause': 'no tokens'}"}})
    (d / "lib.py").write_text(DAO_LIB, encoding="utf-8")
    (d / "DESIGN.md").write_text(DAO_DESIGN, encoding="utf-8")
    system = {"system": f"dao-{depth}", "title": f"X9 Part A: {depth} requests to split, the burning in the record",
              "abstractions": ["calls", "split", "refuse"],
              "types": {"Split": {"record": {"call": "integer", "moved": "integer", "burned": "integer"}},
                        "Refusal": {"record": {"call": "integer", "cause": "text"}}},
              "constants": {"SCRIPT": script, "BALANCE": BALANCE, "SPLIT_BALANCE": SPLIT_BALANCE, "TOTAL": TOTAL},
              "bindings": ctx, "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}],
              "expect": {"values": {"split": [{"call": 1, "moved": BALANCE, "burned": BALANCE}],
                                    "refuse": [{"call": i, "cause": "no tokens"} for i in range(2, depth + 1)]}}}
    (d / "system.json").write_text(json.dumps(system, indent=1) + "\n", encoding="utf-8")
    return d


def dao_ztes(C):
    calls = [e for e in C if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == "calls"]
    splits, refusals = executions(C, "split"), executions(C, "refuse")
    decided = {s["call"]: True for s in splits} | {r["call"]: False for r in refusals}
    return {"moved": sum(s["moved"] for s in splits), "burned": sum(s["burned"] for s in splits),
            "splits": [s["call"] for s in splits], "refusals": [r["call"] for r in refusals],
            "causes": sorted({r["cause"] for r in refusals}),
            "decisions": [decided[c["payload"]["call"]] for c in calls],
            "request_coordinates": [[c["coord"]["n"], c["coord"]["prev"], c["payload"]["depth"]] for c in calls],
            "replays": replays(C)}


# =====================================================================================================
# Part B: the decision of MCAS on the 737 MAX
# =====================================================================================================
# Angles in tenths of a degree. THETA (the threshold, 10°) and the true angles are parameters of the
# model; the bias of 21° (B2) and the disagreement limit of 5.5° (B4) are quoted from the sources.

THETA, LIMIT, BIAS = 100, 55, 210
N, NS = 10, (1, 5, 10, 20)
LOW, HIGH = 30, 140                      # a normal and an elevated angle of attack


def scenario(name, n=N):
    """The readings of a scenario, (left, right); the left sensor is the one the original MCAS reads."""
    if name == "B-1":                                           # erroneous single sensor
        pairs = [(LOW + BIAS, LOW)] * n
    elif name == "B-2":                                         # genuine, one event
        pairs = [(HIGH, HIGH + 5)] * n
    elif name == "B-3":                                         # genuine, two events of 3
        pairs = [(HIGH, HIGH + 5)] * 3 + [(LOW, LOW)] + [(HIGH, HIGH + 5)] * 3
    elif name == "B-4":                                         # small disagreement, 3°
        pairs = [(HIGH, HIGH + 30)] * n
    return [{"i": i, "left": l, "right": r} for i, (l, r) in enumerate(pairs)]


SCENARIOS = ("B-1", "B-2", "B-3", "B-4")


def opportunity(r, two):
    return (r["left"] > THETA or r["right"] > THETA) if two else r["left"] > THETA


def arm(readings, two, history):
    """O (one sensor, re-armed by the pilots' trim), S (two sensors), H (history), F (both).

    In every scenario the pilots trim after each command, so the original logic is re-armed at every
    next opportunity. An event is a run of consecutive opportunities."""
    commands, in_event = [], False
    for r in readings:
        if not opportunity(r, two):
            in_event = False                                    # the angle fell below the threshold
            continue
        new_event, in_event = not in_event, True
        if new_event:
            commanded_in_event = False
        if two and (abs(r["left"] - r["right"]) >= LIMIT or r["left"] <= THETA or r["right"] <= THETA):
            continue
        if history and commanded_in_event:
            continue
        commands.append(r["i"])                                 # re-armed by the trim: O and S command again
        commanded_in_event = True
    return commands


ARMS = {"O": (False, False), "S": (True, False), "H": (False, True), "F": (True, True)}

MCAS_LIB = '''def opportunity(r, theta):
    return r["left"] > theta or r["right"] > theta


def decided(commands, holds):
    return set([c["reading"] for c in commands] + [h["reading"] for h in holds])


def next_reading(script, readings, commands, holds, theta):
    """The next reading, recorded once every recorded opportunity has its decision."""
    done = decided(commands, holds)
    if len(readings) >= len(script):
        return None
    if any([opportunity(r, theta) and r["i"] not in done for r in readings]):
        return None
    return script[len(readings)]


def pending(readings, commands, holds, theta):
    done = decided(commands, holds)
    left = [r for r in readings if opportunity(r, theta) and r["i"] not in done]
    if len(left) == 0:
        return None
    return left[0]


def event_start(readings, i, theta):
    """The first reading of the run of opportunities that holds reading i."""
    start = i
    for k in range(i - 1, -1, -1):
        if opportunity(readings[k], theta):
            start = k
        else:
            break
    return start


def decision(r, readings, commands, theta, limit):
    """A command when both sensors are above the threshold, do not disagree, and there is no command since
    the beginning of the current event; otherwise the cause."""
    if abs(r["left"] - r["right"]) >= limit:
        return {"reading": r["i"], "cause": "disagree"}
    if r["left"] <= theta or r["right"] <= theta:
        return {"reading": r["i"], "cause": "one sensor below the threshold"}
    start = event_start(readings, r["i"], theta)
    if any([start <= c["reading"] and c["reading"] < r["i"] for c in commands]):
        return {"reading": r["i"], "cause": "already in this event"}
    return {"reading": r["i"], "command": "nose down"}
'''

MCAS_DESIGN = """# The decision of MCAS with the inputs and decisions in the record

*Written by `experiments/case-models/run.py` for study X9, Part B; see `../DESIGN.md` there.*

`reading` records the two angles of attack, in tenths of a degree, each after every earlier
opportunity has its decision. An opportunity is a reading in which some sensor is above the threshold;
an event is a run of consecutive opportunities. `command` admits a nose-down command when both sensors
are above the threshold, do not disagree by 5.5 degrees or more, and the record holds no command since
the beginning of the current event. `hold` records the opportunity with its cause otherwise.
"""


def write_mcas(root, name, readings):
    d = Path(root)
    ctx = {"readings": {"from": "reading", "select": "all", "type": "Reading"},
           "commands": {"from": "command", "select": "all", "type": "Command"},
           "holds": {"from": "hold", "select": "all", "type": "Hold"}}
    look = ["readings", "commands", "holds"]
    write_spec(d, "reading",
               {"note": "[ω] the next reading of the two sensors", "inputs": {"context": look}, "returns": "Reading",
                "body": {"result": "next_reading(SCRIPT, readings, commands, holds, THETA)"}},
               {"note": "[τ] a reading is recorded once every earlier opportunity has its decision",
                "inputs": {"context": look, "candidate": {"name": "w", "type": "Reading"}},
                "body": {"x": "next_reading(SCRIPT, readings, commands, holds, THETA)", "result": "x is not None and w == x"}})
    write_spec(d, "command",
               {"note": "[ω] a nose-down command for the pending opportunity", "inputs": {"context": look}, "returns": "Command",
                "body": {"r": "pending(readings, commands, holds, THETA)",
                         "d": "None if r is None else decision(r, readings, commands, THETA, LIMIT)",
                         "result": "d if d is not None and 'command' in d else None"}},
               {"note": "[τ] both sensors, no disagreement, at most one command per event, over the record",
                "inputs": {"context": look, "candidate": {"name": "w", "type": "Command"}},
                "body": {"r": "pending(readings, commands, holds, THETA)",
                         "d": "None if r is None else decision(r, readings, commands, THETA, LIMIT)",
                         "result": "d is not None and 'command' in d and w == d"}})
    write_spec(d, "hold",
               {"note": "[ω] the pending opportunity held, with its cause", "inputs": {"context": look}, "returns": "Hold",
                "body": {"r": "pending(readings, commands, holds, THETA)",
                         "d": "None if r is None else decision(r, readings, commands, THETA, LIMIT)",
                         "result": "d if d is not None and 'cause' in d else None"}},
               {"note": "[τ] a hold is recorded with the cause that the record gives",
                "inputs": {"context": look, "candidate": {"name": "w", "type": "Hold"}},
                "body": {"r": "pending(readings, commands, holds, THETA)",
                         "d": "None if r is None else decision(r, readings, commands, THETA, LIMIT)",
                         "result": "d is not None and 'cause' in d and w == d"}})
    (d / "lib.py").write_text(MCAS_LIB, encoding="utf-8")
    (d / "DESIGN.md").write_text(MCAS_DESIGN, encoding="utf-8")
    expected = arm(readings, True, True)
    system = {"system": f"mcas-{name.lower()}", "title": f"X9 Part B, scenario {name}: the decision of MCAS over the record",
              "abstractions": ["reading", "command", "hold"],
              "types": {"Reading": {"record": {"i": "integer", "left": "integer", "right": "integer"}},
                        "Command": {"record": {"reading": "integer", "command": "text"}},
                        "Hold": {"record": {"reading": "integer", "cause": "text"}}},
              "constants": {"SCRIPT": readings, "THETA": THETA, "LIMIT": LIMIT},
              "bindings": ctx, "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}],
              "expect": {"values": {"command": [{"reading": i, "command": "nose down"} for i in expected]}}}
    (d / "system.json").write_text(json.dumps(system, indent=1) + "\n", encoding="utf-8")
    return d


def mcas_ztes(C):
    commands, holds = executions(C, "command"), executions(C, "hold")
    return {"commands": [c["reading"] for c in commands],
            "holds": [[h["reading"], h["cause"]] for h in holds],
            "causes": sorted({h["cause"] for h in holds}), "replays": replays(C)}


# =====================================================================================================
# the study
# =====================================================================================================

def write_systems(root):
    root = Path(root)
    out = {f"dao-{k}": write_dao(root / f"dao-{k}", k) for k in DEPTHS}
    for s in SCENARIOS:
        out[f"mcas-{s.lower()}"] = write_mcas(root / f"mcas-{s.lower()}", s, scenario(s))
    for s in ("B-1", "B-2", "B-4"):
        for n in NS:
            if n != N:
                out[f"mcas-{s.lower()}-n{n}"] = write_mcas(root / f"mcas-{s.lower()}-n{n}", s, scenario(s, n))
    return out


def study():
    r, records = {"dao": {}, "mcas": {}, "mcas_sweep": {}}, {}
    with tempfile.TemporaryDirectory() as tmp:
        systems = write_systems(tmp)
        for k in DEPTHS:
            _, _, C = run_system(systems[f"dao-{k}"])
            records[f"dao-{k}"] = C
            r["dao"][str(k)] = {"R": dao(k), "F": dao(k, corrected=True), "Z": dao_ztes(C)}
        for s in SCENARIOS:
            readings = scenario(s)
            _, _, C = run_system(systems[f"mcas-{s.lower()}"])
            records[f"mcas-{s.lower()}"] = C
            r["mcas"][s] = {a: arm(readings, *ARMS[a]) for a in ARMS} | {"Z": mcas_ztes(C)}
        for s in ("B-1", "B-2", "B-4"):
            r["mcas_sweep"][s] = {}
            for n in NS:
                readings = scenario(s, n)
                key = f"mcas-{s.lower()}" + ("" if n == N else f"-n{n}")
                _, _, C = run_system(systems[key])
                if n != N:
                    records[key] = C
                counts = {a: len(arm(readings, *ARMS[a])) for a in ARMS}
                z = mcas_ztes(C)
                r["mcas_sweep"][s][str(n)] = counts | {"Z": len(z["commands"]), "Z_replays": z["replays"]}
    return r, records


TABLE = {"B-1": {"O": 10, "S": 0, "H": 1, "F": 0, "Z": 0}, "B-2": {"O": 10, "S": 10, "H": 1, "F": 1, "Z": 1},
         "B-3": {"O": 6, "S": 6, "H": 2, "F": 2, "Z": 2}, "B-4": {"O": 10, "S": 10, "H": 1, "F": 1, "Z": 1}}


def predictions(r):
    p = {}
    d = r["dao"][str(DEPTH)]
    R, F, Z, f = d["R"], d["F"], d["Z"], BALANCE * SPLIT_BALANCE // TOTAL
    p["A1 R moves 10 f, logs 10 burnings, total supply falls by b once; F moves f once"] = (
        R["moved"] == 10 * f and R["burning_events"] == 10 and R["burned_in_log"] == 10 * BALANCE
        and R["total_supply_fall"] == BALANCE and F["moved"] == f)
    p["A2 Z moves f once, 9 refusals for no tokens, decides as F, replays"] = (
        Z["moved"] == f and Z["splits"] == [1] and Z["refusals"] == list(range(2, 11)) and Z["causes"] == ["no tokens"]
        and Z["decisions"] == F["decisions"] and Z["replays"])
    tuples = {json.dumps({k: v for k, v in m.items() if k != "consistent"}, sort_keys=True) for m in R["monitor"]}
    coords = {json.dumps(c) for c in Z["request_coordinates"]}
    p["A3 M sees one tuple ten times, all consistent; Z: ten coordinates, one admitted, nine refused"] = (
        len(R["monitor"]) == 10 and len(tuples) == 1 and all(m["consistent"] for m in R["monitor"])
        and len(coords) == 10 and len({c[2] for c in Z["request_coordinates"]}) == 10
        and Z["decisions"].count(True) == 1 and Z["decisions"].count(False) == 9)
    p["A4 for every D, R moves D f and Z moves f with D - 1 refusals"] = all(
        r["dao"][str(k)]["R"]["moved"] == k * f and r["dao"][str(k)]["Z"]["moved"] == f
        and len(r["dao"][str(k)]["Z"]["refusals"]) == k - 1 and r["dao"][str(k)]["Z"]["replays"] for k in DEPTHS)
    counts = {s: {a: len(v) if a != "Z" else len(v["commands"]) for a, v in r["mcas"][s].items()} for s in SCENARIOS}
    p["B1 the table of commands"] = counts == TABLE
    m = r["mcas"]
    p["B2 Z decides as F, replays, holds with the causes disagree or already in this event"] = all(
        m[s]["Z"]["commands"] == m[s]["F"] and m[s]["Z"]["replays"]
        and set(m[s]["Z"]["causes"]) <= {"disagree", "already in this event"} for s in SCENARIOS) and (
        m["B-1"]["Z"]["causes"] == ["disagree"] and m["B-2"]["Z"]["causes"] == ["already in this event"])
    sw = r["mcas_sweep"]
    p["B3 O and S proportional to N; H, F, Z independent of N (Change 1)"] = all(
        all(sw[s][str(n)][a] == n * sw[s]["1"][a] for a in ("O", "S") for n in NS)
        and all(sw[s][str(n)][a] == sw[s]["1"][a] for a in ("H", "F", "Z") for n in NS)
        and all(sw[s][str(n)]["Z_replays"] for n in NS) for s in sw)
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
    r["predictions"] = predictions(r)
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
    for k in DEPTHS:
        x = r["dao"][str(k)]
        print(f"DAO D={k:2}: R moved {x['R']['moved']:6} (log burns {x['R']['burned_in_log']}, supply falls "
              f"{x['R']['total_supply_fall']}); F moved {x['F']['moved']}; Z moved {x['Z']['moved']}, refusals {x['Z']['refusals']}")
    for s in SCENARIOS:
        x = r["mcas"][s]
        print(f"MCAS {s}: " + ", ".join(f"{a} {len(x[a])}" for a in ARMS) + f", Z {len(x['Z']['commands'])} {x['Z']['causes']}")
    print("sweep", json.dumps(r["mcas_sweep"]))
    for k, v in r["predictions"].items():
        print(f"  {k:95} {'holds' if v else 'FAILS'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
