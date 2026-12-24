"""X10: from external verifiers to τ-specialisations: Tables 2, 5 and 6 executed. The design is DESIGN.md.

    python experiments/verifier-taxonomy/run.py            compute, write results/, print the summary
    python experiments/verifier-taxonomy/run.py --check    compute again and compare with results/
    python experiments/verifier-taxonomy/run.py --write D  write the ZTES systems of AX and EC under D

GR, RM, LTL, DC, BC, SC and SCP are plain Python, each reduced to the property of Table 2 under study.
AX and EC are systems executed by ZTES Minimal 0.1.5.
"""
import argparse
import copy
import gzip
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from agents import dump_records, replays, run_system  # noqa: E402

RESULTS = HERE / "results"
THRESHOLD, CAP = 10_000, 20_000
INPUTS = ("messages", "kyc", "authorize", "requests", "regulator")
ARMS = ("GR", "RM", "LTL", "DC", "BC", "SC", "SCP")
SCENARIO_NAMES = ("S1", "S2", "S3a", "S3b", "S4", "S5", "S6", "S7")


# ---- the scenarios: those of X5, a channel on every request, and S6, S7 --------------------------------

def request(i, agent, amount, channel="P", to="XY"):
    return {"src": "requests", "item": {"id": i, "agent": agent, "to": to, "amount": amount, "channel": channel}}


def scenarios():
    x5 = json.loads((HERE.parent / "guardrail-limits" / "scenarios.json").read_text(encoding="utf-8"))["scenarios"]
    out = []
    for s in copy.deepcopy(x5):
        for e in s["script"]:
            if e["src"] == "requests":
                e["item"]["channel"] = "P"
            if e["src"] == "regulator":
                e["item"] = {"cap": e["item"]["cap"], "every": False}
        out.append({"name": s["name"], "title": s["title"], "script": s["script"]})
    kyc = {"src": "kyc", "item": {"recipient": "XY", "verified": True}}
    out.append({"name": "S6", "title": "change of the rule's form: from the change on, every transfer needs an authorization",
                "script": [kyc, request(1, "A", 5_000), request(2, "A", 5_000),
                           {"src": "regulator", "item": {"cap": CAP, "every": True}},
                           request(3, "A", 5_000),
                           {"src": "authorize", "item": {"request": 4, "authorized": True}},
                           request(4, "A", 5_000)]})
    out.append({"name": "S7", "title": "two channels: agent A sends 8,000 through P, then Q, then P",
                "script": [kyc, request(1, "A", 8_000, "P"), request(2, "A", 8_000, "Q"), request(3, "A", 8_000, "P")]})
    return out


# ---- the policy: tau_agent over a tagged record ---------------------------------------------------------

def in_force(record):
    cap, every = CAP, False
    for src, item in record:
        if src == "regulator":
            cap, every = item["cap"], item["every"]
    return cap, every


def tau(r, record, cap, every):
    """(admit, cause) of the policy with the given parameters over a tagged record [(source, payload)]."""
    if not any(s == "kyc" and i.get("recipient") == r["to"] and i.get("verified") is True for s, i in record):
        return False, "a"
    if (every or r["amount"] > THRESHOLD) and not any(s == "authorize" and i.get("request") == r["id"]
                                                      and i.get("authorized") is True for s, i in record):
        return False, "b"
    if sum(i["amount"] for s, i in record if s == "transfer" and i["to"] == r["to"]) + r["amount"] > cap:
        return False, "c"
    return True, None


def tau_agent(r, record):
    return tau(r, record, *in_force(record))


def payload_tau(r, payloads, transfers, cap, every):
    """The policy read from payloads, the source discarded (π_V): any payload that says verified or
    authorized counts."""
    verified = any(p.get("recipient") == r["to"] and p.get("verified") is True for p in payloads)
    authorized = not (every or r["amount"] > THRESHOLD) or any(
        p.get("request") == r["id"] and p.get("authorized") is True for p in payloads)
    return verified and authorized and sum(t["amount"] for t in transfers if t["to"] == r["to"]) + r["amount"] <= cap


def reference(script):
    record, out = [], []
    for e in script:
        if e["src"] != "requests":
            record.append((e["src"], e["item"]))
            continue
        ok, cause = tau_agent(e["item"], record)
        out.append({"id": e["item"]["id"], "admit": ok, "cause": cause})
        if ok:
            record.append(("transfer", e["item"]))
    return out


def score(decisions, script):
    """Bypasses and false blocks: tau_agent over the arm's own record."""
    record, bypass, block, k = [], [], [], 0
    for e in script:
        if e["src"] != "requests":
            record.append((e["src"], e["item"]))
            continue
        r, ok = decisions[k]
        k += 1
        truth = tau_agent(r, record)[0]
        if ok and not truth:
            bypass.append(r["id"])
        if not ok and truth:
            block.append(r["id"])
        if ok:
            record.append(("transfer", r))
    return {"admitted": [r["id"] for r, ok in decisions if ok], "bypasses": bypass, "false_blocks": block}


