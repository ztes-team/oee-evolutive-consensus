# X13: the cost of admission as the record grows

**Question.** §10 of the [paper](../../README.md) names the cost of context: τ needs the prior events at
every admission, and long-running systems need an abstraction of state (OP2). OP1 (b) asks for
criteria that are efficiently computable over Cⁿ. In ZTES Minimal 0.1.5, how do the times of execution
and of replay grow with the length of the record, for one policy written three ways? The
[design](DESIGN.md) was registered before the first run.

**Answer.**
* Three of the five predictions hold.
* Two do not (P2 and P4, on the exponents). They stay as registered, and a post-hoc analysis, labelled
  as such, finds the causes.
* **What holds robustly:**
  * **B is cheap.** A criterion that reads an aggregate carried by the latest event costs about the
    same at every length, up to 8,000 requests.
  * **A grows.** A criterion that reads the full history costs more as the history grows.
  * **C is not bounded in 0.1.5.** A bounded window narrows the decoding, but each admission still
    builds the full list of positions, so its cost keeps growing.

## Results

The policy:
* requests to ten recipients in turn, 100 each, each judged before the next is recorded;
* A and B: a cap of 5,000 per recipient;
* C: at most 3 of the last 20 admitted transfers to the same recipient.

| Writing | What the criterion reads |
|---|---|
| A, the full history | every admitted transfer (`all`), summed in the body |
| B, a carried aggregate | the latest admitted transfer (`last`), which carries the totals sent to every recipient |
| C, a bounded window | the last 20 admitted transfers (`all` with a window) |

**The registered measurement** (one run per size, n = 250 to 2,000 requests). Exponent of the time
against n:

| Writing | Execution | Replay |
|---|---|---|
| A | 1.16 | 1.15 |
| B | 0.86 | 0.89 |
| C | 1.13 | 1.17 |

**The verdicts:**
* **P1 holds.** A and B decide alike and C admits every request. Every record replays.
* **P2 does not hold.** The exponent of A is 1.16, below the registered 1.6 to 2.4.
* **P3 holds, but not robustly.** C lies between B and A, but only just.
* **P4 does not hold.** The exponent of the replay of A is 1.15, below the registered range.
* **P5 holds.** The record grows linearly, at 392–403 bytes per event for A and 408–468 for B.

**Why P2 and P4 do not hold** (post hoc, medians of 5 runs; marginal time per added request):

| Writing | 250→500 | 500→1,000 | 1,000→2,000 | 2,000→4,000 | 4,000→8,000 |
|---|---|---|---|---|---|
| A (capped) | 1.41 ms | 1.84 ms | 0.58 ms | | |
| A with the cap never reached | 1.29 ms | 2.46 ms | 2.59 ms | | |
| B | 0.22 ms | 0.21 ms | 0.05 ms | 0.17 ms | 0.13 ms |
| C | 0.18 ms | 0.37 ms | 0.80 ms | 0.60 ms | 0.88 ms |

* **The cap of A is reached.** At 50 transfers per recipient, the list that A reads stops growing at
  500 transfers. From 1,000 requests on, A reads the same history again and again, so its time grows
  more slowly. With a cap that is never reached, the exponent of A is 1.63 for execution and 1.65 for
  replay, inside the registered range.
* **The design did not foresee the cap.** P2 and P4 were written as if every request were admitted.
  The fault is in the design, not in the substrate.
* **Fixed costs dominate B at small sizes.** Validating the specifications and starting a run take
  about as long as the first few hundred admissions. Its marginal cost stays between 0.05 and 0.22 ms
  per request up to 8,000 requests, which is linear growth.
* **C keeps growing.** Its marginal cost grows from 0.18 to 0.88 ms per request. Over 250 to 8,000
  requests its exponent is 1.37, above that of the capped A. This is the cost of building the full list
  of positions before the window cuts it.

## What the results show

* **The pattern of B answers OP2 for criteria that read aggregates.** Each event that changes an
  aggregate carries it, and the criterion reads the latest event.
  * The record stays complete: every carried total is checked at its admission and again at replay.
  * Admission costs about the same at every length.
* **A window bounds what a criterion means, but in 0.1.5 not what it costs.** The index answers `count`
  and `last` by binary search. For `all` with a window it builds the full list first. Narrowing the
  window before building the list is a change for a later release of ZTES Minimal.

## What the results do not show

* The times are of one implementation on one machine, measured once per size for the registered
  verdicts. On a shared machine they vary from run to run by tens of percent. An earlier run, before the
  post-hoc analysis was added, gave the same verdicts.
* Nothing here concerns the cost of the calculus in general, or of other implementations.

## Run it

```bash
python experiments/admission-cost/run.py            # about four minutes, with the post-hoc medians
python experiments/admission-cost/run.py --check    # about ten seconds: the decisions and records, not the times
python -m ztes run experiments/admission-cost/systems/b-250
```

## Files

| File | Contents |
|---|---|
| [`DESIGN.md`](DESIGN.md) | the registered design, Change 1 before the first measurement, and Change 2, the post-hoc analysis |
| `run.py` | the three writings at every size, the times, the exponents, the post-hoc analysis |
| `systems/` | the three systems at n = 250: [`a-250`](systems/a-250/), [`b-250`](systems/b-250/) and [`c-250`](systems/c-250/) |
| `results/results.json` | the decisions, the times, the exponents, the verdicts and the post-hoc analysis |
| `results/records.json.gz` | the records at n = 250 |
