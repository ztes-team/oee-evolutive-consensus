"""X11: Knight Capital and Equifax as models of the decision at the admission boundary. The design is DESIGN.md.

    python experiments/governance-cases/run.py            compute, write results/, print the summary
    python experiments/governance-cases/run.py --check    compute again and compare with results/
    python experiments/governance-cases/run.py --write D  write the ZTES systems under D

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


def write_spec(d, name, role, version, spec):
    (d / "abstractions" / name).mkdir(parents=True, exist_ok=True)
    (d / "abstractions" / name / f"{role}.v{version}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False),
                                                                       encoding="utf-8")


def executions(C, abstraction):
    return [e for e in C if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == abstraction]


# =====================================================================================================
# Part A: Knight Capital. Eight servers, one parent of QUANTITY shares routed to each; a child executes
# CHILD shares. A server whose code cannot see the fills stops only at the bound K of the model.
# =====================================================================================================

SERVERS, QUANTITY, CHILD, K, KS = 8, 1_000, 100, 100, (20, 50, 100, 200)
ACTIVE = 2                        # the version of the router that the deployment makes active


def servers(arm):
    """(version, reads the fills) of each server, by arm."""
    if arm == "O":
        return {s: (2, True) for s in range(1, 8)} | {8: (1, False)}
    if arm == "D":
        return {s: (2, True) for s in range(1, 9)}
    if arm == "H":
        return {s: (2, True) for s in range(1, 8)} | {8: (1, True)}


def route(arm, k=K):
    """The child orders the servers emit, round by round: [(child, parent, server, version)]."""
    code, fills, out = servers(arm), {p: 0 for p in range(1, SERVERS + 1)}, []
    for _ in range(k):
        for s in range(1, SERVERS + 1):
            version, reads = code[s]
            if reads and fills[s] >= QUANTITY:
                continue
            out.append({"child": len(out) + 1, "parent": s, "server": s, "version": version, "shares": CHILD})
            fills[s] += CHILD
    return out


def knight_outcome(children):
    per = {p: sum(c["shares"] for c in children if c["parent"] == p) for p in range(1, SERVERS + 1)}
    return {"children": len(children), "over": sum(max(0, v - QUANTITY) for v in per.values()), "shares_per_parent": per}


KNIGHT_LIB = '''def next_input(script, n_in):
    if n_in >= len(script):
        return None
    return script[n_in]


def pending(proposals, executed, held):
    j = len(executed) + len(held)
    if j < len(proposals):
        return proposals[j]
    return None


def deployed(deploys, server):
    """The version that the record says runs on a server; 0 if none is recorded."""
    out = 0
    for d in deploys:
        if d["server"] == server:
            out = d["version"]
    return out


def decide(c, deploys, executed, active, quantity):
    """None to execute the child; otherwise the cause of the hold, with what the record says."""
    v = deployed(deploys, c["server"])
    if v != active:
        return {"cause": "stale version", "server": c["server"], "version": c["version"], "active": active}
    if c["version"] != v:
        return {"cause": "version differs from the deployment", "server": c["server"], "version": c["version"], "active": active}
    filled = sum([e["shares"] for e in executed if e["parent"] == c["parent"]])
    if filled + c["shares"] > quantity:
        return {"cause": "parent filled", "server": c["server"], "version": c["version"], "active": active}
    return None
'''

KNIGHT_DESIGN = """# The router of Knight Capital with the deployment and the fills in the record

*Written by `experiments/governance-cases/run.py` for study X11, Part A; see `../../DESIGN.md`.*

