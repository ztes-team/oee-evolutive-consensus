# The metronome: work, audits and one governed change of the rhythm

*The system of study X8; the study is in [`../DESIGN.md`](../DESIGN.md). `run.py` writes it with the
constant `TAG` ("a" or "b"), which is the only difference between its two records. Tags: [ω]
ontological, [τ] eschatological.*

| Abstraction | Proposes (ontology) | Admits (criterion) |
|---|---|---|
| `work` | the next work item `{"k", "tag"}`, while fewer than P items follow the last audit; after the 12th audit it waits for `rule`; it stops after the 30th audit | the same condition, and the item numbered in order |
| `audit` | an audit `{"after"}`, as soon as exactly P work items follow the last one | an audit after exactly P work items |
| `rule` | once the 12th audit is recorded: `{"P": 5}`, carrying version 2 of the criteria and ontologies of `work` and `audit`, with P = 5 | once, after the 12th audit, carrying exactly those four specifications, each with P = 5 (R1) |

P is 8 in version 1 and 5 in version 2. The library `lib.py` holds the two functions that the bodies
call.
