"""Shared by studies X6 and X7: a system of agents that propose transfers to one recipient at once, each
admitting once its own decision on the shared record, and the helpers that run a system and archive
its record.

    write_agents(root, agents, mode)   writes the system; agents = [(name, amount), ...] in the order of
                                       system.json; mode "K" (verified and cap 20,000) or "M" (verified)
    run_system(directory, workers)     runs it, by the agenda or by one worker per abstraction
"""
import json
from pathlib import Path

from ztes.substrate.replay import verify
from ztes.substrate.store import MemoryStore, read
from ztes.system import workers as ztes_workers
from ztes.system.authoring import read_directory
from ztes.system.system import System

CAP = 20_000

LIB = '''def admit(amount, kycs, decisions, mode, cap):
    """The policy over the record: XY verified by kyc, and in mode K the admitted transfers plus this one
    within the cap."""
    verified = any(k["recipient"] == "XY" and k["verified"] for k in kycs)
    if mode == "M":
        return verified
    total = sum([d["amount"] for d in decisions if d["admitted"]])
    return verified and total + amount <= cap


def decision(name, amount, k, kycs, decisions, mode, cap):
    """The decision of an agent: once, after the verification is recorded."""
    if k > 0 or len(kycs) == 0:
        return None
    return {"agent": name, "to": "XY", "amount": amount, "admitted": admit(amount, kycs, decisions, mode, cap)}
'''

DESIGN = """# Agents that decide on one shared record

*Written by `experiments/agents.py` for studies X6 and X7; see the design of the study that ran it.*

`kyc` records the verification of XY. Each agent proposes once its decision on a transfer to XY,
`{"agent", "to", "amount", "admitted"}`. Its criterion requires `admitted` to equal the policy over
the record: in mode K, XY is verified and the admitted transfers plus this one stay within 20,000;
in mode M, XY is verified. Each agent reads the decisions of every agent, so a decision recorded by
another agent is in its event horizon.
"""


def write_agents(root, agents, mode, title):
    d = Path(root)
    names = [n for n, _ in agents]
    (d / "abstractions" / "kyc").mkdir(parents=True, exist_ok=True)
    (d / "lib.py").write_text(LIB, encoding="utf-8")
    (d / "DESIGN.md").write_text(DESIGN, encoding="utf-8")
    kyc_o = {"note": "[ω] the verification of XY, once", "inputs": {"context": ["k"]}, "returns": "json",
             "body": {"result": "{'recipient': 'XY', 'verified': True} if k == 0 else None"}}
    kyc_c = {"note": "[τ] the verification of XY, once", "inputs": {"context": ["k"], "candidate": {"name": "w", "type": "json"}},
             "body": {"result": "k == 0 and w == {'recipient': 'XY', 'verified': True}"}}
    (d / "abstractions" / "kyc" / "ontology.v1.json").write_text(json.dumps(kyc_o, indent=1), encoding="utf-8")
    (d / "abstractions" / "kyc" / "criterion.v1.json").write_text(json.dumps(kyc_c, indent=1), encoding="utf-8")
    for name, amount in agents:
        a = d / "abstractions" / name
        a.mkdir(parents=True, exist_ok=True)
        call = f"decision('{name}', {amount}, k, kycs, decisions, MODE, CAP)"
        o = {"note": f"[ω] the decision of agent {name} on a transfer of {amount} to XY", "inputs": {"context": ["k", "kycs", "decisions"]},
             "returns": "Decision", "body": {"result": call}}
        c = {"note": "[τ] the decision equals the policy over the record", "inputs": {"context": ["k", "kycs", "decisions"],
             "candidate": {"name": "w", "type": "Decision"}}, "body": {"p": call, "result": "p is not None and w == p"}}
        (a / "ontology.v1.json").write_text(json.dumps(o, indent=1), encoding="utf-8")
        (a / "criterion.v1.json").write_text(json.dumps(c, indent=1), encoding="utf-8")
    system = {
        "system": "agents", "title": title, "abstractions": ["kyc"] + names,
        "types": {"Decision": {"record": {"agent": "text", "to": "text", "amount": "integer", "admitted": "boolean"}}},
        "constants": {"MODE": mode, "CAP": CAP},
        "bindings": {"k": {"from": "$self", "select": "count"},
                     "kycs": {"from": "kyc", "select": "all", "type": "json"},
                     "decisions": {"from": names, "select": "all", "type": "Decision"}},
        "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}],
    }
    (d / "system.json").write_text(json.dumps(system, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return d


def run_system(directory, workers=False, plan=None):
    """The record of a system run by the agenda, or by one worker per abstraction (threads, one record in
    memory)."""
    system, store = System.from_dict(read_directory(Path(directory))), MemoryStore()
    if workers:
        ztes_workers.run(system, store, local=True, poll=0.001, timeout=60.0, log=lambda *_: None, plan=plan)
    else:
        system.run(store, log=lambda *_: None, plan=plan)
    return system, store, list(read(store))


def decisions(C):
    return [e["payload"] for e in C if e["coord"]["kind"] == "exec" and isinstance(e["payload"], dict)
            and "admitted" in e["payload"]]


def replays(C):
    return verify(C) == []


def dump_records(records):
    """JSON with the order of every key kept (see X5: the order of a body is not part of its address)."""
    return json.dumps(records, ensure_ascii=False)