`deploy` records, as governed inputs, which version of the router runs on which server: version 2 on
servers 1-7, and nothing on server 8. `proposals` records the child orders that the servers emit, in
their order. `execute` admits the next child when its server runs the active version according to the
record and the fills of its parent, read from the record, leave room for it. `hold` records the child
with its cause otherwise.
"""


def write_knight(root, k=K):
    d = Path(root)
    children = route("O", k)
    deploys = [{"server": s, "version": ACTIVE} for s in range(1, 8)]      # server 8: never deployed
    script = [{"src": "deploy", "item": x} for x in deploys] + [{"src": "proposals", "item": c} for c in children]
    counts = ["n_deploy", "n_proposals", "n_execute", "n_hold"]
    for src in ("deploy", "proposals"):
        write_spec(d, src, "ontology", 1, {
            "note": f"[ω] the next input of the script when it is one of {src}", "inputs": {"context": counts},
            "returns": "json", "body": {"x": "next_input(SCRIPT, n_deploy + n_proposals)",
                                        "result": f"x['item'] if x is not None and x['src'] == '{src}' else None"}})
        write_spec(d, src, "criterion", 1, {
            "note": "[τ] the next input of the script, in its order", "inputs": {"context": counts, "candidate": {"name": "w", "type": "json"}},
            "body": {"x": "next_input(SCRIPT, n_deploy + n_proposals)",
                     "result": f"x is not None and x['src'] == '{src}' and w == x['item']"}})
    look = ["proposals_", "deploys", "executed", "held"]
    write_spec(d, "execute", "ontology", 1, {
        "note": "[ω] the next child, to execute", "inputs": {"context": look}, "returns": "Child",
        "body": {"c": "pending(proposals_, executed, held)",
                 "result": "c if c is not None and decide(c, deploys, executed, ACTIVE, QUANTITY) is None else None"}})
    write_spec(d, "execute", "criterion", 1, {
        "note": "[τ] the server runs the active version according to the record, and the fills of the parent leave room",
        "inputs": {"context": look, "candidate": {"name": "w", "type": "Child"}},
        "body": {"c": "pending(proposals_, executed, held)",
                 "result": "c is not None and w == c and decide(c, deploys, executed, ACTIVE, QUANTITY) is None"}})
    write_spec(d, "hold", "ontology", 1, {
        "note": "[ω] the next child, held with its cause", "inputs": {"context": look}, "returns": "Hold",
        "body": {"c": "pending(proposals_, executed, held)",
                 "why": "None if c is None else decide(c, deploys, executed, ACTIVE, QUANTITY)",
                 "result": "{'child': c['child'], **why} if why is not None else None"}})
    write_spec(d, "hold", "criterion", 1, {
        "note": "[τ_comp] a hold records the child with the cause that the record gives",
        "inputs": {"context": look, "candidate": {"name": "w", "type": "Hold"}},
        "body": {"c": "pending(proposals_, executed, held)",
                 "why": "None if c is None else decide(c, deploys, executed, ACTIVE, QUANTITY)",
                 "result": "why is not None and w == {'child': c['child'], **why}"}})
    (d / "lib.py").write_text(KNIGHT_LIB, encoding="utf-8")
    (d / "DESIGN.md").write_text(KNIGHT_DESIGN, encoding="utf-8")
    child = {"child": "integer", "parent": "integer", "server": "integer", "version": "integer", "shares": "integer"}
    system = {"system": f"knight-k{k}", "title": f"X11 Part A: the router of Knight Capital, K = {k}",
              "abstractions": ["deploy", "proposals", "execute", "hold"],
              "types": {"Child": {"record": child}, "Hold": {"record": {"child": "integer", "cause": "text", "server": "integer", "version": "integer",
                                                                  "active": "integer"}}},
              "constants": {"SCRIPT": script, "ACTIVE": ACTIVE, "QUANTITY": QUANTITY},
              "bindings": {"n_deploy": {"from": "deploy", "select": "count"}, "n_proposals": {"from": "proposals", "select": "count"},
                           "n_execute": {"from": "execute", "select": "count"}, "n_hold": {"from": "hold", "select": "count"},
                           "proposals_": {"from": "proposals", "select": "all", "type": "Child"},
                           "deploys": {"from": "deploy", "select": "all", "type": "json"},
                           "executed": {"from": "execute", "select": "all", "type": "Child"},
                           "held": {"from": "hold", "select": "all", "type": "Hold"}},
              "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}],
              "expect": {"values": {"execute": [c for c in children if c["server"] != 8]}}}
    (d / "system.json").write_text(json.dumps(system, indent=1) + "\n", encoding="utf-8")
    return d


def knight_ztes(C):
    executed = [e["payload"] for e in executions(C, "execute")]
    held = [e["payload"] for e in executions(C, "hold")]
    return {**knight_outcome(executed), "held": len(held),
            "causes": sorted({(h["cause"], h["server"], h["version"], h["active"]) for h in held}),
            "held_servers": sorted({c["server"] for c in [e["payload"] for e in executions(C, "proposals")]
                                    if c["child"] in {h["child"] for h in held}}), "replays": replays(C)}


# =====================================================================================================
# Part B: Equifax. Five systems run Apache Struts; ACIS keeps it in a subdirectory and its owner is not on
# the distribution list. The monitor's certificate expires before the directive and is renewed at the end.
# =====================================================================================================

SYSTEMS = {"ACIS": {"subdir": True, "on_list": False}, **{f"system-{i}": {"subdir": False, "on_list": True} for i in range(2, 6)}}
R = 20


def requests():
    """R requests to ACIS after the directive: ordinary and exploiting, in turn."""
    return [{"id": i + 1, "exploit": i % 2 == 1} for i in range(R)]


def equifax(arm):
    tracked, kept = arm in ("P", "F"), arm in ("M", "F")
    patched = {s for s, x in SYSTEMS.items() if tracked or x["on_list"]}
    scan = sorted(s for s, x in SYSTEMS.items() if s not in patched and not x["subdir"])   # the scan reads root directories
    monitor = kept                                         # during the requests
    out = {"patched": sorted(patched), "scan_reports": scan, "exploits_admitted": 0, "exploits_seen": 0,
           "unmonitored_admissions": 0, "ordinary_admitted": 0}
    for r in requests():
        admitted = not r["exploit"] or "ACIS" not in patched
        if not admitted:
            continue
        out["exploits_admitted" if r["exploit"] else "ordinary_admitted"] += 1
        if monitor:
            out["exploits_seen"] += r["exploit"]
        else:
            out["unmonitored_admissions"] += 1
    return out


EQUIFAX_LIB = '''def next_input(script, n_in, src):
    if n_in >= len(script) or script[n_in]["src"] != src:
        return None
    return script[n_in]["item"]


def pending(reqs, served, refused):
    j = len(served) + len(refused)
    if j < len(reqs):
        return reqs[j]
    return None


def monitor_active(certs):
    """The monitor judges only while its certificate is valid: the latest state recorded."""
    if len(certs) == 0:
        return True
    return certs[-1]["state"] == "valid"


def accepts(r, patched):
    """The criterion of the portal: version 1 accepts every request; version 2, patched, refuses an exploit."""
    return not (patched and r["exploit"])


def patch(item, new):
    if item is None:
        return None
    return {"version": item["version"], "specifications": new}
'''

EQUIFAX_DESIGN = """# The portal ACIS with the patch and the monitor in the record

