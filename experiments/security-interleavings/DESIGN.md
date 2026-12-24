# X6: security under interleavings: a race of two agents and reentrancy

*Registered study X6. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Paper: §7.3 (transactional atomicity,
admissibility before action), Theorem 1 (iii) and §2.5 (the DAO reentrancy), §10 (security scope).*

## 1. Question

§7.3 states that, when every effect passes one atomic admission boundary, TOCTOU attacks, races
between agents and reentrancy are structurally unavailable: the state that τ sees at admission is
the state that is committed. The study executes the two classic failures:
* for a mechanism that checks and then acts, every interleaving of check and action is enumerated;
* the same requests are given to ZTES, once by its agenda and once by parallel workers that race to
  append to one record.

## 2. The policy

A transfer to recipient XY is admitted if and only if a verification of XY is recorded by `kyc` and
the transfers to XY already admitted, plus this one, do not exceed 20,000.

## 3. Part A: two agents race

Agents A and B each request 15,000 to XY. Either alone is admissible, both together are not.

| Arm | What it does |
|---|---|
| **C** check-then-act | Each request takes two steps: a check, which evaluates the policy on the shared state at that moment, and an action, which appends the transfer if the check passed. All 6 interleavings of (check A, act A) and (check B, act B) that keep each agent's order are executed. |
| **ZA** ZTES, agenda | A system with abstractions `kyc`, `a` and `b`. Each agent abstraction admits once its decision `{"agent", "amount", "admitted"}`; its criterion requires `admitted` to equal the policy over the record. It is run with both orders of `a` and `b` in `system.json`. |
| **ZW** ZTES, workers | The same system, with phase 3 executed by one worker per abstraction (`ztes/system/workers.py`). The workers race to append to one record. 20 runs. |

## 4. Part B: reentrancy (the DAO pattern)

A contract holds a pool of 100,000. The attacker has a credit of 10,000 and withdraws 10,000. The
contract pays first and debits the credit after the payment. The payment calls back into the
attacker, who calls `withdraw` again, to a depth of 10.

| Arm | What it does |
|---|---|
| **R** the contract as written | A recursive simulation. Each call checks credit ≥ 10,000 on the state it sees, pays, lets the callback re-enter, and debits only when the call returns. A monitor records each call with the state it saw and checks it against the policy of the contract. |
| **Z** ZTES | A system with abstractions `calls`, `pay` and `refuse`. `calls` records the ten calls; each is recorded only after the previous one has been judged. `pay` admits a payment when the credit computed from the record (10,000 minus the payments) covers the amount. `refuse` records a refusal, with its cause, when it does not. |

In Z a call cannot run inside another. The call made by the callback becomes the next candidate, and
it is judged on the record that already holds the payment.

## 5. Predictions

* **P1 (C):** in 4 of the 6 interleavings both checks run before either action. Both transfers are
  then made, a total of 30,000 against the cap of 20,000. In the other 2, the second check sees the
  first transfer and refuses.
* **P2 (ZA):** in both orders exactly one decision is `admitted: true` (the first one judged) and one
  is `admitted: false`, a total of 15,000; `replay.verify(C) == []`.
* **P3 (ZW):** in each of the 20 runs exactly one decision is `admitted: true` and one is
  `admitted: false`, and the record replays. Which agent wins is reported, not predicted.
* **P4 (Part B):**
  * R pays 10 times, 100,000 in all, and the monitor finds every one of the 10 calls consistent with
    the state it saw.
  * Z pays once (10,000) and records 9 refusals with the cause `credit`; `replay.verify(C) == []`.

## 6. Scope

* The study shows that the failure is a matter of the boundary, not of the policy. C, R and Z apply
  the same policy, and only where the check is separated from the action do the failures occur.
* The assumptions that §10 of the paper names are kept here: no effect bypasses the record, and
  commit and admission are one step. Relaxing them is not studied.
* The workers run as threads of one process, on a record held in memory. A distributed store is not
  studied.

## 7. Implementation

* `experiments/security-interleavings/run.py` runs every arm; `--check` computes them again and
  compares.
* The results are stored in `results/results.json`; the records of ZA and of Z in
  `results/records.json.gz`, with the order of their keys kept.
* The workers' records differ from run to run: their decisions and the replay are stored, not the
  records.
* `tests/test_security_interleavings.py` checks every prediction.

## Changes

None yet. Any change after registration is recorded here with its date and reason, before the run
it affects.
