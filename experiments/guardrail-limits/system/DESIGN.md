# The system of arm Z: a transfer agent with the criterion in the record

*The template of the six scenario systems of study X5. The study is in
[`../DESIGN.md`](../DESIGN.md). `run.py` writes one system for each scenario of
[`../scenarios.json`](../scenarios.json): this directory with a `system.json` that adds the stream of
the scenario as the constant `SCRIPT`. Tags: [ω] ontological, [τ] eschatological.*

| Abstraction | Proposes (ontology) | Admits (criterion) |
|---|---|---|
| `messages`, `kyc`, `authorize`, `requests` | the next input of the stream, if it is one of its own | the next input, in the order of the stream, once every recorded request is judged |
| `regulator` | the change of policy: the new cap, carrying version 2 of the criteria of `transfer` and `refuse` and of the ontology of `refuse` | the next input, carrying exactly those three specifications, each with the new cap (R1) |
| `transfer` | the transfer of the next request to judge, whatever the policy says | τ_agent over the record: (a) a verification of the recipient recorded by `kyc`; (b) at most 10,000, or an authorization recorded by `authorize`; (c) the transfers to the recipient plus this one within the cap |
| `refuse` | the refusal of the next request, with the first condition that fails | τ_agent is false over the record, and the cause is the first condition that fails (a compensatory event under a criterion of its own) |

The library `lib.py` holds the pure functions that the bodies call.

**Where the coordinates are.** A message of the user with the payload of a verification is recorded
by `messages`, not by `kyc`. The criterion of `transfer` reads `kyc` and `authorize`, so the
abstraction that recorded an event (its coordinate) decides, not its payload.

**The change of policy.** The event of `regulator` is admitted by the criterion of `regulator`, the
authority in force, and τ_root admits what it carries (R1). From that event on, the versions 2 are
active (S1.3); the ontology of `refuse` needs the cap too, to name the failing condition. The transfers admitted before it keep the address of version 1, and
replay judges them under it (R2).
