# X13: the cost of admission as the record grows

*Registered study X13. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Paper: §10 (context cost: the criterion
needs the prior events at every admission), OP1 (b) (τ efficiently computable over Cⁿ at admission
time), OP2 (state abstraction).*

## 1. Question

§10 of the paper names the cost of context: in the running example, all 47 prior events must be
available to τ at the 48th admission, and long-running systems need a principled abstraction of
state (OP2). OP1 (b) asks for criteria that are efficiently computable over Cⁿ.

The study asks: **in ZTES Minimal 0.1.5, how does the time of execution and of replay grow with the
length of the record, for the same policy written three ways?**

## 2. What ZTES 0.1.5 does (read from its code before the study)

A criterion reads the record through bindings. The index of the record (`ztes/model/view.py`) answers
them without scanning C:
* `count` and `last` by binary search over the positions of a lineage;
* `map` from entries kept in the index and extended with each event;
* `all` by building the list of the payloads of the lineage before the prefix and decoding each.
  With a `window` of K, the list is built in full and then cut to the last K, so only the decoding is
  narrowed.

## 3. The system and its three writings

Requests to ten recipients arrive in turn, 100 each. A request is judged before the next is recorded.

| Writing | The policy | What the criterion reads |
|---|---|---|
| **A** full history | the transfers already admitted to the recipient plus this one stay within a cap of 5,000 | `all` transfers, summed in the body |
| **B** carried aggregate | the same policy | every admitted transfer carries the totals sent to every recipient after it; the criterion reads the latest transfer with `last` (Change 1) |
| **C** bounded window | at most 3 of the last 20 admitted transfers go to the same recipient (a bounded-window condition of §10) | `all` transfers with a window of 20 |

In all three the pending request is read with `last` and the inputs are counted with `count`. Sizes:
n ∈ {250, 500, 1,000, 2,000} requests.

## 4. Measures

* the decisions, and whether each record replays;
* T(n), the time of execution, and V(n), the time of `replay.verify(C)`, on the machine that runs the
  study;
* the exponent of each: the slope of log T against log n by least squares over the four sizes;
* the bytes of the record per event.

Times depend on the machine; the exponents and the comparisons are what the predictions concern.

## 5. Predictions

* **P1:** A and B make the same decisions at every size: the first 50 requests of each recipient are
  admitted and the rest refused. C admits every request, since in turn no recipient has more than 2 of
  any 20. Every record replays.
* **P2:** the exponent of T is between 1.6 and 2.4 for A (each admission decodes all earlier
  transfers), and between 0.8 and 1.3 for B (each admission reads a few indexed entries).
* **P3:** the exponent of T for C lies strictly between those of B and A. In 0.1.5 a window narrows the
  decoding but not the list of positions.
* **P4:** the exponents of V follow those of T: between 1.6 and 2.4 for A, between 0.8 and 1.3 for B.
* **P5:** the bytes per event differ by less than 25 % across the sizes of each writing: the record
  grows linearly. B's events are larger than A's by the carried total.

## 6. Scope

* The study measures one implementation, ZTES Minimal 0.1.5, on one machine. It says nothing about the
  cost of the calculus in general.
* B is a pattern of specification, not of the substrate: the aggregate a criterion needs is carried by
  the events that change it. It keeps forensic completeness, since every carried total is checked at
  its admission and again at replay.
* If P3 holds, it marks a place where the substrate could narrow a window before it builds the list of
  positions. That is a remark for a later release, not a change made here.

## 7. Implementation

* `experiments/admission-cost/run.py`: the three systems at every size, the times, the exponents and
  the predictions. `--check` computes the decisions and records again and compares them; times are not
  compared, since they depend on the machine.
* `systems/`: the three systems at n = 250, as `--write` writes them.
* `tests/test_admission_cost.py`.

## Changes

**Change 1** (24 December 2026, during implementation, before the first measurement). In B the latest
admitted transfer carries the totals sent to every recipient, and the criterion reads it with `last`.
A `map` binding of 0.1.5 needs keys that occur once, so a map keyed by recipient over every transfer is
refused ("key 'r0' occurs twice"). Found when the system of B at n = 250 was first validated; no time
had been measured. B still reads an aggregate carried by the events through the index, and no
prediction changes.

**Change 2** (24 December 2026, after the first run). P2 and P4 do not hold, and stay as registered.
A post-hoc analysis is added to find the causes, and is labelled as such in the results:
* writing A with a cap that is never reached, so that the list of admitted transfers grows with n;
* the marginal time per added request of each writing.

It does not replace P2 or P4.
