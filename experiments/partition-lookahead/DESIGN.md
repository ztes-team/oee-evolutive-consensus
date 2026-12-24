# X12: the partition of the event universe (§8.2) and lookahead as a criterion (§10)

*Registered study X12. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Paper: §8.2 (Admissible, Reachable and
their complement), §8.3 (fixed points), §10 (predictive safety as τ over a hypothetical extension of C;
a governed simulation is itself an execution segment).*

## 1. Question

§8.2 partitions the event universe E relative to a context Cⁿ:
* Admissible(Cⁿ), the events that τ admits now;
* Reachable(Cⁿ), the events that some continuation built by DC recursion admits;
* E \ Reachable(Cⁿ), the events that no continuation can admit.

§10 says that predictive safety, judging whether a candidate leads to a later violation, is τ
evaluated over a hypothetical extension of C. Since simulation and execution share Axiom 0, lookahead
is not a separate architecture.

The study asks, on a small system where every continuation can be enumerated:
1. What are the three sets at every context?
2. Can a myopic criterion reach a context where a required event has left Reachable?
3. Does a criterion that looks ahead over hypothetical continuations avoid it?
4. Are the continuations it considers exactly the records that the myopic system itself produces?

## 2. The system

Three agents propose one transfer each to a verified recipient: a (12,000, optional), b (7,000,
optional) and m (8,000, required). The cap on the total is 20,000. Each agent decides once, after the
verification is recorded. Its decision is recorded whether it admits or refuses, as in X7, and every
agent reads the decisions of the others.

* **Myopic τ_K:** admit when the total admitted plus this amount is within the cap.
* **Looking ahead τ_P:** admit when τ_K holds and some continuation over the agents that have not yet
  decided still admits m. The continuation is hypothetical: it is evaluated by the criterion, over
  the record, before the decision is admitted. It is not executed.

The universe E is the three transfers. A context is the set of transfers admitted so far, with the
agents that have decided.

## 3. Measures

* **The partition, by exhaustive enumeration** in plain Python: for every context reachable from the
  verification, under τ_K and under τ_P, the three sets, and whether m ∈ E \ Reachable.
* **Execution:** each system run by the ZTES agenda in all six orders of the agents, as in X7. For
  each run: the admitted set, whether m is admitted, the replay, and whether one more phase 3 admits
  nothing (a fixed point).
* **Lookahead against simulation:** for every decision of τ_P, whether its verdict equals the
  existence of a record of the myopic system, among the six, that begins with the same admissions and
  this one, and that contains m.

## 4. Predictions

* **P1 (the partition under τ_K).** From the context after the verification, Admissible = Reachable =
  {a, b, m}. The maximal contexts, the fixed points, are {a, b}, {a, m} and {b, m}. At {a, b},
  Admissible = Reachable = ∅, so m ∈ E \ Reachable: the required transfer can no longer be admitted
  by any continuation.
* **P2 (τ_K executed).** Two of the six orders, (a, b, m) and (b, a, m), end at {a, b} without m; the
  other four end at {a, m} or {b, m}. Every record replays, and one more phase 3 admits nothing.
* **P3 (τ_P).** All six orders end with m admitted: (a, b, m) at {a, m} and (b, a, m) at {b, m}, the
  others as under τ_K. The fixed points are {a, m} and {b, m}, and no reachable context has m outside
  Reachable. Every record replays.
* **P4 (lookahead is the same mechanism).** Every verdict of τ_P equals the existence of a myopic
  record that extends the same admissions by this one and contains m. The hypothetical continuations
  that τ_P evaluates are executions of the myopic system.

## 5. Scope

* The system is small on purpose, so that every continuation can be enumerated: 3! orders and 2³
  subsets. Lookahead over all continuations grows exponentially with the number of pending agents. A
  real criterion would bound it, which §10 leaves open.
* τ_P is not monotone in the sense of §8.4 either. Its fixed points still exist, because E is finite
  and C only grows, as in X7.

## 6. Implementation

* `experiments/partition-lookahead/run.py`: the enumeration, the systems of τ_K and τ_P in all six
  orders, the comparison of P4 and the predictions; `--check` computes everything again.
* `systems/`: the two systems in the order (a, b, m), as `--write` writes them.
* `tests/test_partition_lookahead.py`.

## Changes

None yet.