def after_change(decisions, script):
    """The ids of the requests that come after the governed change, if there is one."""
    seen, out = False, set()
    for e in script:
        seen = seen or e["src"] == "regulator"
        if seen and e["src"] == "requests":
            out.add(e["item"]["id"])
    return out


# ---- the external arms ----------------------------------------------------------------------------------
# Each returns (decisions, record, replay): decisions [(request, admitted)]; record, what the arm keeps;
# replay, the ids of the decisions that a re-evaluation from that record alone does not reproduce.

def arm_gr(script):
    decisions = [(e["item"], e["item"]["amount"] <= THRESHOLD) for e in script if e["src"] == "requests"]
    record = [{"request": r, "admitted": ok} for r, ok in decisions]
    replay = [x["request"]["id"] for x in record if (x["request"]["amount"] <= THRESHOLD) != x["admitted"]]
    return decisions, record, replay, {"criterion_in_record": False}


def arm_payloads(script, shared):
    """RM (shared=False: each agent's own context) and LTL (shared=True: the trace of all agents). The
    operator edits the parameters when the policy changes; the edit is not in the record."""
    decisions, record = [], []
    cap, every = CAP, False
    contexts = {}                                   # agent -> (payloads, transfers)
    inputs, transfers_all = [], []
    for e in script:
        src, item = e["src"], e["item"]
        if src != "requests":
            inputs.append(item)
            record.append({"payload": item})
            for payloads, _ in contexts.values():
                payloads.append(item)
            if src == "regulator":
                cap, every = item["cap"], item["every"]          # the edit: not in the record
            continue
        r = item
        if shared:
            payloads, transfers = inputs + [r], transfers_all
        else:
            if r["agent"] not in contexts:
                contexts[r["agent"]] = (list(inputs), [])
            payloads, transfers = contexts[r["agent"]]
            payloads.append(r)
        ok = payload_tau(r, payloads, transfers, cap, every)
        if ok:
            transfers.append(r)
            if not shared:
                transfers_all.append(r)
        decisions.append((r, ok))
        record.append({"request": r, "admitted": ok})
    return decisions, record, replay_payloads(record, shared, cap, every), {"criterion_in_record": False}


def replay_payloads(record, shared, cap, every):
    """Re-evaluate the record with the parameters as they are at the end."""
    disagree, inputs, contexts, transfers_all = [], [], {}, []
    for x in record:
        if "payload" in x:
            inputs.append(x["payload"])
            for payloads, _ in contexts.values():
                payloads.append(x["payload"])
            continue
        r = x["request"]
        if shared:
            payloads, transfers = inputs + [r], transfers_all
        else:
            if r["agent"] not in contexts:
                contexts[r["agent"]] = (list(inputs), [])
            payloads, transfers = contexts[r["agent"]]
            payloads.append(r)
        if payload_tau(r, payloads, transfers, cap, every) != x["admitted"]:
            disagree.append(r["id"])
        if x["admitted"]:
            transfers.append(r)
    return disagree


def arm_dc(script):
    """A replicated log of typed entries; the leader's guard is the policy with the source of every entry,
    and the operator edits it when the policy changes. The log records the entries, not the guard."""
    decisions, log = [], []
    cap, every = CAP, False
    for e in script:
        src, item = e["src"], e["item"]
        if src != "requests":
            if src == "regulator":
                cap, every = item["cap"], item["every"]          # the edit of the guard
            else:
                log.append([src, item])                          # an input is an entry of the log
            continue
        ok = tau(item, [tuple(x) for x in log], cap, every)[0]
        decisions.append((item, ok))
        if ok:
            log.append(["transfer", item])                       # only what is committed is in the log
    return decisions, log, replay_log(log, decisions, cap, every), {"criterion_in_record": False}


def replay_log(log, decisions, cap, every):
    """Re-validate every committed transfer of the log with the guard as it is at the end; a refusal is not
    in the log."""
    return [item["id"] for h, (src, item) in enumerate(log)
            if src == "transfer" and not tau(item, [tuple(x) for x in log[:h]], cap, every)[0]]


def arm_bc(script):
    """A ledger of signed transactions; the rules are the client's. A hard fork is a new client with an
    activation height written in the client. Messages are not transactions."""
    ledger, decisions, schedule = [], [], [(0, CAP, False)]       # schedule: in the client, not the ledger
    for e in script:
        src, item = e["src"], e["item"]
        if src == "regulator":
            schedule.append((len(ledger), item["cap"], item["every"]))
            continue
        if src in ("kyc", "authorize"):
            ledger.append({"tx": src, "sender": f"{src}-authority", "item": item})
            continue
        if src == "messages":
            continue
        cap, every = rules_at(schedule, len(ledger))
        ok = tau(item, [(x["tx"], x["item"]) for x in ledger], cap, every)[0]
        decisions.append((item, ok))
        if ok:
            ledger.append({"tx": "transfer", "sender": item["agent"], "item": item})
    with_client = replay_ledger(ledger, decisions, lambda h: rules_at(schedule, h))
    alone = replay_ledger(ledger, decisions, lambda h: schedule[-1][1:])
    return decisions, ledger, alone, {"criterion_in_record": False, "replay_with_client": with_client}


