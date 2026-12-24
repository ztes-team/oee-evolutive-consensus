# X6: security under interleavings

**Question.** §7.3 of the [paper](../../README.md) states that TOCTOU attacks, races between agents
and reentrancy cannot occur when every effect passes one atomic admission boundary. Is that so when
the same requests meet a mechanism that checks and then acts, and when they meet ZTES, run by its
agenda and by parallel workers that race for the record? The [design](DESIGN.md) was registered
before the first run.

**Answer.** Every prediction holds. The same policy fails exactly where the check is separated from
the action, and never in ZTES.

## Results

**Part A: two agents race.** Each requests 15,000 to XY; the cap is 20,000.

| Interleaving of check (c) and action (a) | Transfers made | Total |
|---|---|---|
| c A, a A, c B, a B | A | 15,000 |
| c A, c B, a A, a B | A, B | **30,000** |
| c A, c B, a B, a A | B, A | **30,000** |
| c B, c A, a A, a B | A, B | **30,000** |
| c B, c A, a B, a A | B, A | **30,000** |
| c B, a B, c A, a A | B | 15,000 |

* **Check-then-act:** in 4 of the 6 interleavings both checks run on a state that does not yet hold
  the other transfer, and the cap is exceeded.
* **ZTES, agenda:** in both orders of the agents one decision is admitted and the other refused, a
  total of 15,000. The record replays.
* **ZTES, 20 runs by parallel workers:** every run admits exactly one transfer and refuses the
  other, and replays. Agent A won 17 runs, B 3 (a race, reported, not predicted). A worker that loses
  the race for a position judges again on the record that holds the other decision, because that
  decision is in its event horizon.

**Part B: reentrancy.** The attacker has a credit of 10,000 and the pool holds 100,000.

| | Payments | Paid | What the check saw |
|---|---|---|---|
| the contract as written: pay, let the callback re-enter, debit on return | 10 | 100,000 | each of the 10 calls saw a credit of 10,000; the monitor finds every call consistent; the credit ends at −90,000 |
| ZTES: each call judged on the record | 1 | 10,000 | calls 2–10 are refused with the cause `credit`; the record replays |

## What the results show

* **The failures belong to the boundary, not to the policy.** The three mechanisms apply the same
  rule. The contract and the check-then-act guardrail are each consistent at every step they
  check, and still wrong in sum, because what they check is not what they commit.
* **The monitor of the contract is a one-dimensional verifier** (Theorem 1 (iii)). It sees ten calls,
  each consistent with the state it saw, and finds nothing wrong.
* **In ZTES a call cannot run inside another.** The re-entrant call is the next candidate and is
  judged on the record that already holds the payment.
* **Parallel workers do not reopen the gap.** The order of the record is decided by one conditional
  append, and a judgment made on an older prefix is made again on the newer one.

## What the results do not show

* The three mechanisms apply one policy, so the failures belong to the boundary, not to the policy.
  The study does not compare policies.
* The assumptions that §10 of the paper names are kept: no effect bypasses the record, and commit and
  admission are one step. Relaxing them is not studied.
* The workers run as threads of one process, on a record held in memory. A distributed store is not
  studied.

## Run it

```bash
python experiments/security-interleavings/run.py            # under a second
python experiments/security-interleavings/run.py --check    # computes again and compares
python -m ztes run experiments/security-interleavings/systems/reentry
```

## Files

| File | Contents |
|---|---|
| [`DESIGN.md`](DESIGN.md) | the registered design and its predictions |
| `run.py` | the six interleavings, the contract, the systems of ZA and Z, the 20 runs by workers |
| `systems/` | the ZTES systems, as `run.py --write` writes them: [`race-ab`](systems/race-ab/), [`race-ba`](systems/race-ba/) (Part A, the two orders of the agents) and [`reentry`](systems/reentry/) (Part B) |
| `results/results.json` | every outcome and the predictions |
| `results/records.json.gz` | the records of the agenda runs and of Part B (the records of the workers differ from run to run) |

The systems of the agents are written by [`experiments/agents.py`](../agents.py), shared with X7.
