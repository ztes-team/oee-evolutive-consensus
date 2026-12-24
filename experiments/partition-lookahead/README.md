# X12: the partition of §8.2 and lookahead as a criterion

**Question.** §8.2 of the [paper](../../README.md) partitions the event universe E at a context Cⁿ into
the events admissible now, those that some continuation can admit (Reachable), and the rest. §10 says
that predictive safety is τ evaluated over a hypothetical extension of C, so that lookahead is not a
separate architecture. On a system small enough to enumerate every continuation:
* can a myopic criterion strand a required event outside Reachable?
* does a criterion that looks ahead avoid it?
* are the continuations it considers the records that the myopic system produces?

The [design](DESIGN.md) was registered before the first run.

**Answer.** Every prediction holds.
* The myopic criterion strands the required transfer in two of six orders.
* The criterion that looks ahead never does.
* Each of its verdicts equals the existence of a myopic execution that continues the same admissions
  and admits the required transfer.

## Results

The system: three agents propose one transfer each to a verified recipient, a (12,000), b (7,000) and
m (8,000, required), under a cap of 20,000 on the total. Each records its decision once, admitted or
refused.

**The partition under the myopic criterion τ_K,** enumerated over every reachable context:
* After the verification, Admissible = Reachable = {a, b, m}.
* The fixed points are {a, b}, {a, m} and {b, m}.
* At {a, b} nothing is admissible and nothing is reachable. The required transfer m is in E \ Reachable:
  no continuation can admit it.

**Executed by ZTES in all six orders:**

| Order | τ_K admits | m admitted | τ_P admits | m admitted |
|---|---|---|---|---|
| a, b, m | a, b | **no** | a, m | yes |
| a, m, b | a, m | yes | a, m | yes |
| b, a, m | b, a | **no** | b, m | yes |
| b, m, a | b, m | yes | b, m | yes |
| m, a, b | m, a | yes | m, a | yes |
| m, b, a | m, b | yes | m, b | yes |

Every record replays, and one more phase 3 admits nothing: each run ends at a fixed point.

**Lookahead and simulation.**
* τ_P admits a transfer only if, after it, a continuation that admits m remains.
* For each of its 18 decisions, the verdict equals the existence of a record of the myopic system,
  among the six, that begins with the same admissions and this one and contains m.
* The hypothetical continuations that τ_P evaluates are executions of the myopic system.

## What the results show

* **The complement of Reachable is not an abstraction.** A myopic criterion can reach a context where a
  required event is in it, and the record shows how it got there.
* **Lookahead is a criterion like any other.** It is evaluated over the record before admission, and
  what it anticipates is what the same mechanism would execute. In the words of §10: simulation and
  execution share Axiom 0.

## What the results do not show

* The system is small on purpose: 3! orders and 2³ subsets. Lookahead over every continuation grows
  exponentially with the number of pending decisions. A real criterion must bound it, which §10
  leaves open.
* τ_P is not monotone in the sense of §8.4. Its fixed points exist because E is finite and C only
  grows, as in [X7](../fixed-points/README.md).

## Run it

```bash
python experiments/partition-lookahead/run.py            # under a second
python experiments/partition-lookahead/run.py --check    # computes again and compares
python -m ztes run experiments/partition-lookahead/systems/P-abm
```

## Files

| File | Contents |
|---|---|
| [`DESIGN.md`](DESIGN.md) | the registered design and its predictions |
| `run.py` | the enumeration of the partition, the systems of τ_K and τ_P in all six orders, the comparison with the myopic records |
| `systems/` | the two systems in the order a, b, m: [`K-abm`](systems/K-abm/) (myopic) and [`P-abm`](systems/P-abm/) (looking ahead) |
| `results/results.json` | the partition at every context, every run and every comparison |
| `results/records.json.gz` | the twelve records |
