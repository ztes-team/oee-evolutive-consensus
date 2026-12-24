# X9: two cases of §2.5 as models of the decision at the admission boundary: The DAO and the 737 MAX

*Registered study X9. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Paper: §2.5
(adjacent domains), Theorem 1 (ii) and (iii), Lemma 2, the corollary on projection-dependent bypass
and Theorem 2 (§6.4–6.5), §7.3 (reentrancy as structurally unavailable). The paper's sources for the
two cases are [20] (Atzei et al.) and [22] (JATR).*

## 0. What this study is, and what it is not

The two case models are supplements to the paper in *Facta Universitatis, Series: Electronics and
Energetics*. They are not intended for, nor adapted to, any other domain of use.

The paper cites the DAO reentrancy (2016) and the Boeing 737 MAX (2018–2019) as instances of OEE
incompleteness. This study models, for each case, **only the logic of the decision at the boundary
where an action is admitted**:
* which inputs the deciding code read;
* what it checked;
* when it changed its state.

All of these are taken from the published reports and analyses listed in Section 7. The study then
gives the same inputs to the logic as it was, to the logic as it was corrected, and to ZTES, where
the criterion is evaluated over the record.

It is not a reconstruction of either event:
* there is no model of a blockchain, of an aircraft, of its flight dynamics, or of its crew;
* the numbers of steps are parameters, not historical counts, except where a value is quoted from a
  report and marked so;
* the study makes no claim about what would have happened in the accidents;
* it does not assess responsibility beyond what the cited reports state.

In the two accidents of the 737 MAX, Lion Air 610 on 29 October 2018 and Ethiopian Airlines 302 on
10 March 2019, 346 people died.

## 1. Question

For each case:
1. Which of the two gaps that the paper distinguishes does the original logic have?
   * **G1, projection:** the deciding code reads a projection that discards a coordinate on which
     admissibility depends (Lemma 2).
   * **G2, history:** the deciding code does not read what it has itself already admitted.
2. Does the correction that was adopted close exactly those gaps?
3. Does a criterion over the record make the same decisions as the correction, with the reason for
   each decision in the record?

The paper names one dimension for each case:
* fractal incompleteness for the DAO (Theorem 1 (iii));
* the loss of the identity of a sensor for the 737 MAX (Lemma 2).

The study tests whether one dimension is enough to describe what the sources report.

## 2. Part A: the split of The DAO

### What the sources describe (Section 7, A1–A5)

The function `splitDAO` runs in this order:
1. It computes the funds to move as `balances[msg.sender] · splitBalance / totalSupply`, with
   `splitBalance` and `totalSupply` taken from a snapshot of the proposal.
2. It moves those funds to the child DAO.
3. It emits `Transfer(msg.sender, 0, balances[msg.sender])`, the event that records the burning of
   the tokens.
4. It calls `withdrawRewardFor(msg.sender)`. That calls `payOut`, which sends ether with
   `_recipient.call.value(_amount)()` and so runs the code of the recipient.
5. Only after that call returns does it reduce `totalSupply` and set `balances[msg.sender] = 0`.

A recipient whose code calls `splitDAO` again therefore finds the same balance and the same snapshot,
and moves the same amount again (A2).

The record of the burning (step 3) exists before the external call. A contract, however, cannot read
the event log, not even the log of its own events (A5). The deciding code reads only the state, which
is updated last.

About 3.6 million ether were moved this way on 17 June 2016 (A4).

### The model

* A pool, an attacker with a token balance b, and a snapshot (S, T) with S/T = 1, so each split
  moves f = b.
* The re-entrant depth D is a parameter: D = 10, the figure of the paper (§2.5, Theorem 1 (iii)),
  with D ∈ {1, 2, 5, 10} as a sweep. The sources do not agree on the depth reached in the actual
  attack.

| Arm | Logic |
|---|---|
| **R** as written | steps 1–5 above; the recipient calls `splitDAO` again from step 4, up to depth D |
| **F** as corrected | the same, with the balance zeroed before the external call (checks–effects–interactions) |
| **M** a monitor of R | sees each call as the tuple (sender, balance, snapshot, amount) and checks it against the rule of step 1 on that state: the one-dimensional verifier of §2.5 |
| **Z** ZTES | a request to split is admitted when the record shows tokens not yet moved; an admitted split records the burning; a re-entrant request is the next candidate, judged on the record that already holds the burning, and is refused with its cause |

R, F and M are written as plain Python, line for line after the order of the sources. Z is a ZTES
system.