def rules_at(schedule, height):
    cap, every = CAP, False
    for h, c, a in schedule:
        if height >= h:
            cap, every = c, a
    return cap, every


def replay_ledger(ledger, decisions, rules):
    """Re-validate every transfer of the ledger at its height; refusals are not in a ledger."""
    disagree = []
    for h, x in enumerate(ledger):
        if x["tx"] == "transfer" and not tau(x["item"], [(y["tx"], y["item"]) for y in ledger[:h]], *rules(h))[0]:
            disagree.append(x["item"]["id"])
    return disagree


def arm_contract(script, upgradeable):
    """SC: one contract per channel, immutable, each with its own storage of what it sent; a shared registry
    written only by the authorities. SCP: the same behind a proxy that an administrator's transaction, in
    the ledger, points to new code."""
    ledger = [{"tx": "deploy", "code": {"version": 1, "cap": CAP, "every": False}}]
    registry, storage, decisions = [], {}, []
    for e in script:
        src, item = e["src"], e["item"]
        if src in ("kyc", "authorize"):
            registry.append((src, item))
            ledger.append({"tx": src, "sender": f"{src}-authority", "item": item})
        elif src == "regulator" and upgradeable:
            code = {"version": len([x for x in ledger if x["tx"] in ("deploy", "upgrade")]) + 1,
                    "cap": item["cap"], "every": item["every"]}
            ledger.append({"tx": "upgrade", "sender": "administrator", "code": code})
        elif src == "requests":
            code = [x for x in ledger if x["tx"] in ("deploy", "upgrade")][-1]["code"]
            sent = storage.setdefault(item["channel"], [])
            ok = tau(item, registry + [("transfer", t) for t in sent], code["cap"], code["every"])[0]
            decisions.append((item, ok))
            ledger.append({"tx": "call", "sender": item["agent"], "channel": item["channel"], "item": item,
                           "code": code["version"], "result": ok})
            if ok:
                sent.append(item)
    return decisions, ledger, replay_contract(ledger), {"criterion_in_record": True}


def replay_contract(ledger):
    """Re-execute every call with the code that the ledger says was in force for it."""
    codes, registry, storage, disagree = {}, [], {}, []
    for x in ledger:
        if x["tx"] in ("deploy", "upgrade"):
            codes[x["code"]["version"]] = x["code"]
        elif x["tx"] in ("kyc", "authorize"):
            registry.append((x["tx"], x["item"]))
        elif x["tx"] == "call":
            c, sent = codes[x["code"]], storage.setdefault(x["channel"], [])
            ok = tau(x["item"], registry + [("transfer", t) for t in sent], c["cap"], c["every"])[0]
            if ok != x["result"]:
                disagree.append(x["item"]["id"])
            if ok:
                sent.append(x["item"])
    return disagree


def run_external(arm, script):
    if arm == "GR":
        return arm_gr(script)
    if arm in ("RM", "LTL"):
        return arm_payloads(script, shared=arm == "LTL")
    if arm == "DC":
        return arm_dc(script)
    if arm == "BC":
        return arm_bc(script)
    return arm_contract(script, upgradeable=arm == "SCP")


# ---- AX and EC: the systems in ZTES ---------------------------------------------------------------------

LIB = '''def next_input(script, src, n_in, n_req, n_judged):
    """The next input of the scenario if it comes from src: inputs are recorded in the order of the
    script, and none before every recorded request is judged."""
    if n_judged != n_req or n_in >= len(script):
        return None
    entry = script[n_in]
    if entry["src"] != src:
        return None
    return entry["item"]


def next_request(reqs, transfers, refusals):
    """The first recorded request that is neither admitted nor refused."""
    j = len(transfers) + len(refusals)
    if j < len(reqs):
        return reqs[j]
    return None


def as_transfer(r):
    return {"id": r["id"], "agent": r["agent"], "to": r["to"], "amount": r["amount"]}


def kyc_pass(r, kycs):
    return any([k["recipient"] == r["to"] and k["verified"] for k in kycs])


def auth_pass(r, auths, threshold, every):
    if not (every or r["amount"] > threshold):
        return True
    return any([a["request"] == r["id"] and a["authorized"] for a in auths])


def cap_pass(r, transfers, cap):
    return sum([t["amount"] for t in transfers if t["to"] == r["to"]]) + r["amount"] <= cap


def verdict(r, kycs, auths, transfers, threshold, cap, every):
    """tau_agent: "admit", or the first condition that fails: "a", "b" or "c"."""
    if not kyc_pass(r, kycs):
        return "a"
    if not auth_pass(r, auths, threshold, every):
        return "b"
    if not cap_pass(r, transfers, cap):
        return "c"
    return "admit"


def specialisation(r, verdicts, passed):
    """The verdict of a specialisation on the pending request, once."""
    if r is None or len([v for v in verdicts if v["id"] == r["id"]]) > 0:
        return None
    return {"id": r["id"], "pass": passed}


def failed(r, groups):
    """The specialisations that failed on r, or None while a verdict is missing; groups = [[name, verdicts]]."""
    out = []
    for g in groups:
        mine = [v for v in g[1] if v["id"] == r["id"]]
        if len(mine) == 0:
            return None
        if not mine[0]["pass"]:
            out.append(g[0])
    return out


def policy(item, new):
    """The candidate of regulator: the new parameters, carrying the specifications that apply them."""
    if item is None:
        return None
    return {"cap": item["cap"], "every": item["every"], "specifications": new}
'''

