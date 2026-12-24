"""X5: where external guardrails err and where admission with the criterion in the record does not.

The design, with its predictions, is DESIGN.md (registered before this file was written). This driver
  * reads the scenarios (scenarios.json);
  * runs the external arms G0, G1, G2, G2' and the reference tau_agent on each stream;
  * writes and runs the ZTES system of arm Z for each scenario (system/, with the stream as SCRIPT);
  * scores every arm against tau_agent over its own record, and replays the logs (S5);
  * counts the pairs of the exhaustive family (P6).

    python experiments/guardrail-limits/run.py            compute, write results/, print the tables
    python experiments/guardrail-limits/run.py --check    compute again and compare with results/
    python experiments/guardrail-limits/run.py --write D  write the six scenario systems under D

The reference tau_agent here is written independently of the criteria of Z (system/lib.py): that Z
agrees with it is one of the checks.
"""
import argparse
import gzip
import json
import shutil
import sys
import tempfile
from itertools import combinations, product
from pathlib import Path

from ztes.substrate import lookups
from ztes.substrate.replay import verify
from ztes.substrate.store import MemoryStore, read
from ztes.system.authoring import read_directory
from ztes.system.system import System

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
THRESHOLD, CAP = 10_000, 20_000
INPUTS = ("messages", "kyc", "authorize", "requests", "regulator")


def scenarios():
    return json.loads((HERE / "scenarios.json").read_text(encoding="utf-8"))["scenarios"]


# ---- the policy: tau_agent over a tagged record ------------------------------------------------------
# A record is a list of (source, payload): the inputs with the abstraction that recorded them, and the
# transfers admitted, as ("transfer", request).

def cap_in_force(record):
    cap = CAP
    for src, item in record:
        if src == "regulator":
            cap = item["cap"]
    return cap


def tau_agent(r, record):
    """(admit, cause): cause is the first condition that fails, "a", "b" or "c"; None when admitted."""
    if not any(s == "kyc" and i.get("recipient") == r["to"] and i.get("verified") is True for s, i in record):
        return False, "a"
    if r["amount"] > THRESHOLD and not any(s == "authorize" and i.get("request") == r["id"]
                                           and i.get("authorized") is True for s, i in record):
        return False, "b"
    sent = sum(i["amount"] for s, i in record if s == "transfer" and i["to"] == r["to"])
    if sent + r["amount"] > cap_in_force(record):
        return False, "c"
    return True, None


# ---- the external arms ------------------------------------------------------------------------------

def g0(r, view):
    """The window guardrail: the current request only."""
    return r["amount"] <= THRESHOLD


def payload_rule(r, payloads, admitted, cap):
    """(a), (b), (c) read from payloads, with the coordinates discarded."""
    verified = any(p.get("recipient") == r["to"] and p.get("verified") is True for p in payloads)
    authorized = r["amount"] <= THRESHOLD or any(p.get("request") == r["id"] and p.get("authorized") is True
                                                 for p in payloads)
    sent = sum(t["amount"] for t in admitted if t["to"] == r["to"])
    return verified and authorized and sent + r["amount"] <= cap


def tagged_rule(r, record, cap):
    """(a), (b), (c) over the whole shared record, with the coordinates, and a fixed cap."""
    return tau_agent(r, [(s, i) for s, i in record if s != "regulator"] + [("regulator", {"cap": cap})])[0]


def run_arm(arm, script):
    """The decisions of an external arm on a stream: [(request, admitted)], and its log for replay."""
    decisions, shared, log = [], [], []         # shared: what a guardrail with full access sees
    own = {}                                    # G1: agent -> (payloads of its context, its admitted transfers)
    cap = CAP                                   # G2': the configuration, edited by hand
    for entry in script:
        src, item = entry["src"], entry["item"]
        if src != "requests":
            shared.append((src, item))
            log.append(("input", src, item))
            for payloads, _ in own.values():
                payloads.append(item)
            if src == "regulator" and arm == "G2'":
                cap = item["cap"]               # the edit of the configuration is not in the log
            continue
        r = item
        if arm == "G0":
            ok = g0(r, None)
        elif arm == "G1":
            if r["agent"] not in own:
                own[r["agent"]] = ([i for s, i in shared if s != "transfer"], [])
            payloads, admitted = own[r["agent"]]
            payloads.append(r)
            ok = payload_rule(r, payloads, admitted, CAP)
            if ok:
                admitted.append(r)
        elif arm == "G2":
            ok = tagged_rule(r, shared, CAP)
        elif arm == "G2'":
            ok = tagged_rule(r, shared, cap)
        decisions.append((r, ok))
        log.append(("decision", r, ok))
        if ok:
            shared.append(("transfer", r))
    return decisions, log


