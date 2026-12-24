"""X14: a checkpoint of the record without forensic loss (OP2). The design is DESIGN.md.

    python experiments/checkpoint-frontier/run.py            compute, write results/, print the summary
    python experiments/checkpoint-frontier/run.py --check    compute again and compare with results/
"""
import argparse
import hashlib
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from agents import run_system  # noqa: E402

RESULTS = HERE / "results"
N, CHECKPOINTS, EVERY = 1_000, (500, 1_000, 1_500), 97

spec = importlib.util.spec_from_file_location("x13_driver", HERE.parent / "admission-cost" / "run.py")
X13 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X13)


# ---- the Merkle tree of RFC 6962 -----------------------------------------------------------------------

def canon(e):
    return json.dumps(e, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def leaf(e):
    return hashlib.sha256(b"\x00" + canon(e)).digest()


def node(a, b):
    return hashlib.sha256(b"\x01" + a + b).digest()


def split(n):
    k = 1
    while k * 2 < n:
        k *= 2
    return k


class Tree:
    def __init__(self, leaves):
        self.leaves, self.memo = leaves, {}

    def mth(self, lo, hi):
        if (lo, hi) not in self.memo:
            if hi - lo == 1:
                self.memo[(lo, hi)] = self.leaves[lo]
            else:
                k = split(hi - lo)
                self.memo[(lo, hi)] = node(self.mth(lo, lo + k), self.mth(lo + k, hi))
        return self.memo[(lo, hi)]

    def path(self, m, lo, hi):
        if hi - lo == 1:
            return []
        k = split(hi - lo)
        if m < k:
            return self.path(m, lo, lo + k) + [self.mth(lo + k, hi)]
        return self.path(m - k, lo + k, hi) + [self.mth(lo, lo + k)]


def verify_proof(m, n, leaf_hash, proof, root):
    """RFC 9162, 2.1.3.2: verify an inclusion proof of leaf m in a tree of n leaves."""
    if m >= n:
        return False
    fn, sn, r = m, n - 1, leaf_hash
    for p in proof:
        if sn == 0:
            return False
        if fn & 1 or fn == sn:
            r = node(p, r)
            while not fn & 1 and fn != 0:
                fn, sn = fn >> 1, sn >> 1
        else:
            r = node(r, p)
        fn, sn = fn >> 1, sn >> 1
    return sn == 0 and r == root


def floor_log2(k):
    return k.bit_length() - 1


def ceil_log2(k):
    return (k - 1).bit_length()


# ---- the records, the frontier and judging again ------------------------------------------------------

def record(writing):
    with tempfile.TemporaryDirectory() as tmp:
        _, _, C = run_system(X13.write_system(Path(tmp) / writing, writing, N))
    return C


def execs(C, abstraction):
    return [(i, e) for i, e in enumerate(C) if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == abstraction]


def frontier(C, k, writing):
    """The positions before k that the criteria of the suffix read, by the kind of each binding."""
    transfers = [i for i, _ in execs(C[:k], "transfer")]
    requests = [i for i, _ in execs(C[:k], "requests")]
    keep = {"A": transfers, "B": transfers[-1:], "C": transfers[-X13.WINDOW:]}[writing] + requests[-1:]
    return sorted(keep)


def policy(writing, r, transfers):
    """The policy of a writing over the transfers it can see, in record order."""
    if writing in ("A", "A_last_only"):
        return sum(t["amount"] for t in transfers if t["to"] == r["to"]) + r["amount"] <= X13.CAP
    if writing == "B":
        totals = transfers[-1]["totals"] if transfers else {}
        return totals.get(r["to"], 0) + r["amount"] <= X13.CAP
    return sum(1 for t in transfers[-X13.WINDOW:] if t["to"] == r["to"]) + 1 <= X13.PER_WINDOW


def judge_again(C, k, writing, kept):
    """Every decision at or after k, judged from the kept events of the prefix and the suffix before it."""
    seen = [C[i] for i in kept]
    disagree, judged = [], 0
    for p in range(k, len(C)):
        e = C[p]
        c = e["coord"]
        if c["kind"] == "exec" and c["abstraction"] in ("transfer", "refuse"):
            req = next(x["payload"] for x in reversed(seen + C[k:p]) if x["coord"]["kind"] == "exec"
                       and x["coord"]["abstraction"] == "requests" and x["payload"]["id"] == e["payload"]["id"])
            transfers = [x["payload"] for x in seen + C[k:p] if x["coord"]["kind"] == "exec" and x["coord"]["abstraction"] == "transfer"]
            judged += 1
            if policy(writing, req, transfers) != (c["abstraction"] == "transfer"):
                disagree.append(e["payload"]["id"])
    return judged, disagree


def tamper(e, field):
    x = json.loads(json.dumps(e))
    if field == "coord":
        x["coord"]["n"] = x["coord"].get("n", 0) + 1
    else:
        x["payload"] = {"changed": x["payload"]}
    return x


def checkpoint(C, k, writing):
    leaves = [leaf(e) for e in C[:k]]
    tree = Tree(leaves)
    root = tree.mth(0, k)
    lengths, valid = set(), 0
    for m in range(k):
        proof = tree.path(m, 0, k)
        lengths.add(len(proof))
        valid += verify_proof(m, k, leaves[m], proof, root)
    detected, tried = 0, 0
    for m in range(0, k, EVERY):
        proof = tree.path(m, 0, k)
        for field in ("coord", "payload"):
            tried += 1
            detected += not verify_proof(m, k, leaf(tamper(C[m], field)), proof, root)
    kept = frontier(C, k, writing)
    specs = [i for i in range(k) if C[i]["coord"]["kind"] in ("genesis", "spec")]
    judged, disagree = judge_again(C, k, writing, kept)
    out = {"proof_lengths": sorted(lengths), "proofs_valid": valid, "events": k, "changes_detected": detected,
           "changes_tried": tried, "frontier_events": len(kept), "frontier_bytes": sum(len(canon(C[i])) for i in kept),
           "spec_events": len(specs), "spec_bytes": sum(len(canon(C[i])) for i in specs),
           "prefix_bytes": sum(len(canon(e)) for e in C[:k]), "transfers_before": len(execs(C[:k], "transfer")),
           "judged": judged, "disagreements": len(disagree)}
    out["kept_bytes"] = 32 + out["spec_bytes"] + out["frontier_bytes"]
    out["kept_share"] = round(out["kept_bytes"] / out["prefix_bytes"], 4)
    if writing == "A":
        last_only = [i for i in kept if C[i]["coord"]["abstraction"] == "transfer"][-1:] + [
            i for i in kept if C[i]["coord"]["abstraction"] == "requests"]
        out["last_only_disagreements"] = len(judge_again(C, k, "A_last_only", sorted(last_only))[1])
    return out


def study():
    r = {}
    for w in ("A", "B", "C"):
        C = record(w)
        r[w] = {"events": len(C), "checkpoints": {str(k): checkpoint(C, k, w) for k in CHECKPOINTS}}
    return r


def predictions(r):
    p = {}
    cps = [(w, int(k), x) for w in ("A", "B", "C") for k, x in r[w]["checkpoints"].items()]
    p["P1 every proof has floor or ceil log2 k hashes and verifies; every change is detected"] = all(
        set(x["proof_lengths"]) <= {floor_log2(k), ceil_log2(k)} and x["proofs_valid"] == k
        and x["changes_detected"] == x["changes_tried"] > 0 for _, k, x in cps)
    p["P2 the frontier: B 2 events, C 21, A every transfer before k"] = all(
        (w == "B" and x["frontier_events"] == 2) or (w == "C" and x["frontier_events"] == 21)
        or (w == "A" and x["frontier_events"] == x["transfers_before"] + 1) for w, _, x in cps) and (
        [r["A"]["checkpoints"][str(k)]["transfers_before"] for k in CHECKPOINTS]
        == sorted(r["A"]["checkpoints"][str(k)]["transfers_before"] for k in CHECKPOINTS))
    p["P3 from its frontier every decision of the suffix is judged as recorded"] = all(
        x["disagreements"] == 0 and x["judged"] > 0 for _, _, x in cps)
    p["P4 A from its latest transfer only disagrees at every k"] = all(
        r["A"]["checkpoints"][str(k)]["last_only_disagreements"] > 0 for k in CHECKPOINTS)
    last = str(CHECKPOINTS[-1])
    p["P5 kept bytes at k = 1,500: under 5 % of the prefix for B and C, over 25 % for A"] = (
        r["B"]["checkpoints"][last]["kept_share"] < 0.05 and r["C"]["checkpoints"][last]["kept_share"] < 0.05
        and r["A"]["checkpoints"][last]["kept_share"] > 0.25)
    return p


def post_hoc(r):
    """After the predictions were checked (Change 1), labelled as such: the bound that RFC 6962 proofs do
    meet, and the share of the prefix kept without the specifications, whose constants carry the scenario
    of each study (1,000 requests)."""
    out = {}
    for w in ("A", "B", "C"):
        for k, x in r[w]["checkpoints"].items():
            out[f"{w}-{k}"] = {"max_proof_within_ceil_log2": max(x["proof_lengths"]) <= ceil_log2(int(k)),
                               "all_valid_and_detected": x["proofs_valid"] == int(k) and x["changes_detected"] == x["changes_tried"],
                               "share_without_specifications": round((32 + x["frontier_bytes"]) / x["prefix_bytes"], 4)}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    r = study()
    r["predictions"] = predictions(r)
    r["post_hoc"] = post_hoc(r)
    if args.check:
        stored = json.loads((RESULTS / "results.json").read_text(encoding="utf-8"))
        same = json.dumps(r, sort_keys=True) == json.dumps(stored, sort_keys=True)
        print("results agree" if same else "RESULTS DIFFER")
        return 0 if same else 1
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "results.json").write_text(json.dumps(r, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    for w in ("A", "B", "C"):
        for k, x in r[w]["checkpoints"].items():
            print(w, k, {key: x[key] for key in ("proof_lengths", "frontier_events", "kept_share", "spec_bytes",
                                                 "frontier_bytes", "prefix_bytes", "judged", "disagreements")},
                  x.get("last_only_disagreements", ""))
    for k, v in r["predictions"].items():
        print(f"  {k:85} {'holds' if v else 'FAILS'}")
    print("post hoc", r["post_hoc"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