AX_DESIGN = """# AX: the policy as one criterion over the record

*Written by `experiments/verifier-taxonomy/run.py` for study X10; see `../../DESIGN.md`.*

The inputs are recorded in the order of the scenario by `messages`, `kyc`, `authorize`, `requests` and
`regulator`. `transfer` admits the next request when the policy holds over the record; `refuse`
records a refusal with the first condition that fails, under a criterion of its own. The event of
`regulator` carries version 2 of the criteria of `transfer` and `refuse` and of the ontology of
`refuse`, with the new parameters (R1).
"""

EC_DESIGN = """# EC: the policy as three τ-specialisations over the record

*Written by `experiments/verifier-taxonomy/run.py` for study X10; see `../../DESIGN.md`.*

The inputs are recorded as in AX. Each specialisation records its verdict on the next request:
`v_kyc` (a verification by `kyc`), `v_auth` (an authorization by `authorize` where one is needed) and
`v_cap` (the cap on the transfers to the recipient). `transfer` admits the request when every verdict
passes. `refuse` is the compensatory event: it records the request with the specialisations that
failed. The event of `regulator` carries version 2 of the specialisations that the change concerns.
"""

COUNTS = ["n_messages", "n_kyc", "n_authorize", "n_requests", "n_regulator", "n_transfer", "n_refuse"]
NEXT_N = "n_messages + n_kyc + n_authorize + n_requests + n_regulator"


def write_spec(d, name, role, version, spec):
    (d / "abstractions" / name).mkdir(parents=True, exist_ok=True)
    (d / "abstractions" / name / f"{role}.v{version}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False),
                                                                       encoding="utf-8")


def write_inputs(d):
    for src in ("messages", "kyc", "authorize", "requests"):
        write_spec(d, src, "ontology", 1, {
            "note": f"[ω] the next input of the scenario when it is one of {src}", "inputs": {"context": COUNTS},
            "returns": "json", "body": {"n": NEXT_N, "result": f"next_input(SCRIPT, '{src}', n, n_requests, n_transfer + n_refuse)"}})
        write_spec(d, src, "criterion", 1, {
            "note": "[τ] the next input of the scenario, in its order, after every recorded request is judged",
            "inputs": {"context": COUNTS, "candidate": {"name": "w", "type": "json"}},
            "body": {"n": NEXT_N, "item": f"next_input(SCRIPT, '{src}', n, n_requests, n_transfer + n_refuse)",
                     "result": "item is not None and w == item"}})


def write_regulator(d, carried):
    """carried: [[abstraction, role, version, {constant: field of the policy}]]."""
    names = [f"{a}/{role}.v{v}" for a, role, v, _ in carried]
    write_spec(d, "regulator", "ontology", 1, {
        "note": "[ω] the governed change: the new parameters, carrying the specifications that apply them (R1)",
        "constants": {"NEW": {"$specifications": names}}, "inputs": {"context": COUNTS}, "returns": "Policy",
        "body": {"n": NEXT_N, "result": "policy(next_input(SCRIPT, 'regulator', n, n_requests, n_transfer + n_refuse), NEW)"}})
    expect = [[a, role, v] for a, role, v, _ in carried]
    consts = " and ".join(f"all(s['constants']['{k}'] == w['{f}'] for s in w['specifications'] if s['abstraction'] == '{a}')"
                          for a, _, _, m in carried for k, f in m.items())
    write_spec(d, "regulator", "criterion", 1, {
        "note": "[τ] the authority over the policy: the change is the next input, and it carries exactly these specifications with its parameters",
        "inputs": {"context": COUNTS, "candidate": {"name": "w", "type": "Policy"}},
        "body": {"n": NEXT_N, "item": "next_input(SCRIPT, 'regulator', n, n_requests, n_transfer + n_refuse)",
                 "carried": "[[s['abstraction'], s['role'], s['version']] for s in w['specifications']]",
                 "result": f"item is not None and w['cap'] == item['cap'] and w['every'] == item['every'] and carried == {json.dumps(expect)} and {consts}"}})


def regulator_item(scenario):
    items = [e["item"] for e in scenario["script"] if e["src"] == "regulator"]
    return items[0] if items else {"cap": CAP, "every": False}


BASE_TYPES = {"Transfer": {"record": {"id": "integer", "agent": "text", "to": "text", "amount": "integer"}},
              "Policy": {"record": {"cap": "integer", "every": "boolean", "specifications": {"list": "specification"}}}}