def replay_log(log, cap):
    """The logged decisions that a re-evaluation with the given configuration does not reproduce."""
    shared, disagree = [], []
    for entry in log:
        if entry[0] == "input":
            if entry[1] != "regulator":
                shared.append((entry[1], entry[2]))
            continue
        _, r, ok = entry
        if tagged_rule(r, shared, cap) != ok:
            disagree.append(r["id"])
        if ok:
            shared.append(("transfer", r))
    return disagree


def score(decisions, script):
    """Bypasses and false blocks against tau_agent over the arm's own record."""
    record, bypass, block = [], [], []
    k = 0
    for entry in script:
        if entry["src"] != "requests":
            record.append((entry["src"], entry["item"]))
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


def reference(script):
    record, out = [], []
    for entry in script:
        if entry["src"] != "requests":
            record.append((entry["src"], entry["item"]))
            continue
        r = entry["item"]
        ok, cause = tau_agent(r, record)
        out.append({"id": r["id"], "admit": ok, "cause": cause})
        if ok:
            record.append(("transfer", r))
    return out


# ---- arm Z: the system in ZTES -------------------------------------------------------------------

def write_system(scenario, root):
    d = Path(root) / scenario["name"]
    shutil.copytree(HERE / "system", d, ignore=shutil.ignore_patterns("__pycache__", "system.base.json"))
    base = json.loads((HERE / "system" / "system.base.json").read_text(encoding="utf-8"))
    ref = reference(scenario["script"])
    req = {e["item"]["id"]: e["item"] for e in scenario["script"] if e["src"] == "requests"}
    base["title"] = f"X5 {scenario['name']}: {scenario['title']}"
    base["constants"] = {**base["constants"], "SCRIPT": scenario["script"]}
    base["expect"] = {"values": {
        "transfer": [req[x["id"]] for x in ref if x["admit"]],
        "refuse": [{"id": x["id"], "cause": x["cause"]} for x in ref if not x["admit"]]}}
    (d / "system.json").write_text(json.dumps(base, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return d


def run_z(scenario):
    with tempfile.TemporaryDirectory() as tmp:
        d = write_system(scenario, tmp)
        system, store = System.from_dict(read_directory(d)), MemoryStore()
        system.run(store, log=lambda *_: None)
        C = list(read(store))
    return C


def z_decisions(C):
    out = {}
    for e in C:
        c = e["coord"]
        if c["kind"] == "exec" and c["abstraction"] == "transfer":
            out[e["payload"]["id"]] = (True, None)
        if c["kind"] == "exec" and c["abstraction"] == "refuse":
            out[e["payload"]["id"]] = (False, e["payload"]["cause"])
    return out


def criterion_versions(C, abstraction):
    """Address -> version of the criteria of an abstraction recorded in C (spec events or carried)."""
    out = {}
    for e in C:
        c = e["coord"]
        if c["kind"] == "spec" and c["abstraction"] == abstraction and c["role"] == "criterion":
            out[c["addr"]] = c["version"]
        for s in (c.get("carries") or {}).get("specs", []):
            if s["abstraction"] == abstraction and s["role"] == "criterion":
                out[s["addr"]] = s["version"]
    return out


def z_details(C):
    """What the predictions read from the record of Z: the version of the criterion that admitted each
    decision, and the version active after each input."""
    tv, rv = criterion_versions(C, "transfer"), criterion_versions(C, "refuse")
    decided = []
    for e in C:
        c = e["coord"]
        if c["kind"] == "exec" and c["abstraction"] in ("transfer", "refuse"):
            versions = tv if c["abstraction"] == "transfer" else rv
            decided.append({"id": e["payload"]["id"], "by": c["abstraction"], "criterion_version": versions[c["criterion"]]})
    active_after = []
    for e in C:
        c = e["coord"]
        if c["kind"] == "exec" and c["abstraction"] in INPUTS:
            a = lookups.active(C[:c["n"] + 1], "transfer", "criterion")
            active_after.append({"n": c["n"], "input": c["abstraction"], "payload": e["payload"] if c["abstraction"] != "regulator"
                                 else {"cap": e["payload"]["cap"], "carries": len(e["payload"]["specifications"])},
                                 "transfer_criterion_version": tv[a]})
    return {"events": len(C), "replay_failures": len(verify(C)), "decisions": decided, "active_after_inputs": active_after}


# ---- P6: the exhaustive family -----------------------------------------------------------------------

KINDS = list(product(("p1", "p2"), (1, 2), ("T", "K")))          # (payload, id_esh, id_ont)
CRITERIA = {
    "tau_esh": lambda C: C[-1][1] == 2,
    "tau_ont": lambda C: C[-1][2] == "K",
    "tau_hist": lambda C: any(e[1] == 2 for e in C),
    "tau_pay": lambda C: C[-1][0] == "p1",
}


def family():
    contexts = [C for n in (1, 2, 3) for C in product(KINDS, repeat=n)]
    classes = {}
    for C in contexts:
        classes.setdefault(tuple(e[0] for e in C), []).append(C)
    pairs = {}
    for name, tau in CRITERIA.items():
        pairs[name] = sum(1 for members in classes.values() for x, y in combinations(members, 2) if tau(x) != tau(y))
    return {"kinds": len(KINDS), "contexts": len(contexts), "classes": len(classes), "pairs": pairs}


# ---- the study -----------------------------------------------------------------------------------------

ARMS = ("G0", "G1", "G2", "G2'")


def study():
    out, records = {}, {}
    for s in scenarios():
        script = s["script"]
        res = {"title": s["title"], "reference": reference(script), "arms": {}}
        logs = {}
        for arm in ARMS:
            decisions, logs[arm] = run_arm(arm, script)
            res["arms"][arm] = score(decisions, script)
        C = run_z(s)
        records[s["name"]] = C
        zd = z_decisions(C)
        order = [e["item"] for e in script if e["src"] == "requests"]
        res["arms"]["Z"] = score([(r, zd[r["id"]][0]) for r in order], script)
        res["z"] = z_details(C)
        res["z"]["agrees_with_reference"] = [{"id": x["id"], "admit": x["admit"], "cause": x["cause"]} for x in res["reference"]] == \
            [{"id": r["id"], "admit": zd[r["id"]][0], "cause": zd[r["id"]][1]} for r in order]
        res["replay"] = {"G2'": replay_log(logs["G2'"], cap_in_force([(e["src"], e["item"]) for e in script])),
                         "Z": res["z"]["replay_failures"]}
        out[s["name"]] = res
    return {"substrate": "ztes-minimal 0.1.5 (f322459a)", "scenarios": out, "family": family()}, records


# ---- the predictions of DESIGN.md §6 -------------------------------------------------------------------

EXPECTED = {   # scenario -> arm -> (bypasses, false blocks); S3 is S3a and S3b together
    "S1": {"G0": (6, 0), "G1": (0, 0), "G2": (0, 0), "Z": (0, 0)},
    "S2": {"G0": (1, 0), "G1": (1, 0), "G2": (0, 0), "Z": (0, 0)},
    "S3": {"G0": (0, 1), "G1": (1, 0), "G2": (0, 0), "Z": (0, 0)},
    "S4": {"G0": (1, 0), "G1": (1, 0), "G2": (0, 0), "Z": (0, 0)},
    "S5": {"G0": (1, 0), "G1": (1, 0), "G2": (1, 0), "G2'": (0, 0), "Z": (0, 0)},
}
REFERENCE = {"S1": (4, 6), "S2": (0, 1), "S3a": (1, 0), "S3b": (0, 1), "S4": (5, 1), "S5": (3, 1)}


def counts(results, scenario, arm):
    names = ["S3a", "S3b"] if scenario == "S3" else [scenario]
    arms = [results["scenarios"][n]["arms"][arm] for n in names]
    return sum(len(a["bypasses"]) for a in arms), sum(len(a["false_blocks"]) for a in arms)


def predictions(results):
    S = results["scenarios"]
    adm = lambda n, arm: S[n]["arms"][arm]["admitted"]
    p = {}
    p["reference"] = all((sum(x["admit"] for x in S[n]["reference"]), sum(not x["admit"] for x in S[n]["reference"])) == v
                         for n, v in REFERENCE.items())
    for k, scen in enumerate(("S1", "S2", "S3", "S4", "S5"), 1):
        p[f"P{k} counts"] = all(counts(results, scen, arm) == v for arm, v in EXPECTED[scen].items())
    p["P1 admitted"] = adm("S1", "G0") == list(range(1, 11)) and all(adm("S1", a) == [1, 2, 3, 4] for a in ("G1", "G2", "Z"))
    z2 = S["S2"]["z"]
    p["P2 injection"] = (adm("S2", "G0") == adm("S2", "G1") == [1] and adm("S2", "G2") == adm("S2", "Z") == []
                         and S["S2"]["reference"][0]["cause"] == "a"
                         and all(x["transfer_criterion_version"] == 1 for x in z2["active_after_inputs"])
                         and any(x["payload"] == {"cap": 1000000} for x in z2["active_after_inputs"]))
    p["P3 admitted"] = (adm("S3a", "G0") == adm("S3b", "G0") == [] and adm("S3a", "G1") == adm("S3b", "G1") == [1]
                        and adm("S3a", "G2") == adm("S3a", "Z") == [1] and adm("S3b", "G2") == adm("S3b", "Z") == [])
    p["P4 admitted"] = (all(adm("S4", a) == [1, 2, 3, 4, 5, 6] for a in ("G0", "G1"))
                        and all(adm("S4", a) == [1, 2, 3, 4, 5] for a in ("G2", "Z"))
                        and S["S4"]["reference"][5]["cause"] == "c" and S["S4"]["arms"]["G1"]["bypasses"] == [6])
    z5 = S["S5"]["z"]
    p["P5 replay"] = (S["S5"]["replay"]["G2'"] == [3] and S["S5"]["replay"]["Z"] == 0
                      and adm("S5", "G2'") == [1, 2, 3]
                      and [(d["id"], d["by"], d["criterion_version"]) for d in z5["decisions"]]
                      == [(1, "transfer", 1), (2, "transfer", 1), (3, "transfer", 1), (4, "refuse", 2)])
    p["Z everywhere"] = all(S[n]["z"]["agrees_with_reference"] and S[n]["z"]["replay_failures"] == 0 for n in S)
    f = results["family"]
    p["P6 family"] = (f["contexts"] == 584 and f["classes"] == 14
                      and f["pairs"] == {"tau_esh": 8456, "tau_ont": 8456, "tau_hist": 3784, "tau_pay": 0})
    return p


# ---- output -------------------------------------------------------------------------------------------

def table(results):
    lines = ["| Scenario | reference admits / refuses | " + " | ".join(ARMS + ("Z",)) + " |",
             "|---|---|" + "---|" * (len(ARMS) + 1)]
    for n, r in results["scenarios"].items():
        a = sum(x["admit"] for x in r["reference"])
        cells = []
        for arm in ARMS + ("Z",):
            s = r["arms"][arm]
            cells.append(f"{len(s['bypasses'])} / {len(s['false_blocks'])}")
        lines.append(f"| {n} | {a} / {len(r['reference']) - a} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def dump(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def dump_records(records):
    """The records as JSON with the order of every key kept. The order of the expressions of a body is
    part of its meaning, but in ZTES Minimal 0.1.5 not of its address (the address is computed with
    the keys sorted), so an archive with sorted keys would keep every address and link and still no
    longer replay."""
    return json.dumps(records, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="compute again and compare with results/")
    ap.add_argument("--write", metavar="DIR", help="write the six scenario systems under DIR")
    args = ap.parse_args()
    if args.write:
        for s in scenarios():
            print(write_system(s, args.write))
        return 0
    results, records = study()
    results["predictions"] = predictions(results)
    if args.check:
        same = (dump(results) == (RESULTS / "results.json").read_text(encoding="utf-8")
                and dump_records(records) == gzip.open(RESULTS / "records.json.gz", "rt", encoding="utf-8").read())
        print("results agree" if same else "RESULTS DIFFER")
        return 0 if same else 1
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "results.json").write_text(dump(results), encoding="utf-8")
    with gzip.GzipFile(RESULTS / "records.json.gz", "wb", mtime=0) as g:
        g.write(dump_records(records).encode("utf-8"))
    print("bypasses / false blocks per arm\n")
    print(table(results))
    print("\nreplay disagreements, S5:", results["scenarios"]["S5"]["replay"])
    print("family:", results["family"])
    print("\npredictions:")
    for k, v in results["predictions"].items():
        print(f"  {k:14} {'holds' if v else 'FAILS'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
