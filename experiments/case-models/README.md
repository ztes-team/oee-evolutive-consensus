# X9: two cases of §2.5 as models of the decision at the admission boundary

The two case models are supplements to the [paper](../../README.md) in *Facta Universitatis, Series:
Electronics and Energetics*. They are not intended for, nor adapted to, any other domain of use.

**Question.** §2.5 cites the DAO reentrancy (2016) and the Boeing 737 MAX (2018–2019) as instances of
OEE incompleteness, one dimension each. From the published reports, the study models only the logic of
the decision at the boundary where an action is admitted: which inputs the deciding code read, what it
checked, and when it changed its state. It gives the same inputs to the logic as it was, as it was
corrected, and to ZTES. It asks which of two gaps each case has:
* **G1:** the deciding code reads a projection that discards a coordinate on which admissibility
  depends (Lemma 2);
* **G2:** the deciding code does not read what it has itself already admitted.

The [design](DESIGN.md) was registered before the first run. It lists the sources (the analyses of
the DAO contract, the NTSB, KNKT, EAIB and FAA reports, the JATR report cited by the paper) and the
limits of the study:
* no model of a blockchain, an aircraft, its flight dynamics or its crew;
* no claim about what would have happened in the accidents;
* no assessment of responsibility beyond what the reports state.

In the two accidents of the 737 MAX, 346 people died.

**Answer.** Every prediction holds. In both cases the logic as it was has both gaps, and the
correction that was adopted closes both. ZTES, evaluating the criterion over its record, makes the
same decisions as the correction and records the cause of each refusal. The paper names one dimension
for each case: fractal incompleteness for the DAO and the identity of a sensor for the 737 MAX. Both
hold, and the record shows a second one.

## Part A: the split of The DAO

`splitDAO` moves the funds, emits the event that records the burning of the tokens, calls the
recipient through `payOut`, and only then updates the balance and the total supply. A contract cannot
read the event log, not even its own.

The model: the attacker holds b = 1,000 tokens; the snapshot gives a rate of 1, so each split moves
f = 1,000 ether; the depth is D = 10, the figure of the paper. These numbers are parameters.

| Arm | Ether moved | Burnings in the log | Fall of the total supply | Decisions |
|---|---|---|---|---|
| R, as written | 10,000 | 10 × 1,000 | 1,000 | ten splits |
| F, corrected (effects before the call) | 1,000 | 1,000 | 1,000 | one split, nine of nothing |
| Z, ZTES | 1,000 | 1,000 (in the record) | 1,000 | one split admitted, nine refused, cause `no tokens` |

* **The monitor M** of R sees each call as (sender, balance, snapshot, amount). It sees one tuple ten
  times and finds every call consistent with its rule. This is the one-dimensional verifier of §2.5.
* **In the record of Z** the ten requests have ten distinct coordinates: their position in the call
  tree, `n` and `prev`. One is admitted and nine are refused, each judged on a record that already
  holds the burning. This is Theorem 1 (iii), fractal incompleteness: G1.
* **G2 as well.** The log of R records ten burnings of 1,000 tokens from an account that held 1,000.
  The burning was recorded at the third step of each call, but in a log that the deciding code cannot
  read. The decision read the state, which is updated last.
* **The sweep** D ∈ {1, 2, 5, 10}: R moves D · f, and Z moves f with D − 1 refusals.

## Part B: the decision of MCAS on the 737 MAX

The original MCAS read one angle-of-attack sensor at a time and was re-armed by the pilots' trim. The
correction (FAA AD 2020-24-02) requires both sensors, is inhibited when they differ by 5.5° or more,
and activates at most once per event of elevated angle of attack.

Two arms of the model were proposed by no one: S adds only the second sensor and H only the history.
They separate the two parts of the correction, so that each gap is seen alone. The threshold and the
true angles are parameters; the bias of 21° and the limit of 5.5° are quoted from the reports.

![Nose-down commands of five arms in four scenarios](figures/mcas-decisions.png)

*Ten readings per event (N = 10, a parameter); filled: a nose-down command, open: an opportunity
without one. In B-3 the angle falls below the threshold once and a second event begins.*

| Scenario | O original | S two sensors only | H history only | F corrected | Z ZTES |
|---|---|---|---|---|---|
| B-1 erroneous single sensor (bias 21°) | 10 | 0 | 1 | 0 | 0 |
| B-2 genuine, one event | 10 | 10 | 1 | 1 | 1 |
| B-3 genuine, two events of 3 | 6 | 6 | 2 | 2 | 2 |
| B-4 small disagreement (3°) | 10 | 10 | 1 | 1 | 1 |

* **G1, the gap of Lemma 2.** The original logic sees the same input in B-1 and B-2 and cannot tell an
  erroneous sensor from a genuine angle. The second sensor alone (S) closes B-1 but not the repetition
  in B-2.
* **G2, the history.** The history alone (H) limits the commands to one per event, but in B-1 that
  one command is still wrong. This is the pattern of fragmentation in [X5](../guardrail-limits/README.md)
  (scenario S1).
* **Only both together** (F) give no command in B-1 and one per event in B-2 to B-4.
* **ZTES** makes the decisions of F in every scenario, and its records replay. Every refused
  opportunity is in the record with its cause: `disagree` in B-1, `already in this event` in B-2 to
  B-4.
* **The sweep** N ∈ {1, 5, 10, 20}: the commands of O and S are proportional to N; those of H, F and
  Z do not depend on N.

## What the results show

In both cases the information that tells the cases apart existed in the system, but not where the
deciding code read: the event log of the DAO; the second sensor and the AOA DISAGREE comparison of the
737 MAX. In the terms of Theorem 2 and its corollary, the corrections are corrections of the
specification of τ, not fixes of a runtime error. Each made the decision read what it had not read
before. This is an observation about two cases, not a general claim.

## What the results do not show

* No blockchain, aircraft, flight dynamics or crew is modelled. A count of commands or of ether moved
  is not a measure of what happened.
* The numbers are parameters, except where a report is quoted; no claim is made about what would have
  happened in the accidents, and no responsibility is assessed beyond what the reports state.
* The corrected logic was built in conventional software. The study shows that it is a criterion over
  the history, which ZTES evaluates over its record. It does not claim that a substrate prevents
  accidents.

## Run it

```bash
python experiments/case-models/run.py            # under a second
python experiments/case-models/run.py --check    # computes again and compares
python -m ztes run experiments/case-models/systems/mcas-b-1
python experiments/case-models/plot.py           # the figure of Part B
```

## Files

* `DESIGN.md`: the registered design, the sources and one change recorded before the first run.
* `run.py`: the arms R, F, M and O, S, H, F as plain Python, after the order of the sources; the ZTES
  systems of Z (`--write`); the predictions.
* `systems/`: the ZTES systems of Z, as `run.py --write` writes them: [`dao-10`](systems/dao-10/) and
  [`mcas-b-1`](systems/mcas-b-1/), [`mcas-b-2`](systems/mcas-b-2/), [`mcas-b-3`](systems/mcas-b-3/) and
  [`mcas-b-4`](systems/mcas-b-4/), one per scenario. The sweeps use the same
  systems with other parameters.
* `plot.py`: the figure of Part B.
* `results/results.json`: every result. `results/records.json.gz` holds the records of Z.
