# X7: fixed points and fair orders

**Question.** Corollary 1 of the [paper](../../README.md) obtains a fixed point of admission from
Tarski's theorem when each component of the criterion is monotone. It notes that different fair
orders may reach different fixed points. What happens under every order of the scheduler for a
criterion with a cumulative cap, which is not monotone in the sense of §8.4, and for a monotone
control? And what does the set operator of the corollary do with the same candidates? The
[design](DESIGN.md) was registered before the first run.

**Answer.** Every prediction holds. With the cap, the order decides which of two incomparable fixed
points is reached. With the monotone control, one outcome is reached through six different histories.
The set operator admits, for the cap, a set that no order of admission can reach.

## Results

Agents a, b and c propose transfers to XY of 12,000, 9,000 and 8,000 at once.

| Order of the agents (= order of judgment) | K, cap 20,000: admitted | total | M, monotone: admitted |
|---|---|---|---|
| a, b, c | a, c | 20,000 | a, b, c |
| a, c, b | a, c | 20,000 | a, b, c |
| c, a, b | a, c | 20,000 | a, b, c |
| b, a, c | b, c | 17,000 | a, b, c |
| b, c, a | b, c | 17,000 | a, b, c |
| c, b, a | b, c | 17,000 | a, b, c |
| the set operator F(C) = C ∪ {e : τ(C, e)} | **a, b, c in one step** | **29,000** | a, b, c |

* **K:**
  * two fixed points, {a, c} and {b, c}, each reached from three orders;
  * {a, c} exactly when a is judged before b;
  * neither contains the other, so neither is least;
  * every end is within the cap, and every record replays.
* **M:** the same outcome from all six orders, in six different records.
* **Every end is a fixed point:** one more phase 3 on each final record admits nothing.
* **K by 20 runs of parallel workers:** 10 runs ended in {a, c}, 10 in {b, c}; all within the cap,
  and all replay.

## What the results show

* **Corollary 1 is precise about what it needs.**
  * A monotone criterion gives one outcome whatever the order (M), even though the histories that
    reach it differ. This is the same pattern as the passage of ZTES Minimal: one outcome, different
    histories.
  * The cap is not monotone (K). Admission one at a time still ends, because the candidates are
    finite and the record only grows, but the order then chooses among incomparable fixed points.
  * Under a race between workers, which fixed point is reached is decided by the race. It is
    recorded, and replay accepts either.
* **The set operator is not a model of admission for such a criterion.** It judges every candidate
  against the same record and admits 29,000, which no order of Axiom 0 reaches. With one admission
  at a time ([Conditions, U2](../../docs/conditions.md#u2-monotone-criteria-and-the-fixed-point-corollary-1-8384)),
  every end is admissible.

## What the results do not show

* Termination here follows from the finite set of candidates and the growth of the record, not from
  monotonicity.
* Criteria over windows of the record, which OP3 leaves open, are not treated here; X13 measures what
  a window costs.

## Run it

```bash
python experiments/fixed-points/run.py            # under a second
python experiments/fixed-points/run.py --check    # computes again and compares (the worker runs are checked by their predictions)
python -m ztes run experiments/fixed-points/systems/K-abc
```

## Files

| File | Contents |
|---|---|
| [`DESIGN.md`](DESIGN.md) | the registered design and its predictions |
| `run.py` | the twelve agenda runs, the 20 runs by workers, the set operator, the predictions |
| `systems/` | the ZTES systems with the agents in the order a, b, c, as `run.py --write` writes them: [`K-abc`](systems/K-abc/) (the cap) and [`M-abc`](systems/M-abc/) (the monotone control); the study runs each in all six orders |
| `results/results.json` | every outcome, the frequencies of the workers, the predictions |
| `results/records.json.gz` | the twelve agenda records |

The systems are written by [`experiments/agents.py`](../agents.py), shared with X6.