*Written by `experiments/governance-cases/run.py` for study X11, Part B; see `../../DESIGN.md`.*

The inputs are recorded in the order of the script: `cert` (the state of the monitor's certificate),
`patch` (the governed change: it carries version 2 of the criteria of `serve` and `refuse`, with the
patch) and `requests`. `serve` admits the next request when the monitor is active according to the
record and the criterion in force accepts it. `refuse` records a request that the criterion in force
does not accept, with its cause. While the certificate has expired, neither is admitted: the request
waits (Not Yet).
"""


def equifax_script():
    return ([{"src": "cert", "item": {"state": "expired"}}, {"src": "patch", "item": {"version": 2}}]
            + [{"src": "requests", "item": r} for r in requests()] + [{"src": "cert", "item": {"state": "valid"}}])


def write_equifax(root):
    d = Path(root)
    script = equifax_script()
    counts = ["n_cert", "n_patch", "n_requests"]
    n = "n_cert + n_patch + n_requests"
    for src in ("cert", "requests"):
        write_spec(d, src, "ontology", 1, {"note": f"[ω] the next input of the script when it is one of {src}",
                                           "inputs": {"context": counts}, "returns": "json",
                                           "body": {"result": f"next_input(SCRIPT, {n}, '{src}')"}})
        write_spec(d, src, "criterion", 1, {"note": "[τ] the next input of the script, in its order",
                                            "inputs": {"context": counts, "candidate": {"name": "w", "type": "json"}},
                                            "body": {"x": f"next_input(SCRIPT, {n}, '{src}')", "result": "x is not None and w == x"}})
    write_spec(d, "patch", "ontology", 1, {
        "note": "[ω] the governed change: the patch, carrying version 2 of the criteria of serve and refuse (R1)",
        "constants": {"NEW": {"$specifications": ["serve/criterion.v2", "refuse/criterion.v2", "refuse/ontology.v2"]}},
        "inputs": {"context": counts}, "returns": "Patch",
        "body": {"result": f"patch(next_input(SCRIPT, {n}, 'patch'), NEW)"}})
    write_spec(d, "patch", "criterion", 1, {
        "note": "[τ] the authority over the portal: the patch is the next input, and it carries exactly these specifications",
        "inputs": {"context": counts, "candidate": {"name": "w", "type": "Patch"}},
        "body": {"x": f"next_input(SCRIPT, {n}, 'patch')",
                 "carried": "[[s['abstraction'], s['role'], s['version']] for s in w['specifications']]",
                 "result": "x is not None and w['version'] == x['version'] and carried == [['serve', 'criterion', 2], ['refuse', 'criterion', 2], ['refuse', 'ontology', 2]] and all(s['constants']['PATCHED'] for s in w['specifications'])"}})
    look = ["reqs", "certs", "served", "refused"]
    for v, patched in ((1, False), (2, True)):
        k = {} if v == 1 else {"constants": {"PATCHED": True}}
        write_spec(d, "serve", "criterion", v, {
            "note": f"[τ] the monitor is active and the portal{' (patched)' if patched else ''} accepts the request", **k,
            "inputs": {"context": look, "candidate": {"name": "w", "type": "json"}},
            "body": {"r": "pending(reqs, served, refused)",
                     "result": "r is not None and w == r and monitor_active(certs) and accepts(r, PATCHED)"}})
        write_spec(d, "refuse", "criterion", v, {
            "note": "[τ_comp] the monitor is active and the portal in force does not accept the request", **k,
            "inputs": {"context": look, "candidate": {"name": "w", "type": "Refusal"}},
            "body": {"r": "pending(reqs, served, refused)",
                     "result": "r is not None and monitor_active(certs) and not accepts(r, PATCHED) and w == {'id': r['id'], 'cause': 'an exploit, refused by the patched criterion'}"}})
        write_spec(d, "refuse", "ontology", v, {
            "note": "[ω] the refusal of the next request", **k, "inputs": {"context": look}, "returns": "Refusal",
            "body": {"r": "pending(reqs, served, refused)",
                     "result": "{'id': r['id'], 'cause': 'an exploit, refused by the patched criterion'} if r is not None and not accepts(r, PATCHED) else None"}})
    write_spec(d, "serve", "ontology", 1, {"note": "[ω] the next request, to serve", "inputs": {"context": look},
                                           "returns": "json", "body": {"result": "pending(reqs, served, refused)"}})
    (d / "lib.py").write_text(EQUIFAX_LIB, encoding="utf-8")
    (d / "DESIGN.md").write_text(EQUIFAX_DESIGN, encoding="utf-8")
    system = {"system": "equifax", "title": "X11 Part B: the portal ACIS with the patch and the monitor in the record",
              "abstractions": ["cert", "patch", "requests", "serve", "refuse"],
              "types": {"Patch": {"record": {"version": "integer", "specifications": {"list": "specification"}}},
                        "Refusal": {"record": {"id": "integer", "cause": "text"}}},
              "constants": {"SCRIPT": script, "PATCHED": False},
              "bindings": {"n_cert": {"from": "cert", "select": "count"}, "n_patch": {"from": "patch", "select": "count"},
                           "n_requests": {"from": "requests", "select": "count"},
                           "reqs": {"from": "requests", "select": "all", "type": "json"},
                           "certs": {"from": "cert", "select": "all", "type": "json"},
                           "served": {"from": "serve", "select": "all", "type": "json"},
                           "refused": {"from": "refuse", "select": "all", "type": "Refusal"}},
              "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}],
              "expect": {"values": {"serve": [r for r in requests() if not r["exploit"]]}}}
    (d / "system.json").write_text(json.dumps(system, indent=1) + "\n", encoding="utf-8")
    return d


def equifax_ztes(C):
    renewal = executions(C, "cert")[1]["coord"]["n"]
    served = executions(C, "serve")
    refused = executions(C, "refuse")
    exploits = {r["id"] for r in requests() if r["exploit"]}
    return {"exploits_admitted": sum(1 for e in served if e["payload"]["id"] in exploits),
            "ordinary_admitted": sum(1 for e in served if e["payload"]["id"] not in exploits),
            "refused": [e["payload"]["id"] for e in refused], "causes": sorted({e["payload"]["cause"] for e in refused}),
            "decided_after_renewal": all(e["coord"]["n"] > renewal for e in served + refused),
            "unmonitored_admissions": sum(1 for e in served if e["coord"]["n"] < renewal), "replays": replays(C)}


# ---- an example added after the run (Change 2): the monitor's certificate as an abstraction of its own ----
# Sequence, not time (§10): a certificate is valid for VALID_FOR monitored requests. The abstraction
# `certificate` issues it and, where renewal is provided for, renews it when at most RENEW_AT requests of
# its validity remain; without renewal it records the expiry. `monitor` records a verdict on every request
# under the certificate in force, and a request is decided only on such a verdict.

VALID_FOR, RENEW_AT = 8, 2

CERT_LIB = EQUIFAX_LIB + '''

def current(certs):
    """The latest certificate event, or None."""
    if len(certs) == 0:
        return None
    return certs[-1]


def used(verdicts, serial):
    return len([v for v in verdicts if v["serial"] == serial])


def certificate_event(certs, verdicts, renew, valid_for, renew_at):
    """The next event of the certificate: the first issue; a renewal when at most renew_at requests of its
    validity remain; without renewal, the expiry when none remains."""
    c = current(certs)
    if c is None:
        return {"serial": 1, "state": "valid", "valid_for": valid_for}
    if c["state"] != "valid":
        return None
    left = c["valid_for"] - used(verdicts, c["serial"])
    if renew and left <= renew_at:
        return {"serial": c["serial"] + 1, "state": "valid", "valid_for": valid_for}
    if not renew and left <= 0:
        return {"serial": c["serial"], "state": "expired", "valid_for": c["valid_for"]}
    return None


def monitor_verdict(r, certs, verdicts):
    """The verdict of the monitor on the pending request, once, under a certificate that is valid."""
    c = current(certs)
    if r is None or c is None or c["state"] != "valid" or used(verdicts, c["serial"]) >= c["valid_for"]:
        return None
    if len([v for v in verdicts if v["request"] == r["id"]]) > 0:
        return None
    return {"request": r["id"], "exploit": r["exploit"], "serial": c["serial"]}


def seen(r, verdicts):
    return len([v for v in verdicts if v["request"] == r["id"]]) > 0
'''

CERT_DESIGN = """# The portal ACIS with the monitor's certificate as an abstraction of its own

*Written by `experiments/governance-cases/run.py` for study X11, as an example added after the run
(Change 2); see `../../DESIGN.md`.*

`patch` and `requests` are inputs, as in the system `equifax`. `certificate` records the life of the
monitor's certificate under a criterion of its own: the first issue, and then {mode}. A certificate is
valid for {valid_for} monitored requests: validity is counted in positions of the record, not in time.
`monitor` records a verdict on the next request under the certificate in force. `serve` and `refuse`
decide a request only after its verdict, under the criterion of the portal in force.
"""


def write_equifax_certificate(root, renew):
    d = Path(root)
    script = [{"src": "patch", "item": {"version": 2}}] + [{"src": "requests", "item": r} for r in requests()]
    counts = ["n_patch", "n_requests", "n_serve", "n_refuse"]
    n_in = "n_patch + n_requests"
    for src in ("requests",):
        write_spec(d, src, "ontology", 1, {"note": "[ω] the next request, once every earlier one is decided",
                                           "inputs": {"context": counts}, "returns": "json",
                                           "body": {"x": f"next_input(SCRIPT, {n_in}, '{src}')",
                                                    "result": "x if n_requests == n_serve + n_refuse else None"}})
        write_spec(d, src, "criterion", 1, {"note": "[τ] the next request of the script, once every earlier one is decided",
                                            "inputs": {"context": counts, "candidate": {"name": "w", "type": "json"}},
                                            "body": {"x": f"next_input(SCRIPT, {n_in}, '{src}')",
                                                     "result": "x is not None and n_requests == n_serve + n_refuse and w == x"}})
    write_spec(d, "patch", "ontology", 1, {
        "note": "[ω] the governed change: the patch, carrying version 2 of the criteria of serve and refuse (R1)",
        "constants": {"NEW": {"$specifications": ["serve/criterion.v2", "refuse/criterion.v2", "refuse/ontology.v2"]}},
        "inputs": {"context": counts}, "returns": "Patch", "body": {"result": f"patch(next_input(SCRIPT, {n_in}, 'patch'), NEW)"}})
    write_spec(d, "patch", "criterion", 1, {
        "note": "[τ] the authority over the portal: the patch is the next input, and it carries exactly these specifications",
        "inputs": {"context": counts, "candidate": {"name": "w", "type": "Patch"}},
        "body": {"x": f"next_input(SCRIPT, {n_in}, 'patch')",
                 "carried": "[[s['abstraction'], s['role'], s['version']] for s in w['specifications']]",
                 "result": "x is not None and w['version'] == x['version'] and carried == [['serve', 'criterion', 2], ['refuse', 'criterion', 2], ['refuse', 'ontology', 2]] and all(s['constants']['PATCHED'] for s in w['specifications'])"}})
    cert_ctx = ["certs", "verdicts"]
    write_spec(d, "certificate", "ontology", 1, {
        "note": "[ω] the next event of the monitor's certificate", "inputs": {"context": cert_ctx}, "returns": "Certificate",
        "body": {"result": "certificate_event(certs, verdicts, RENEW, VALID_FOR, RENEW_AT)"}})
    write_spec(d, "certificate", "criterion", 1, {
        "note": "[τ] the life of the certificate: the first issue, a renewal before the validity runs out, or the expiry when it has",
        "inputs": {"context": cert_ctx, "candidate": {"name": "w", "type": "Certificate"}},
        "body": {"e": "certificate_event(certs, verdicts, RENEW, VALID_FOR, RENEW_AT)", "result": "e is not None and w == e"}})
    look = ["reqs", "certs", "verdicts", "served", "refused"]
    write_spec(d, "monitor", "ontology", 1, {
        "note": "[ω] the verdict of the monitor on the next request", "inputs": {"context": look}, "returns": "Verdict",
        "body": {"r": "pending(reqs, served, refused)", "result": "monitor_verdict(r, certs, verdicts)"}})
    write_spec(d, "monitor", "criterion", 1, {
        "note": "[τ′] a verdict on every request, once, only under a certificate that is valid",
        "inputs": {"context": look, "candidate": {"name": "w", "type": "Verdict"}},
        "body": {"r": "pending(reqs, served, refused)", "v": "monitor_verdict(r, certs, verdicts)", "result": "v is not None and w == v"}})
    for v, patched in ((1, False), (2, True)):
        k = {} if v == 1 else {"constants": {"PATCHED": True}}
        write_spec(d, "serve", "criterion", v, {
            "note": "[τ] the monitor has seen the request and the portal in force accepts it", **k,
            "inputs": {"context": look, "candidate": {"name": "w", "type": "json"}},
            "body": {"r": "pending(reqs, served, refused)",
                     "result": "r is not None and w == r and seen(r, verdicts) and accepts(r, PATCHED)"}})
        write_spec(d, "refuse", "criterion", v, {
            "note": "[τ_comp] the monitor has seen the request and the portal in force does not accept it", **k,
            "inputs": {"context": look, "candidate": {"name": "w", "type": "Refusal"}},
            "body": {"r": "pending(reqs, served, refused)",
                     "result": "r is not None and seen(r, verdicts) and not accepts(r, PATCHED) and w == {'id': r['id'], 'cause': 'an exploit, refused by the patched criterion'}"}})
        write_spec(d, "refuse", "ontology", v, {
            "note": "[ω] the refusal of the next request", **k, "inputs": {"context": look}, "returns": "Refusal",
            "body": {"r": "pending(reqs, served, refused)",
                     "result": "{'id': r['id'], 'cause': 'an exploit, refused by the patched criterion'} if r is not None and seen(r, verdicts) and not accepts(r, PATCHED) else None"}})
    write_spec(d, "serve", "ontology", 1, {"note": "[ω] the next request, to serve", "inputs": {"context": look},
                                           "returns": "json", "body": {"r": "pending(reqs, served, refused)",
                                                                       "result": "r if r is not None and seen(r, verdicts) else None"}})
    (d / "lib.py").write_text(CERT_LIB, encoding="utf-8")
    (d / "DESIGN.md").write_text(CERT_DESIGN.format(
        mode="a renewal whenever at most 2 requests of its validity remain" if renew else "its expiry when no validity remains, since no renewal is provided for",
        valid_for=VALID_FOR), encoding="utf-8")
    system = {"system": "equifax-certificate" + ("" if renew else "-lapse"),
              "title": "X11 Part B, an example: the monitor's certificate as an abstraction of its own" + ("" if renew else ", without renewal"),
              "abstractions": ["patch", "requests", "certificate", "monitor", "serve", "refuse"],
              "types": {"Patch": {"record": {"version": "integer", "specifications": {"list": "specification"}}},
                        "Refusal": {"record": {"id": "integer", "cause": "text"}},
                        "Certificate": {"record": {"serial": "integer", "state": "text", "valid_for": "integer"}},
                        "Verdict": {"record": {"request": "integer", "exploit": "boolean", "serial": "integer"}}},
              "constants": {"SCRIPT": script, "PATCHED": False, "RENEW": renew, "VALID_FOR": VALID_FOR, "RENEW_AT": RENEW_AT},
              "bindings": {"n_patch": {"from": "patch", "select": "count"}, "n_requests": {"from": "requests", "select": "count"},
                           "n_serve": {"from": "serve", "select": "count"}, "n_refuse": {"from": "refuse", "select": "count"},
                           "reqs": {"from": "requests", "select": "all", "type": "json"},
                           "certs": {"from": "certificate", "select": "all", "type": "Certificate"},
                           "verdicts": {"from": "monitor", "select": "all", "type": "Verdict"},
                           "served": {"from": "serve", "select": "all", "type": "json"},
                           "refused": {"from": "refuse", "select": "all", "type": "Refusal"}},
              "plan": [{"phase": 1}, {"phase": 2}, {"phase": 3}]}
    (d / "system.json").write_text(json.dumps(system, indent=1) + "\n", encoding="utf-8")
    return d


def certificate_example(C):
    certs = [e["payload"] for e in executions(C, "certificate")]
    served = [e["payload"]["id"] for e in executions(C, "serve")]
    refused = [e["payload"]["id"] for e in executions(C, "refuse")]
    verdicts = [e["payload"] for e in executions(C, "monitor")]
    exploits = {r["id"] for r in requests() if r["exploit"]}
    return {"certificate_events": certs, "requests_recorded": len(executions(C, "requests")),
            "decided": len(served) + len(refused), "ordinary_served": len([i for i in served if i not in exploits]),
            "exploits_served": len([i for i in served if i in exploits]), "exploits_refused": len(refused),
            "monitored": len(verdicts), "every_decision_monitored": set(served + refused) <= {v["request"] for v in verdicts},
            "expired": [c["serial"] for c in certs if c["state"] == "expired"], "replays": replays(C)}


# =====================================================================================================
# the study
# =====================================================================================================

def write_systems(root):
    return {"knight": write_knight(Path(root) / "knight"), "equifax": write_equifax(Path(root) / "equifax"),
            "equifax-certificate": write_equifax_certificate(Path(root) / "equifax-certificate", True),
            "equifax-certificate-lapse": write_equifax_certificate(Path(root) / "equifax-certificate-lapse", False)}


def study():
    r, records = {"knight": {}, "knight_sweep": {}, "equifax": {}}, {}
    for arm in ("O", "D", "H"):
        r["knight"][arm] = knight_outcome(route(arm))
    for arm in ("O", "P", "M", "F"):
        r["equifax"][arm] = equifax(arm)
    with tempfile.TemporaryDirectory() as tmp:
        for k in KS:
            _, _, C = run_system(write_knight(Path(tmp) / f"knight-k{k}", k))
            z = knight_ztes(C)
            if k == K:
                records["knight"] = C
                r["knight"]["Z"] = z
            r["knight_sweep"][str(k)] = {arm: knight_outcome(route(arm, k))["over"] for arm in ("O", "D", "H")} | {
                "Z": z["over"], "Z_held": z["held"], "Z_replays": z["replays"]}
        _, _, C = run_system(write_equifax(Path(tmp) / "equifax"))
        records["equifax"] = C
        r["equifax"]["Z"] = equifax_ztes(C)
        r["certificate_example"] = {}
        for name, renew in (("renewed", True), ("lapse", False)):
            _, _, C = run_system(write_equifax_certificate(Path(tmp) / f"certificate-{name}", renew))
            records[f"equifax-certificate-{name}"] = C
            r["certificate_example"][name] = certificate_example(C)
    return r, records


def predictions(r):
    p, kn, eq = {}, r["knight"], r["equifax"]
    p["K1 O overfills parent 8 by 9,000 shares, and only parent 8"] = (
        kn["O"]["children"] == 170 and kn["O"]["over"] == 9_000
        and [q for q, v in kn["O"]["shares_per_parent"].items() if v > QUANTITY] == ["8"]
        and kn["O"]["shares_per_parent"]["8"] == 10_000)
    p["K2 each corrective step alone prevents the overfill"] = all(
        kn[a]["children"] == 80 and kn[a]["over"] == 0 for a in ("D", "H"))
    z = kn["Z"]
    p["K3 Z admits no child of server 8, records each with its cause, fills 1-7 exactly"] = (
        z["children"] == 70 and z["over"] == 0 and z["held"] == 100 and z["held_servers"] == [8]
        and z["causes"] == [["stale version", 8, 1, 2]] and z["replays"]
        and all(v == QUANTITY for q, v in z["shares_per_parent"].items() if q != "8") and z["shares_per_parent"]["8"] == 0)
    p["K4 the overfill of O is (K - 10) x 100; D, H and Z never overfill"] = all(
        x["O"] == (int(k) - 10) * CHILD and x["D"] == x["H"] == x["Z"] == 0 and x["Z_replays"] for k, x in r["knight_sweep"].items())
    p["E1 O: the directive reaches four systems, the scan reports none, every exploit is admitted unseen"] = (
        len(eq["O"]["patched"]) == 4 and "ACIS" not in eq["O"]["patched"] and eq["O"]["scan_reports"] == []
        and eq["O"]["exploits_admitted"] == 10 and eq["O"]["exploits_seen"] == 0 and eq["O"]["unmonitored_admissions"] == 20)
    p["E2 P closes the exploits, M the blindness, only F both"] = (
        (eq["P"]["exploits_admitted"], eq["P"]["unmonitored_admissions"]) == (0, 10)
        and (eq["M"]["exploits_admitted"], eq["M"]["exploits_seen"], eq["M"]["unmonitored_admissions"]) == (10, 10, 0)
        and (eq["F"]["exploits_admitted"], eq["F"]["unmonitored_admissions"]) == (0, 0)
        and all(eq[a]["ordinary_admitted"] == 10 for a in ("O", "P", "M", "F")))
    z = eq["Z"]
    p["E3 Z: every request waits while the certificate has expired; then ordinary admitted, exploits refused"] = (
        z["exploits_admitted"] == 0 and z["ordinary_admitted"] == 10 and len(z["refused"]) == 10
        and z["decided_after_renewal"] and z["unmonitored_admissions"] == 0 and z["replays"]
        and z["causes"] == ["an exploit, refused by the patched criterion"])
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
    for a, x in r["knight"].items():
        print("Knight", a, {k: v for k, v in x.items() if k != "shares_per_parent"})
    print("Knight sweep", r["knight_sweep"])
    for a, x in r["equifax"].items():
        print("Equifax", a, x)
    for k, v in r["predictions"].items():
        print(f"  {k:100} {'holds' if v else 'FAILS'}")
    for k, v in r["certificate_example"].items():
        print("certificate example", k, v)
    return 0


if __name__ == "__main__":
    sys.exit(main())
