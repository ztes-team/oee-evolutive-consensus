# The implementation contract and ZTES Minimal

§9.1 of the paper states a minimal implementation contract (Table 7) and names ZTES as the substrate
that implements it. This page maps each component to the code of ZTES Minimal 0.1.5, the release
that this repository installs, and notes where the two describe the same thing differently.
`tests/test_claims.py::test_the_contract_names_existing_modules_and_fields` checks that every
module and field named here exists.

| Component (Table 7) | ZTES Minimal 0.1.5 | Difference |
|---|---|---|
| Event schema e = ⟨(id_esh, id_ont, id_inst), payload⟩ | an event is `{"coord": …, "payload": …}` (`ztes/substrate/events.py`). An execution event has `coord` = `n`, `kind`, `abstraction`, `ontology`, `criterion`, `prev` | the composite key is carried by addresses: `criterion` is the content address of the criterion version that admitted the event, `ontology` that of the ontology version that proposed it, `abstraction` its name, `n` its position. `prev` links each event to the hash of the record before it. There is no numeric eschatological level: a level is a criterion, and its versions follow one another by governance |
| Candidate generator | the ontology of an abstraction proposes the candidate (`ztes.model.realize`). An external service proposes through an abstraction like any other (`ztes/service.py`) | none |
| Domain validator ωτ | the types of `system.json` and the ontology; a candidate of the wrong type is not admitted | none |
| τ hierarchy evaluator | `Z0.execute` (`ztes/substrate/z0.py`) judges the candidate with the criterion version active on the prefix (`lookups.active`, S1.3) | the conjunction of several criteria is written as one criterion that reads their recorded verdicts (`examples/agent`, `decide`), or as one abstraction per criterion that all must admit (`examples/ksat`) |
| DC recursion manager | an abstraction whose criterion is false waits (Not Yet, ⊥) and is judged again after the next admission, in phase 3 of `System.run` (`ztes/system/system.py`). New abstractions enter by events that carry their specifications (R1, `events.exec_event(…, carries=…)`) | there is no separate sub-Execute: waiting and governance are the same admission rule |
| Append-only C | `ztes/substrate/store.py`: `MemoryStore`, `DiskStore`, `RedisStore`; `read` checks the hash links | none |
| Replay function | `ztes/substrate/replay.py`: `verify(C)` re-derives every admission from its prefix (R2) and every change of a specification (R1) | replay starts from the record, which begins with the genesis event, not from an empty context |
| Commit boundary (§9.1, text after Table 7) | one phase-3 step admits one event; `System.run(store, plan=…, phase3=…)` takes the executor of phase 3 as a parameter | none |
| τ-evolution events (§7.4) | a governing event is an admission under τ_root (`ztes/substrate/governance.py`); new versions of a specification become active from it on | none |
