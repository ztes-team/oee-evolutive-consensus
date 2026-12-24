# X7: fixed points and fair orders (Corollary 1)

*Registered study X7. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Paper: Corollary 1 (§8.3), §8.4, OP1 and
OP3; [Conditions, U2](../../docs/conditions.md#u2-monotone-criteria-and-the-fixed-point-corollary-1-8384).*

## 1. Question

Corollary 1 obtains a fixed point of admission from Tarski's theorem when every component of the
criterion is monotone. It notes that different fair orders may reach different fixed points, each of
them admissible. The study executes this:
* on a criterion with a cumulative cap, which is not monotone in the sense of §8.4;
* on a monotone control.

Each is run under every order of the scheduler, and by parallel workers. The set operator of the
corollary is computed beside them.

## 2. The system

Abstractions `kyc` (the verification of XY) and three agents, `a`, `b` and `c`. They propose at
once transfers to XY of 12,000, 9,000 and 8,000. Each agent admits once its decision
`{"agent", "amount", "admitted"}`; its criterion requires `admitted` to equal the criterion of the
run over the record:
* **K (cap):** XY is verified by `kyc` and the admitted transfers to XY, plus this one, do not exceed
  20,000;
* **M (monotone control):** XY is verified by `kyc`.

## 3. Runs

* **Agenda:** K and M, each under the 6 orders of `a`, `b`, `c` in `system.json`.
* **Workers:** K, with phase 3 executed by one worker per abstraction; 20 runs.
* **Set operator:** F(C) = C ∪ {e : τ(C, e)}, iterated from the record that holds only the
  verification, with every candidate judged against the same C. It is computed in Python, because
  Z₀ admits one event at a time.

## 4. Predictions

* **P1 (K, agenda):** over the 6 orders exactly two admitted sets occur, each from 3 orders:
  * {a, c} (12,000 and 8,000) exactly when the decision of `a` is recorded before that of `b`;
  * {b, c} (9,000 and 8,000) otherwise.

  Every end is within the cap, and every record replays.
* **P2 (M, agenda):** all 6 orders admit all three transfers. The 6 records are distinct, since the
  decisions are recorded in different orders, but the outcome is one.
* **P3 (fixed points):** each final record is terminal. One more phase 3 on it admits no event.
* **P4 (set operator):**
  * for K it admits all three candidates in one step, a total of 29,000 above the cap;
  * for M it admits the same three transfers as every order.
* **P5 (K, workers):** each of the 20 runs ends in {a, c} or {b, c}, within the cap, and replays. The
  frequencies are reported, not predicted.

## 5. Scope

* Termination here follows from the finite set of candidates and the growth of the record, not from
  monotonicity.
* The study does not treat criteria over windows of the record, which OP3 leaves open.

## 6. Implementation

* `experiments/fixed-points/run.py` runs everything; `--check` computes it again and compares.
* The results are stored in `results/results.json`, the twelve agenda records in
  `results/records.json.gz`, with the order of their keys kept.
* `tests/test_fixed_points.py` checks every prediction.

## Changes

No change of the design.

**A note on the runs (24 December 2026).** After the first run, the `--check` of the driver was
corrected: it had compared the outcomes of the workers, which depend on a race. The study was then
run again.
* The agenda results of the two runs are identical.
* The workers ended in {a, c} 13 times and in {b, c} 7 times in the first run, and 10 and 10 in the
  second, which is stored.
* P5 holds in both runs.
