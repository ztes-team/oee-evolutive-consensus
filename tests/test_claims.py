"""The checks named in docs/claims.md: each test runs the evidence of one or more claims of the paper on
the copied systems. The row of the table is given in the docstring."""
import gzip
import json
import os
import random
import re
import subprocess
import sys
import time
from pathlib import Path

import pytest

import ztes.defects
from ztes.substrate import events, lookups
from ztes.substrate.replay import verify
from ztes.substrate.store import MemoryStore, read
from ztes.system import workers
from ztes.system.system import System

from conftest import EXAMPLES, ROOT, SYSTEMS, executions, record

quiet = lambda *_: None


def by_t(C, abstraction):
    """{t: (position, payload)} of the execution events of an abstraction whose payload carries t."""
    return {e["payload"]["t"]: (e["coord"]["n"], e["payload"]) for e in executions(C, abstraction)}


def relink(C):
    """The record with every hash link recomputed, as a forger would leave it."""
    out = []
    for e in C:
        out.append({"coord": {**e["coord"], "n": len(out), "prev": events.link(out)}, "payload": e["payload"]})
    return out


# ---- the table itself ------------------------------------------------------------------------------

def claim_rows():
    rows = []
    for line in (ROOT / "docs" / "claims.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
        if len(cells) == 7 and cells[0].isdigit():
            rows.append(cells)
    return rows


def defined_tests():
    names = set()
    for f in (ROOT / "tests").glob("test_*.py"):
        names |= set(re.findall(r"(?m)^def (test_\w+)", f.read_text(encoding="utf-8")))
    return names


def test_every_claim_has_a_check():
    """docs/claims.md: the rows are numbered 1, 2, …; every row names a test that exists here, a study
    that is registered or planned, or a reason."""
    rows = claim_rows()
    assert [int(r[0]) for r in rows] == list(range(1, len(rows) + 1)) and len(rows) == 32
    tests, studies = defined_tests(), (ROOT / "experiments" / "README.md").read_text(encoding="utf-8")
    for number, *_, check, status in rows:
        named = re.findall(r"`(test_\w+)`", check)
        assert set(named) <= tests, (number, set(named) - tests)
        for x in re.findall(r"registered (X\d)", check):
            assert x == "X5" and (ROOT / "experiments" / "guardrail-limits" / "DESIGN.md").exists()
        for x in re.findall(r"planned (X\d)", check):
            assert f"| {x}, " in studies or f"| [{x}, " in studies, (number, x)
        assert named or "registered X" in check or "planned X" in check or "reason:" in check, number
        assert status, number


# ---- the evidence ----------------------------------------------------------------------------------

def test_payment_equal_payloads_different_grounds():
    """Row 2 (Lemma 2): two transfers with equal payloads, admitted on different grounds that only the
    record keeps; the third identical request is refused."""
    C = record("payment")
    transfers = [e["payload"] for e in executions(C, "transfer")]
    assert transfers == [{"from": "a", "to": "b", "amount": 50}] * 2
    checks = {e["payload"]["id"]: e["payload"]["passed"] for e in executions(C, "fraud_check")}
    overrides = {e["payload"]["id"] for e in executions(C, "override")}
    assert checks == {1: True, 2: False, 3: False} and overrides == {2}
    # the grounds: request 1 by its check, request 2 by the override; request 3 has neither
    assert [checks[i] or i in overrides for i in (1, 2, 3)] == [True, True, False]


@pytest.mark.parametrize("name", SYSTEMS)
def test_every_admission_is_judged_by_its_active_criterion(name):
    """Row 9 (Axiom 0): every execution event carries the addresses of the ontology and criterion
    versions active on its prefix, and replay re-derives the judgment (R2)."""
    C = record(name)
    assert executions(C)
    for e in executions(C):
        n, a = e["coord"]["n"], e["coord"]["abstraction"]
        assert e["coord"]["criterion"] == lookups.active(C[:n], a, "criterion"), (name, n)
        assert e["coord"]["ontology"] == lookups.active(C[:n], a, "ontology"), (name, n)
    assert verify(C) == []


def test_the_window_is_a_horizon_over_positions_not_a_deletion():
    """Row 10 (§5.3): evaporation in `aco` is the window of a binding, the last K = 12 tours, a predicate
    over positions in the record; every one of the 60 tours stays in the record."""
    spec = json.loads((EXAMPLES / "aco" / "system.json").read_text(encoding="utf-8"))
    assert spec["bindings"]["trail"]["window"] == "K" and spec["constants"]["K"] == 12
    tours = executions(record("aco"), "tour")
    assert len(tours) == 60 and [t["payload"]["k"] for t in tours] == list(range(60))


def test_agent_acts_only_on_three_recorded_verdicts():
    """Row 11 (§7.2): an action of `agent` is executed only when ethics, energy and ecology have each
    recorded a true verdict on it before the decision; otherwise it is not executed."""
    C = record("agent")
    decisions, verdicts = by_t(C, "decide"), {a: by_t(C, a) for a in ("ethics", "energy", "ecology")}
    assert sorted(decisions) == list(range(1, 8))
    executed = {t for t, (_, p) in decisions.items() if p["executed"]}
    assert executed == {1, 2, 3, 4}
    for t, (n, _) in decisions.items():
        prior = [v[t][1]["v"] for v in verdicts.values() if t in v and v[t][0] < n]
        assert (len(prior) == 3 and all(prior)) == (t in executed), t


@pytest.mark.parametrize("name, changed, before", [("sqrt2", {"upper", "lower"}, True),
                                                   ("dedekind-cut", {"intervals"}, False),
                                                   ("agent", {"propose", "ecology"}, True)])
def test_governed_changes_replay_under_the_version_active_at_each_prefix(name, changed, before):
    """Row 12 (§7.2, §7.4): a change of a specification is an admitted event (R1). The executions of the
    changed abstraction after it carry the new version; those before it, where there are any, the old
    one. In `dedekind-cut` there are none: the wrong horizon keeps `intervals` waiting until the repair.
    The whole record replays (R2)."""
    C = record(name)
    for a in changed:
        change = min(e["coord"]["n"] for e in C if e["coord"]["kind"] == "spec"
                     and e["coord"]["abstraction"] == a and e["coord"]["version"] > 1)
        old = {(e["coord"]["ontology"], e["coord"]["criterion"]) for e in executions(C, a) if e["coord"]["n"] < change}
        new = {(e["coord"]["ontology"], e["coord"]["criterion"]) for e in executions(C, a) if e["coord"]["n"] > change}
        assert len(new) == 1 and len(old) == (1 if before else 0) and not old & new, (name, a)
    assert verify(C) == []


def test_agent_compensates_a_measured_overrun():
    """Row 16 (§7.7, §8.2): in `agent`, the overrun of water measured after task 3 is compensated by an
    event of its own, recorded before the next task is proposed."""
    C = record("agent")
    comp = executions(C, "compensate")
    assert [e["payload"] for e in comp] == [{"t": 3, "m3": 15}]
    assert by_t(C, "decide")[3][0] < comp[0]["coord"]["n"] < by_t(C, "propose")[4][0]
    assert comp[0]["coord"]["criterion"] == lookups.active(C[:comp[0]["coord"]["n"]], "compensate", "criterion")


def clauses(cnf):
    out = []
    for line in (EXAMPLES / "ksat" / cnf).read_text(encoding="utf-8").splitlines():
        if line and line[0] not in "cp%":
            lits = [int(x) for x in line.split()]
            if lits and lits[-1] == 0:
                out.append(lits[:-1])
    return out


def llm_tour():
    store = MemoryStore()
    System(EXAMPLES / "llm-tour").run(store, log=quiet)
    return list(read(store))


def test_an_answer_of_a_language_model_is_data_that_the_criterion_judges(stand_in_llm):
    """Rows 14 and 15: the six answers of the (stand-in) language model are admitted as evidence, one call
    each; what an answer claims ("meets every window", "Shorter") does not decide anything: the
    criterion recomputes every walk, and only feasible tours become the best."""
    C = llm_tour()
    asked = [e["payload"] for e in executions(C, "ask")]
    checks = [e["payload"] for e in executions(C, "check")]
    assert [w["call"] for w in asked] == [1, 2, 3, 4, 5, 6] and len(stand_in_llm.requests) == 6
    assert "Shorter" in json.dumps(asked[2]["output"])
    assert [c["length"] for c in checks] == [242, -1, -1, -1, 175, 158]
    assert checks[2]["feasible"] is False and checks[2]["reason"]
    assert [e["payload"]["length"] for e in executions(C, "best")] == [242, 158]


def test_replay_reads_the_answers_in_the_record_and_never_calls_the_service(stand_in_llm, monkeypatch):
    """Row 15: external state enters as a governed event; replay checks it without the service, and a
    changed input is found."""
    C = llm_tour()
    monkeypatch.setenv("LLM_BASE_URL", "http://127.0.0.1:9/v1")      # nothing listens there
    calls = len(stand_in_llm.requests)
    assert verify(C) == [] and len(stand_in_llm.requests) == calls
    forged = json.loads(json.dumps(C))
    e = next(e for e in forged if e["coord"].get("kind") == "exec" and e["coord"].get("abstraction") == "ask")
    e["payload"]["input"]["messages"][-1]["content"] += " (changed)"
    assert verify(forged) != []


def passage_by_workers(name, seed):
    rnd = random.Random(seed)
    s, st = System(EXAMPLES / "passage" / name), MemoryStore()
    workers.run(s, st, log=quiet, hesitate=lambda: time.sleep(rnd.random() * 0.003), timeout=600.0)
    C = list(read(st))
    assert verify(C) == []
    return ([e["payload"] for e in executions(C, "merge")], [e["payload"] for e in executions(C, "passage")])


def test_a_rhythm_merge_gives_one_passage_under_every_schedule():
    """Row 18: four members report presence and a passage needs all of them at once. Under three random
    schedules of parallel workers, the merge and the passage are the same."""
    runs = [passage_by_workers("rhythm", seed) for seed in (1, 2, 3)]
    assert all(r == runs[0] for r in runs) and runs[0][1] == [{"round": 3, "at": []}]


def test_a_snapshot_passage_is_determined_by_its_merge_stream():
    """Row 18: different schedules may give different histories; equal merge streams give equal passages."""
    seen = {}
    for seed in (1, 2, 3, 4):
        merge, passage = passage_by_workers("snapshot", seed)
        assert seen.setdefault(json.dumps(merge, sort_keys=True), passage) == passage


def test_ksat_consensus_is_the_vote_of_every_clause():
    """Row 17 (§8.1–8.2): in `ksat/random20` every clause, original or learned, is an abstraction with
    its own criterion; in the last round each of them admits a vote, and the verdict is a model that
    satisfies every clause of the formula."""
    C = record("ksat/random20")
    voters = {e["coord"]["abstraction"] for e in executions(C) if re.fullmatch(r"[cl]\d+", e["coord"]["abstraction"])}
    votes = [e["payload"] for e in executions(C) if e["coord"]["abstraction"] in voters and e["payload"].get("kind") == "vote"]
    last = max(v["round"] for v in votes)
    assert {v["clause"] for v in votes if v["round"] == last} == voters and len(voters) == 85 + 6
    verdict = executions(C, "verdict")[-1]["payload"]
    model = set(verdict["model"])
    assert verdict["sat"] is True and all(model & set(c) for c in clauses("random20.cnf"))


def test_ksat_refutation_is_recorded_and_checked():
    """Row 19 (§8.3 (iii)): in `ksat/php43` the record ends in a refutation; every learned clause is a
    checked step, and a forged step is found by replay at its own position."""
    C = record("ksat/php43")
    assert executions(C, "verdict")[-1]["payload"] == {"sat": False, "model": []}
    assert verify(C) == []
    learn = executions(C, "learn")[-1]
    n = learn["coord"]["n"]
    forged = [dict(e) for e in C]
    forged[n] = {**C[n], "payload": {**learn["payload"], "chain": learn["payload"]["chain"][:-1]}}
    failures = verify(relink(forged))
    assert failures and failures[0][0] == n


def test_an_unreachable_goal_is_visible_in_the_record():
    """Row 19 (§8.3 (iii)): in `finish-unreachable` the goal is never admitted, and the record shows why:
    every proposal of `policy` is 0, so no candidate for finish arises."""
    C = record("computability/halting/finish-unreachable")
    assert executions(C, "finish") == []
    assert {json.dumps(e["payload"]) for e in executions(C, "policy")} == {"[0]"}
    assert len(executions(C, "tick")) == 20


@pytest.mark.parametrize("name", SYSTEMS)
def test_every_system_replays(name):
    """Row 21 (Theorem 3): every prefix of the record replays: each admission is re-derived from the
    prefix it was judged on."""
    C = record(name)
    assert verify(C) == []
    for k in (1, len(C) // 2, len(C) - 1):
        assert verify(C[:k]) == []


def test_each_defective_mechanism_is_found_by_replay(monkeypatch):
    """Row 21 (Theorem 3): the eight defective mechanisms of ZTES Minimal, each dropping one condition,
    run on the copied `aco` and `aco-draw`; replay finds every one."""
    monkeypatch.setattr(ztes.defects, "EXAMPLES", EXAMPLES)
    found = ztes.defects.report(log=quiet)
    assert len(found) == 8
    assert all(lost is not None for _, lost, _ in found), found


GOLDBACH = EXAMPLES / "computability" / "goldbach-governed-convolution"


def test_the_spectral_system_regenerates_and_replays(tmp_path):
    """Row 23 (App. C): the governed number-theoretic transform regenerates its archived records and
    results; every record replays; after the governed change the query for 20 has three witnesses
    instead of four."""
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(filter(None, (str(ROOT), os.environ.get("PYTHONPATH"))))}
    subprocess.run([sys.executable, str(GOLDBACH / "experiment.py"), "--output", str(tmp_path)], env=env,
                   check=True, capture_output=True)
    load = lambda p: json.load(gzip.open(p, "rt", encoding="utf-8"))
    records = load(tmp_path / "records.json.gz")
    assert records == load(GOLDBACH / "results" / "records.json.gz")
    assert all(verify(C) == [] for C in records.values())
    runs = json.loads((tmp_path / "results.json").read_text(encoding="utf-8"))["runs"]
    assert runs["unchanged"]["queries"][1]["count"] == 4
    assert runs["governed_reuse"]["queries"][1]["pairs"] == [[7, 13], [13, 7], [17, 3]]


def test_the_contract_names_existing_modules_and_fields():
    """Row 25 (§9.1, Table 7): every module, function and field that docs/contract.md names exists in
    ZTES Minimal 0.1.6."""
    import inspect
    from ztes import model, service
    from ztes.substrate import governance, replay, store, z0
    from ztes.system.system import System
    assert callable(model.realize) and hasattr(service, "AbstractionService") and governance.__doc__
    assert all(hasattr(store, c) for c in ("MemoryStore", "DiskStore", "RedisStore", "read"))
    assert hasattr(z0.Z0, "execute") and callable(replay.verify) and callable(lookups.active)
    assert "carries" in inspect.signature(events.exec_event).parameters
    assert "phase3" in inspect.signature(System.run).parameters
    e = executions(record("payment"), "transfer")[0]
    assert set(e["coord"]) == {"n", "kind", "abstraction", "ontology", "criterion", "prev"}
    text = (ROOT / "docs" / "contract.md").read_text(encoding="utf-8")
    for name in ("events.py", "z0.py", "store.py", "replay.py", "governance.py", "service.py", "system.py"):
        assert name in text