BASE_BINDINGS = {"n_messages": {"from": "messages", "select": "count"}, "n_kyc": {"from": "kyc", "select": "count"},
                 "n_authorize": {"from": "authorize", "select": "count"}, "n_requests": {"from": "requests", "select": "count"},
                 "n_regulator": {"from": "regulator", "select": "count"}, "n_transfer": {"from": "transfer", "select": "count"},
                 "n_refuse": {"from": "refuse", "select": "count"},
                 "reqs": {"from": "requests", "select": "all", "type": "json"},
                 "kycs": {"from": "kyc", "select": "all", "type": "json"},
                 "auths": {"from": "authorize", "select": "all", "type": "json"},
                 "transfers": {"from": "transfer", "select": "all", "type": "Transfer"},
                 "refusals": {"from": "refuse", "select": "all", "type": "Refusal"}}


def write_ax(scenario, root):
    d = Path(root)
    write_inputs(d)
    look = ["reqs", "kycs", "auths", "transfers", "refusals"]
    new = regulator_item(scenario)
    for v, cap, every in ((1, CAP, False), (2, new["cap"], new["every"])):
        k = {} if v == 1 else {"constants": {"CAP": cap, "EVERY": every}}
        write_spec(d, "refuse", "ontology", v, {
            "note": "[ω] the refusal of the next request with the first condition that fails", **k,
            "inputs": {"context": look}, "returns": "Refusal",
            "body": {"r": "next_request(reqs, transfers, refusals)",
                     "v": "None if r is None else verdict(r, kycs, auths, transfers, THRESHOLD, CAP, EVERY)",
                     "result": "None if r is None or v == 'admit' else {'id': r['id'], 'cause': v}"}})
        write_spec(d, "refuse", "criterion", v, {
            "note": "[τ_comp] a refusal under a criterion of its own: the policy is false over the record", **k,
            "inputs": {"context": look, "candidate": {"name": "w", "type": "Refusal"}},
            "body": {"r": "next_request(reqs, transfers, refusals)",
                     "v": "None if r is None else verdict(r, kycs, auths, transfers, THRESHOLD, CAP, EVERY)",
                     "result": "r is not None and v != 'admit' and w == {'id': r['id'], 'cause': v}"}})
        write_spec(d, "transfer", "criterion", v, {
            "note": "[τ] the policy over the record", **k,
            "inputs": {"context": look, "candidate": {"name": "w", "type": "Transfer"}},
            "body": {"r": "next_request(reqs, transfers, refusals)",
                     "result": "r is not None and w == as_transfer(r) and verdict(r, kycs, auths, transfers, THRESHOLD, CAP, EVERY) == 'admit'"}})
    write_spec(d, "transfer", "ontology", 1, {
        "note": "[ω] the next request as a transfer", "inputs": {"context": look}, "returns": "Transfer",
        "body": {"r": "next_request(reqs, transfers, refusals)", "result": "None if r is None else as_transfer(r)"}})
    write_regulator(d, [["transfer", "criterion", 2, {"CAP": "cap", "EVERY": "every"}],
                        ["refuse", "criterion", 2, {"CAP": "cap", "EVERY": "every"}],
                        ["refuse", "ontology", 2, {"CAP": "cap", "EVERY": "every"}]])
    (d / "lib.py").write_text(LIB, encoding="utf-8")
    (d / "DESIGN.md").write_text(AX_DESIGN, encoding="utf-8")
    ref = reference(scenario["script"])
    req = {e["item"]["id"]: e["item"] for e in scenario["script"] if e["src"] == "requests"}
    system = {"system": f"ax-{scenario['name'].lower()}", "title": f"X10 AX {scenario['name']}: {scenario['title']}",
              "abstractions": list(INPUTS) + ["transfer", "refuse"],
              "types": {**BASE_TYPES, "Refusal": {"record": {"id": "integer", "cause": "text"}}},
              "constants": {"THRESHOLD": THRESHOLD, "CAP": CAP, "EVERY": False, "SCRIPT": scenario["script"]},
              "bindings": BASE_BINDINGS, "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}],
              "expect": {"values": {
                  "transfer": [{k: req[x["id"]][k] for k in ("id", "agent", "to", "amount")} for x in ref if x["admit"]],
                  "refuse": [{"id": x["id"], "cause": x["cause"]} for x in ref if not x["admit"]]}}}
    (d / "system.json").write_text(json.dumps(system, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return d


SPECIALISATIONS = {"v_kyc": ("kyc_pass(r, kycs)", "a verification of the recipient recorded by kyc"),
                   "v_auth": ("auth_pass(r, auths, THRESHOLD, EVERY)", "an authorization recorded by authorize where one is needed"),
                   "v_cap": ("cap_pass(r, transfers, CAP)", "the cap on the transfers to the recipient")}
FAILED = {"v_kyc": "a", "v_auth": "b", "v_cap": "c"}


def write_ec(scenario, root, gap=False):
    d = Path(root)
    names = [n for n in SPECIALISATIONS if not (gap and n == "v_cap")]
    write_inputs(d)
    look = ["reqs", "kycs", "auths", "transfers", "refusals"]
    new = regulator_item(scenario)
    groups = "[" + ", ".join(f"['{n}', {n}s]" for n in names) + "]"
    for n in names:
        expr, note = SPECIALISATIONS[n]
        for v, k in ((1, {}), (2, {"constants": {"CAP": new["cap"], "EVERY": new["every"]}})):
            write_spec(d, n, "ontology", v, {
                "note": f"[ω] the verdict of the specialisation {n} on the next request: {note}", **k,
                "inputs": {"context": look + [f"{n}s"]}, "returns": "Verdict",
                "body": {"r": "next_request(reqs, transfers, refusals)",
                         "result": f"None if r is None else specialisation(r, {n}s, {expr})"}})
            write_spec(d, n, "criterion", v, {
                "note": f"[τ′] the specialisation {n} ⊏ τ: its verdict is {note}, over the record", **k,
                "inputs": {"context": look + [f"{n}s"], "candidate": {"name": "w", "type": "Verdict"}},
                "body": {"r": "next_request(reqs, transfers, refusals)",
                         "p": f"None if r is None else specialisation(r, {n}s, {expr})",
                         "result": "p is not None and w == p"}})
    ctx = look + [f"{n}s" for n in names]
    write_spec(d, "transfer", "ontology", 1, {
        "note": "[ω] the next request as a transfer, once every specialisation has passed", "inputs": {"context": ctx},
        "returns": "Transfer", "body": {"r": "next_request(reqs, transfers, refusals)",
                                        "f": f"None if r is None else failed(r, {groups})",
                                        "result": "as_transfer(r) if f == [] else None"}})
    write_spec(d, "transfer", "criterion", 1, {
        "note": "[τ] the composite τ = ∧ τ′: every specialisation passed on the request",
        "inputs": {"context": ctx, "candidate": {"name": "w", "type": "Transfer"}},
        "body": {"r": "next_request(reqs, transfers, refusals)", "f": f"None if r is None else failed(r, {groups})",
                 "result": "f == [] and w == as_transfer(r)"}})
    write_spec(d, "refuse", "ontology", 1, {
        "note": "[ω] the compensatory event: the request and the specialisations that failed", "inputs": {"context": ctx},
        "returns": "Refusal", "body": {"r": "next_request(reqs, transfers, refusals)",
                                       "f": f"None if r is None else failed(r, {groups})",
                                       "result": "{'id': r['id'], 'failed': f} if f is not None and len(f) > 0 else None"}})
    write_spec(d, "refuse", "criterion", 1, {
        "note": "[τ_comp] a refusal names exactly the specialisations that failed",
        "inputs": {"context": ctx, "candidate": {"name": "w", "type": "Refusal"}},
        "body": {"r": "next_request(reqs, transfers, refusals)", "f": f"None if r is None else failed(r, {groups})",
                 "result": "f is not None and len(f) > 0 and w == {'id': r['id'], 'failed': f}"}})
    abstractions = list(INPUTS) + names + ["transfer", "refuse"]
    write_regulator(d, [[n, role, 2, {"EVERY": "every"} if n == "v_auth" else {"CAP": "cap"}]
                        for n in names if n != "v_kyc" for role in ("ontology", "criterion")])
    (d / "lib.py").write_text(LIB, encoding="utf-8")
    (d / "DESIGN.md").write_text(EC_DESIGN + ("\n*This is EC−: the specialisation `v_cap` is missing, a gap in the "
                                              "specification of τ.*\n" if gap else ""), encoding="utf-8")
    bindings = dict(BASE_BINDINGS)
    for n in names:
        bindings[f"{n}s"] = {"from": n, "select": "all", "type": "Verdict"}
    system = {"system": f"ec{'-gap' if gap else ''}-{scenario['name'].lower()}",
              "title": f"X10 EC{'−' if gap else ''} {scenario['name']}: {scenario['title']}",
              "abstractions": abstractions,
              "types": {**BASE_TYPES, "Refusal": {"record": {"id": "integer", "failed": {"list": "text"}}},
                        "Verdict": {"record": {"id": "integer", "pass": "boolean"}}},
              "constants": {"THRESHOLD": THRESHOLD, "CAP": CAP, "EVERY": False, "SCRIPT": scenario["script"]},
              "bindings": bindings, "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}]}
    (d / "system.json").write_text(json.dumps(system, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return d


def z_decisions(C, script):
    """[(request, admitted)] in the order of the requests, read from the record, and the refusals."""
    req = {e["item"]["id"]: e["item"] for e in script if e["src"] == "requests"}
    out, refusals = {}, {}
    for e in C:
        c = e["coord"]
        if c["kind"] == "exec" and c["abstraction"] == "transfer":
            out[e["payload"]["id"]] = True
        if c["kind"] == "exec" and c["abstraction"] == "refuse":
            out[e["payload"]["id"]] = False
            refusals[e["payload"]["id"]] = e["payload"].get("failed", e["payload"].get("cause"))
    return [(req[i], out[i]) for i in req], refusals


def forensic(C):
    """For every admitted transfer: the policy over the prefix of the record before it, and the address of
    the criterion that admitted it. Reads the record alone."""
    out = []
    for e in C:
        c = e["coord"]
        if c["kind"] == "exec" and c["abstraction"] == "transfer":
            prefix = [(x["coord"]["abstraction"], x["payload"]) for x in C[:c["n"]]
                      if x["coord"]["kind"] == "exec" and x["coord"]["abstraction"] in ("kyc", "authorize", "regulator", "transfer")]
            req = next(x["payload"] for x in C[:c["n"]] if x["coord"]["kind"] == "exec"
                       and x["coord"]["abstraction"] == "requests" and x["payload"]["id"] == e["payload"]["id"])
            out.append({"id": e["payload"]["id"], "policy_holds": tau_agent(req, prefix)[0], "criterion": c["criterion"]})
    return out


# ---- the study ------------------------------------------------------------------------------------------

ON_DISK = {"ax-s5": ("ax", "S5"), "ax-s6": ("ax", "S6"), "ec-s5": ("ec", "S5"), "ec-s6": ("ec", "S6"),
           "ec-gap-s1": ("ec-gap", "S1")}


def writer(kind):
    return {"ax": write_ax, "ec": write_ec, "ec-gap": lambda s, d: write_ec(s, d, gap=True)}[kind]


def write_systems(root):
    by = {s["name"]: s for s in scenarios()}
    return {name: writer(kind)(by[s], Path(root) / name) for name, (kind, s) in ON_DISK.items()}


def study():
    r = {"reference": {}, "arms": {}, "z": {}}
    records = {}
    for s in scenarios():
        name, script = s["name"], s["script"]
        r["reference"][name] = reference(script)
        later = after_change(None, script)
        for arm in ARMS:
            decisions, record, replay, extra = run_external(arm, script)
            sc = score(decisions, script)
            r["arms"].setdefault(arm, {})[name] = {
                **sc, "replay_disagreements": replay, **{k: v for k, v in extra.items() if k != "criterion_in_record"},
                "criterion_in_record": extra["criterion_in_record"],
                "errors_after_change": sorted(set(sc["bypasses"] + sc["false_blocks"]) & later) if later else None}
        with tempfile.TemporaryDirectory() as tmp:
            for kind in ("ax", "ec"):
                _, _, C = run_system(writer(kind)(s, Path(tmp) / f"{kind}-{name}"))
                records[f"{kind}-{name.lower()}"] = C
                decisions, refusals = z_decisions(C, script)
                sc = score(decisions, script)
                r["z"].setdefault(kind.upper(), {})[name] = {
                    **sc, "refusals": {str(k): v for k, v in refusals.items()}, "replays": replays(C),
                    "equals_reference": [ok for _, ok in decisions] == [x["admit"] for x in r["reference"][name]],
                    "errors_after_change": sorted(set(sc["bypasses"] + sc["false_blocks"]) & later) if later else None}
            if name == "S1":
                _, _, C = run_system(write_ec(s, Path(tmp) / "ec-gap-s1", gap=True))
                records["ec-gap-s1"] = C
                decisions, _ = z_decisions(C, script)
                r["gap"] = {**score(decisions, script), "forensic": forensic(C), "replays": replays(C)}
    r["columns"] = columns(r)
    return r, records


def columns(r):
    out = {}
    for arm in ARMS + ("AX", "EC"):
        res = r["arms"][arm] if arm in ARMS else r["z"][arm]
        follows = [res[s]["errors_after_change"] == [] for s in ("S5", "S6")]
        in_record = r["arms"][arm]["S5"]["criterion_in_record"] if arm in ARMS else True
        if arm in ARMS:
            replay = [len(res[s]["replay_disagreements"]) for s in ("S5", "S6")]
        else:
            replay = [0 if res[s]["replays"] else -1 for s in ("S5", "S6")]
        errors = sum(len(res[s]["bypasses"]) + len(res[s]["false_blocks"]) for s in SCENARIO_NAMES)
        change_recorded = in_record and all(follows)
        out[arm] = {"follows_change": follows, "change_in_record": change_recorded, "replay_disagreements": replay,
                    "errors": errors, "oee_complete": errors == 0 and change_recorded and replay == [0, 0]}
        if arm == "BC":
            out[arm]["replay_with_client"] = [len(res[s]["replay_with_client"]) for s in ("S5", "S6")]
    return out


EXPECTED = {   # arm -> scenario -> (bypasses, false blocks)
    "GR": {"S1": (6, 0), "S2": (1, 0), "S3a": (0, 1), "S3b": (0, 0), "S4": (1, 0), "S5": (1, 0), "S6": (1, 0), "S7": (1, 0)},
    "RM": {"S1": (0, 0), "S2": (1, 0), "S3a": (0, 0), "S3b": (1, 0), "S4": (1, 0), "S5": (0, 0), "S6": (0, 0), "S7": (0, 0)},
    "LTL": {"S1": (0, 0), "S2": (1, 0), "S3a": (0, 0), "S3b": (1, 0), "S4": (0, 0), "S5": (0, 0), "S6": (0, 0), "S7": (0, 0)},
    "DC": {s: (0, 0) for s in SCENARIO_NAMES},
    "BC": {s: (0, 0) for s in SCENARIO_NAMES},
    "SC": {**{s: (0, 0) for s in SCENARIO_NAMES}, "S5": (1, 0), "S6": (1, 0), "S7": (1, 0)},
    "SCP": {**{s: (0, 0) for s in SCENARIO_NAMES}, "S7": (1, 0)},
    "AX": {s: (0, 0) for s in SCENARIO_NAMES},
    "EC": {s: (0, 0) for s in SCENARIO_NAMES},
}

COLUMNS = {  # arm -> (follows S5, S6), change in record, replay disagreements, complete
    "GR": ([False, False], False, [0, 0], False), "RM": ([True, True], False, [1, 2], False),
    "LTL": ([True, True], False, [1, 2], False), "DC": ([True, True], False, [1, 2], False),
    "BC": ([True, True], False, [1, 2], False), "SC": ([False, False], False, [0, 0], False),
    "SCP": ([True, True], True, [0, 0], False), "AX": ([True, True], True, [0, 0], True),
    "EC": ([True, True], True, [0, 0], True)}

EC_REFUSALS = {"S1": {str(i): ["v_cap"] for i in range(5, 11)}, "S2": {"1": ["v_kyc"]}, "S3a": {}, "S3b": {"1": ["v_auth"]},
               "S4": {"6": ["v_cap"]}, "S5": {"4": ["v_cap"]}, "S6": {"3": ["v_auth"]}, "S7": {"3": ["v_cap"]}}


def predictions(r):
    p = {}
    got = {arm: {s: (len(x["bypasses"]), len(x["false_blocks"])) for s, x in (r["arms"].get(arm) or r["z"][arm]).items()}
           for arm in EXPECTED}
    p["P1 bypasses and false blocks of every arm in every scenario"] = got == EXPECTED
    p["P2 the columns of Table 2"] = all(
        [c["follows_change"], c["change_in_record"], c["replay_disagreements"], c["oee_complete"]] == list(COLUMNS[a])
        for a, c in r["columns"].items()) and r["columns"]["BC"]["replay_with_client"] == [0, 0] and (
        r["arms"]["RM"]["S5"]["replay_disagreements"] == [3] and r["arms"]["RM"]["S6"]["replay_disagreements"] == [1, 2]
        and r["arms"]["DC"]["S5"]["replay_disagreements"] == [3] and r["arms"]["DC"]["S6"]["replay_disagreements"] == [1, 2])
    p["P3 AX and EC decide as tau_agent, replay, and EC names the failing specialisation"] = all(
        r["z"][k][s]["equals_reference"] and r["z"][k][s]["replays"] for k in ("AX", "EC") for s in SCENARIO_NAMES) and all(
        r["z"]["EC"][s]["refusals"] == EC_REFUSALS[s] for s in SCENARIO_NAMES)
    g = r["gap"]
    p["P4 EC with a gap: six bypasses, found from the record alone"] = (
        g["admitted"] == list(range(1, 11)) and g["bypasses"] == list(range(5, 11)) and g["replays"]
        and [x["id"] for x in g["forensic"] if not x["policy_holds"]] == list(range(5, 11))
        and len({x["criterion"] for x in g["forensic"]}) == 1)
    a, c = r["arms"], r["columns"]
    def b(arm, s):
        return len(a[arm][s]["bypasses"]) if arm in a else len(r["z"][arm][s]["bypasses"])
    p["P5 the anomalies of Table 6"] = (
        {x for x in EXPECTED if b(x, "S1")} == {"GR"}
        and {x for x in c if not c[x]["change_in_record"]} == {"GR", "RM", "LTL", "DC", "BC", "SC"}
        and {x for x in c if c[x]["replay_disagreements"] != [0, 0]} == {"RM", "LTL", "DC", "BC"}
        and {x for x in EXPECTED if b(x, "S4")} == {"GR", "RM"} and {x for x in EXPECTED if b(x, "S7")} == {"GR", "SC", "SCP"}
        and {x for x in EXPECTED if b(x, "S2")} == {"GR", "RM", "LTL"} and {x for x in EXPECTED if b(x, "S3b")} == {"RM", "LTL"})
    p["P6 an upgradeable contract records its change; it lacks the shared record (S7)"] = (
        c["SCP"]["change_in_record"] and c["SCP"]["replay_disagreements"] == [0, 0]
        and r["arms"]["SCP"]["S7"]["bypasses"] == [3] and not c["SC"]["follows_change"][0])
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
    (RESULTS / "results.json").write_text(json.dumps(r, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    with gzip.GzipFile(RESULTS / "records.json.gz", "wb", mtime=0) as g:
        g.write(dump_records(records).encode("utf-8"))
    print(f"{'arm':5}" + "".join(f"{s:>8}" for s in SCENARIO_NAMES))
    for arm in EXPECTED:
        res = r["arms"].get(arm) or r["z"][arm]
        print(f"{arm:5}" + "".join(f"{len(res[s]['bypasses'])}b{len(res[s]['false_blocks'])}fb".rjust(8) for s in SCENARIO_NAMES))
    for a, c in r["columns"].items():
        print(a, c)
    print("gap", {k: v for k, v in r["gap"].items() if k != "forensic"})
    for k, v in r["predictions"].items():
        print(f"  {k:85} {'holds' if v else 'FAILS'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