## 3. Part B: the decision of MCAS on the 737 MAX

### What the sources describe (Section 7, B0–B5)

**The original MCAS:**
* It commanded airplane-nose-down stabilizer trim when the angle of attack of one sensor (one at a
  time) exceeded a threshold, with the flaps retracted and the autopilot off (B0, B1, B3).
* The pilots could stop a command with the trim switches. If the elevated angle of attack persisted,
  MCAS commanded another nose-down input about 5 seconds after the pilots' trim (B1).
* The FAA lists as separate safety issues the use of a single AOA sensor (#1), "MCAS reset generates
  repetitive MCAS commands" (#2), the trim authority of MCAS (#3) and the AOA DISAGREE message (#5)
  (B3).
* On Lion Air 610 a replaced sensor had a bias of 21 degrees, and the AOA DISAGREE alert was not
  working on the airplane (B2). On Ethiopian 302 the left sensor gave erroneous values shortly after
  takeoff (B5).

**The corrected MCAS** (B3, B4):
* it requires both sensors;
* it is inhibited if they differ by 5.5 degrees or more with the flaps retracted;
* it activates at most once per sensed event of elevated angle of attack;
* its command never exceeds what the pilot can counter with the control column.

Safety Issue #3 concerns the magnitude of a command, which belongs to the dynamics of the airplane.
It is outside the model.

### The model

A sequence of opportunities. At each, the inputs are:
* the two AoA values, as a pair: above or below the threshold;
* whether the two sensors differ by 5.5 degrees or more;
* flaps up and autopilot off (both true throughout);
* whether the pilots trimmed since the last command, which re-arms the original logic;
* whether a new event of elevated angle of attack has begun, after the angle fell below the
  threshold.

The measure is the number of nose-down commands admitted. Nothing about the motion of the airplane
is modelled.

| Arm | Logic |
|---|---|
| **O** original | one sensor; a command at each opportunity at which that sensor is above the threshold and the logic is re-armed |
| **S** two sensors only | both sensors above the threshold and not differing by 5.5° or more; re-armed after the pilots' trim, as O |
| **H** history only | one sensor, as O; at most one command per event |
| **F** corrected | both sensors, not differing by 5.5° or more, at most one command per event (B4) |
| **Z** ZTES | the inputs are recorded events; a command is admitted when the record shows both sensors above the threshold and not disagreeing, and no command since the beginning of the current event; otherwise the opportunity is recorded with its cause |

S and H are not designs that anyone proposed. They separate the two parts of the correction, so that
each gap can be seen alone.

### Scenarios

N is the number of opportunities per event. N = 10 is a parameter, not a historical count, with
N ∈ {1, 5, 10, 20} as a sweep.

| Scenario | Inputs |
|---|---|
| B-1 erroneous single sensor | the MCAS-side sensor reads high (a bias of 21°, B2); the other reads normal; the pilots trim after each command; one event of N opportunities |
| B-2 genuine elevated angle of attack | both sensors high and in agreement; the pilots trim after each command; one event of N opportunities |
| B-3 two genuine events | as B-2, two events of 3 opportunities each, separated by the angle falling below the threshold |
| B-4 small disagreement | both sensors high, differing by 3°; one event of N opportunities |

## 4. Predictions

### Part A (D = 10, f = b)

* **A1:**
  * R moves 10 · f to the child DAO;
  * the log of R holds 10 burning events of b each, 10 · b in all, while `totalSupply` falls by b
    once;
  * F moves f once.
* **A2:** Z moves f once and records 9 refusals, each with the cause "no tokens"; its decisions equal
  those of F; `replay.verify(C) == []`.
* **A3 (Theorem 1 (iii)):**
  * M sees one tuple ten times and finds every call consistent with its rule;
  * in the record of Z the ten requests have ten distinct coordinates (their position in the call
    tree and their `prev`), and admissibility differs between them: one admitted, nine refused.
* **A4 (sweep):** for every D, R moves D · f and Z moves f with D − 1 refusals.

The predicted answer to question 1 for the DAO is both gaps:
* G1 as the paper states it: the deciding code cannot tell the levels of the call tree apart;
* G2 as well: the burning was recorded at step 3, but in a log that the deciding code cannot read.

### Part B, the number of nose-down commands

| Scenario | O | S | H | F | Z |
|---|---|---|---|---|---|
| B-1 erroneous single sensor | 10 | 0 | 1 | 0 | 0 |
| B-2 genuine, one event | 10 | 10 | 1 | 1 | 1 |
| B-3 genuine, two events | 6 | 6 | 2 | 2 | 2 |
| B-4 small disagreement | 10 | 10 | 1 | 1 | 1 |

* **B1 (two gaps):**
  * S, which adds only the second sensor, closes B-1 but not B-2. This is G1, the gap of Lemma 2: O
    sees the same input in B-1 and B-2 and cannot tell them apart.
  * H, which adds only the history, limits B-1 to one command but not to none. This is G2, the
    pattern of fragmentation in X5 (scenario S1).
  * Only both together, F, give 0 in B-1 and 1 per event in B-2 to B-4.
* **B2:**
  * Z makes the same decisions as F in every scenario, and its record replays;
  * each refused opportunity is recorded with its cause, "disagree" or "already in this event".
* **B3 (sweep):** the counts of O and S grow with N; those of H, F and Z do not.

The predicted answer to question 1 for the 737 MAX is both gaps. The paper names G1.

## 5. Scope

* The study models decisions, not physics or people. A count of nose-down commands is not a measure
  of what happened to an airplane.
* The corrected logic F was built in conventional software. The study shows that it is a criterion
  over the history of inputs and decisions, which ZTES evaluates over its record. In the terms of
  Theorem 2 and its corollary, the correction is a correction of the specification of τ, not a fix
  of a runtime error. The study does not claim that a substrate prevents accidents.
* In both cases the distinguishing information existed in the system but not in what the deciding
  code read: the event log of the DAO, and the second sensor and the AOA DISAGREE comparison of the
  737 MAX. The study reports this as an observation about the two cases. It is not a general claim.
* The values quoted from reports are used as they are stated there; the rest are parameters.

## 6. Relation to the other studies

* X5, scenario S1: fragmentation of a transfer, a decision that does not read its own history (G2).
* X6, part B: reentry of a contract in a simplified form. X9 follows the order of `splitDAO` as the
  sources give it, with the burning event before the external call.

## 7. Sources

**The DAO.**
* A1. N. Atzei, M. Bartoletti, T. Cimoli. A survey of attacks on Ethereum smart contracts. Principles
  of Security and Trust (POST 2017), LNCS 10204, 164–186. Reference [20] of the paper.
* A2. P. Daian. Analysis of the DAO exploit. Hacking, Distributed, 18 June 2016. The order of
  operations in `splitDAO`, `withdrawRewardFor` and `payOut`, and that the funds moved are the same
  at every call.
* A3. The source code of The DAO, `DAO.sol` and `ManagedAccount.sol`, version 1.0.
* A4. V. Buterin. Critical update re: DAO vulnerability. Ethereum Foundation blog, 17 June 2016 (the
  recursive call). WithSecure Labs, The hack that changed the blockchain perspective, 11 August 2016
  (3.6 million ETH, about a third of the funds of The DAO).
* A5. Solidity documentation, Contracts: Events. The log and its event data are not accessible from
  within contracts, not even from the contract that created them.

**The 737 MAX.**
* B0. Joint Authorities Technical Review. Boeing 737 MAX Flight Control System: Observations,
  Findings, and Recommendations. October 2019. Reference [22] of the paper.
* B1. NTSB. Assumptions Used in the Safety Assessment Process and the Effects of Multiple Alerts and
  Indications on Pilot Performance. Safety Recommendation Report ASR-19-01, September 2019.
* B2. KNKT (National Transportation Safety Committee, Indonesia). Final report KNKT.18.10.35.04 on
  the accident of PT Lion Mentari Airlines, Boeing 737-8 (MAX) PK-LQP, 29 October 2018. October 2019.
* B3. FAA. Summary of the FAA's Review of the Boeing 737 MAX. 18 November 2020. Safety Issues #1–#3
  and #5.
* B4. FAA. Airworthiness Directive 2020-24-02, 85 FR 74560, 20 November 2020.
* B5. EAIB (Ethiopian Aircraft Accident Investigation Bureau). Final report on the accident of
  Ethiopian Airlines flight 302, Boeing 737-8 (MAX) ET-AVJ, 10 March 2019. 23 December 2022, with the
  comments of the NTSB (January 2023).

## Changes

**Change 1** (24 December 2026, before the first run). B3 is checked as: the counts of O and S are
proportional to N, and those of H, F and Z do not depend on N. The two readings agree except for S in
B-1, which by the table of B1 makes no command at any N, so its count stays 0 rather than growing.
