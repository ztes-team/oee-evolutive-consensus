# From the paper to the code

This page is for a reader who knows the [paper](../README.md) and has not used ZTES. It says how the
objects of the paper appear in the files of this repository, using the smallest system,
[`examples/sqrt2`](../examples/sqrt2/DESIGN.md), and its actual record. After it, every system and
study here can be read without the documentation of ZTES Minimal.

## 1. The notation of the paper and its place in the code

| Paper | In ZTES Minimal | Where to look |
|---|---|---|
| R ⊆ X × X, an execution relation | a system: a set of abstractions, each a relation between the record and the events it proposes | `system.json` |
| C, the record (epistemic axis) | the append-only list of events; each has `coord` and `payload` | the output of `python -m ztes run`; `results/records.json.gz` of each study |
| e = ⟨(id_esh, id_ont, id_inst), payload⟩ | an execution event: `coord` holds `n` (position), `abstraction`, `ontology` and `criterion` (content addresses of the versions that proposed and admitted it), `prev` (hash of the record before it) | section 3 below; [the contract](contract.md) |
| ωτ, the ontology | `abstractions/<name>/ontology.vN.json`: what the abstraction proposes, computed from the record | the files marked `[ω]` |
| τ, the criterion | `abstractions/<name>/criterion.vN.json`: true or false for a candidate over the record | the files marked `[τ]`; a compensatory criterion is marked `[τ_comp]` |
| Axiom 0: e enters C iff τ(Cⁿ, ωτ) = true | one step of phase 3: the candidate of an abstraction is admitted when its criterion, active on the prefix, is true | `ztes/substrate/z0.py` |
| ⊥, Not Yet | the ontology returns `None`, or the criterion is false: the abstraction waits and is judged again after the next admission | `waits (Not Yet)` in the output of a run |
| a governed change of τ (§7.4) | an event that carries new versions of specifications; from it on they are active (R1, S1.3) | the `govern` steps of a plan; events that carry `specifications` |
| replay (Theorem 3) | `replay.verify(C)` re-derives every admission from its prefix with the version active there (R2) | `R2  replay of … events: OK` |
| the horizon of a criterion (Definition 10) | the lineages named in its bindings (`"from"`) | `"bindings"` in `system.json` |
| π_V, the projection of a verifier | what an external arm reads in a study: payloads without coordinates, or only the current request | the arms of [X5](../experiments/guardrail-limits/README.md) and [X10](../experiments/verifier-taxonomy/README.md) |

## 2. Reading a system: √2 by bisection

```
examples/sqrt2/
  system.json                         the abstractions, the bindings, the plan, the expected end
  DESIGN.md                           the design in words
  abstractions/lower/ontology.v1.json [ω] the midpoint, if it lies below √2; otherwise ⊥
  abstractions/lower/criterion.v1.json [τ] w² < 2, strictly inside the current interval
  abstractions/lower/criterion.v2.json [τ] v2, governed: also the interval wider than 1/64
  abstractions/upper/…                the same for the upper bound
```

**The bindings** say what each specification reads from the record:
* `lower` is the last admitted lower bound, 1 before any;
* `upper` is the last admitted upper bound, 2 before any.

**A body** is a list of named expressions evaluated in order, or one function. It may use only its
inputs, the constants, the helpers of `lib.py` and a small set of pure functions. It has no clock, no
I/O and no randomness, so every judgment can be repeated from the record.

**The ontology of `lower`** proposes `m = (lower + upper) / 2` when `m² < 2`; **its criterion** admits w
when `w² < 2 and lower < w < upper`.

**The plan:**
* phases 1 and 2 admit the specifications;
* phase 3 admits up to two executions;
* the `govern` step admits version 2 of both criteria, which stop at width 1/64;
* phase 3 runs again until nothing is admissible.

## 3. Reading a record

This is the record of `python -m ztes run examples/sqrt2`, with the addresses shortened:

```
n   kind     abstraction  role / version   ontology    criterion   payload
0   genesis                                                         "tau_root v1"
1   spec     lower        criterion v1     (addr f6f41984…)
2   spec     upper        criterion v1     (addr e094cd05…)
3   spec     lower        ontology v1      (addr 6dc5f80b…)
4   spec     upper        ontology v1      (addr 42edebeb…)
5   exec     upper                         42edebeb…   e094cd05…    3/2
6   exec     lower                         6dc5f80b…   f6f41984…    5/4
7   spec     lower        criterion v2     (addr f506fd13…)             governed change
8   spec     upper        criterion v2     (addr 59cb0614…)
9   exec     lower                         6dc5f80b…   f506fd13…    11/8
10  exec     upper                         42edebeb…   59cb0614…    23/16
11  exec     lower                         6dc5f80b…   f506fd13…    45/32
12  exec     upper                         42edebeb…   59cb0614…    91/64
13–15                                                                execution indicators
```

* **Every execution event names the versions that proposed and admitted it.** Events 5 and 6 were
  admitted by version 1 of their criteria, events 9 to 12 by version 2. This is the eschatological
  coordinate of the paper, carried by content addresses, and the reason why replay can use, at each
  prefix, the criterion that was active there.
* **The change of criterion is itself in the record** (events 7 and 8). It is not a configuration
  edited outside, so it replays like any other event.
* **`prev` links each event to the hash of the record before it.** A changed or removed event breaks
  the chain, and replay reports it.
* **After event 12** both criteria are false: the interval is 1/64 wide, and version 2 requires more.
  Nothing more can be admitted, and the run ends at a fixed point.

## 4. How a study is built

Every study under [`experiments/`](../experiments/README.md) follows the same steps:
1. **`DESIGN.md`**, with its predictions, is committed before any code of the study is written or run.
   Every later change is recorded under Changes, with its date and reason.
2. **The arms that stand outside ZTES** (guardrails, monitors, the logic of a historical case) are
   plain Python functions in `run.py`. That is what makes them external.
3. **The arm inside ZTES** is a system like the one above, under `systems/`, written by
   `run.py --write`.
4. **`run.py`** computes every result and checks every prediction; `run.py --check` computes them
   again and compares.
5. **A test** under `tests/` checks the stored predictions and the replay of the stored records.

```bash
python scripts/check.py      # every test and every study, computed again
```
