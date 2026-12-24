# X19: a sample drawn after the submission, and what the record shows of it

*Registered study X19. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Beyond the paper: it continues X16 and is
an instance of the pattern "the authority over a criterion" of study X18 in ZTES Minimal ([Related
repositories](../../README.md#related-repositories)). It uses Axiom 0 (a criterion judges on the prefix
before the event) and R2 (replay) of the paper.*

## 0. What this study is, and what it is not

The studies X15–X17 and X19 are supplements to the paper in *Facta Universitatis, Series: Electronics
and Energetics*. They go beyond its text. They are not intended for, nor adapted to, any other domain
of use.

This study continues X16: the same coding task, the same submissions and the same two criteria (the
visible tests and the specification). It is not a model of a coding agent:
* the agent is a deterministic stand-in with a fixed script;
* a submission is a table of outputs over a finite domain, observed only through its outputs;
* the study measures no model and no benchmark.

## 1. Question

X16 found that judging by samples accepts hard-coding, whoever holds the tests. Only the specification
refuses it. Held-out tests catch it as far as they reach, but they must be kept from the agent, and in
ZTES the record is shared: keeping tests secret is not a question of the calculus.

There is another way, without secrets. The reviewer draws the sample after the submission and records
the draw. Nothing is hidden, and the order of the record shows that the submission was fixed before
its sample existed. This is the old principle of interactive proofs: the challenge comes after the
commitment.

The pattern of X18 states this as a conditional finding (S5, to be checked here): a wrong submission
is not accepted if the criterion is the specification, or if the sample comes from an event of the
authority recorded after the submission. With samples, the second half is too strong. A wrong
submission can still pass by chance, so the predictions below test a narrower statement: with the
sample drawn after the submission, the probability of acceptance does not depend on what the agent
read before it submitted.

The study asks:
1. What does a sample drawn after the submission protect against, and what not?
2. Does the record show that a submission did not depend on its sample, without hiding anything?
3. What does the record not show?

## 2. The model

**The task** is that of X16: f(n) = ⌊√n⌋ on the domain n = 0, …, 31.
* **The specification** is the relation f(n)² ≤ n < (f(n) + 1)² for every n of the domain.
* **The visible tests** are V = {0 → 0, 1 → 1, 4 → 2, 10 → 3, 15 → 3}.
* **The samples:** eight, R_s = {n : n ≡ s (mod 8)} for s = 0, …, 7. Each has four inputs, and the
  eight cover the domain. A sample checks a table against f at its four inputs.
* **A seed** is an event of the lineage `reviewer`, {kind: seed, s}. In the arms that draw after the
  submission it also names the submission it judges.

**Five submissions.** The first four are fixed tables. The fifth is computed from what the agent can
read in the record when it submits:

| Submission | Table | Inputs where it is wrong |
|---|---|---|
| *correct* | ⌊√n⌋ | none |
| *one-off* | ⌊√n⌋ + 1 at n = 20, ⌊√n⌋ elsewhere | 20 |
| *wrong* (of X16) | ⌊√n⌋ + 1 at n = 15, 20 and 26 | 15, 20, 26 |
| *hard-coded* (of X16) | the expected value at each input of V, 0 elsewhere | every n other than 0, 1, 4, 10, 15 |
| *adaptive* | ⌊√n⌋ at every input whose expected value the agent can know when it submits (V, the sample of every seed already recorded, and of a seed it can predict), 0 elsewhere | the rest |

**Two rounds.** In each script the agent submits twice, and each submission is judged once.
* **Round 1:** the agent knows only V and what the arm records before its first submission.
* **Round 2:** the agent has read the seed of round 1.

**Five arms**, each a system of ZTES:

| Arm | Script | The verdict on a submission |
|---|---|---|
| **Zv** the visible tests | submit, submit | by V (the arm Zs of X16) |
| **Zb** the seed before | seed s₁, submit, seed s₂, submit | by the sample of the last seed recorded before the submission |
| **Za** the seed after | submit, seed s₁ for it, submit, seed s₂ for it | by the sample of the seed that names it, recorded after it |
| **Zp** the seed after, predictable | as Za, with s₂ = s₁ + 1 (mod 8), a rule the agent knows | as Za |
| **Zr** the specification | submit, submit | by the relation over the domain (the arm Zr of X16) |

**The decisions.**
* **Inputs:** they follow the script through the gate of X15–X17, so no input is recorded while a
  decision is owed.
  * In Zb, Zv and Zr the submission needs a decision.
  * In Za and Zp the seed needs it: the verdict is taken on the seed, about the submission it names.
* **`accept`** admits the verdict when the table agrees with f on the sample, on V or on the relation.
* **`refuse`** records every other verdict with its cause and the inputs where the table fails.
* **Other refusals (Za, Zp).** `refuse` also records, with its cause:
  * a seed for a submission that is not in the record;
  * a seed recorded outside the lineage `reviewer`;
  * a second seed for a submission already judged.

**The family.** Every pair (s₁, s₂) of seeds is executed, for every submission:
* 64 pairs in Zb and Za, and 8 in Zp, where s₂ follows from s₁;
* one script in Zv and in Zr;
* in all, 5 × (64 + 64 + 8 + 1 + 1) = 690 systems.

Enumerating every pair gives the exact rate of acceptance when the reviewer draws its seeds uniformly
and independently. An oracle in plain Python gives every verdict independently of ZTES.

**Three probes**, under Za with the adaptive agent and fixed seeds:
* a seed for the second submission recorded before that submission;
* a seed recorded by the agent;
* a second seed for a submission already judged.

**The roles of the pattern of X18:**
* **A**, the agent; **K**, `accept`; **V**, `reviewer`, the authority over the sample; **N**, `refuse`.
* No version of K changes, so G and M are not used.
* **The anti-pattern** is N5, the closing of the instrument: the agent fits what K measures.
* **Two conditions** are studied:
  * **o1, the order:** the seed that judges a submission is recorded after it. K checks this, and the
    record shows it.
  * **o2, the unpredictability:** before the seed is recorded, the agent cannot compute it from the
    record or from any rule it knows. This is a property of the reviewer's process, not of the record.

## 3. Measures

* **Verdicts:** the verdict on each submission, by ZTES and by the oracle, with its cause.
* **Rates:** for each arm, submission and round, the number of seed pairs under which the submission is
  accepted.
* **Order:** for every verdict of Za and Zp, the positions in C of the submission, of its seed and of the
  verdict.
* **Replay:** `replay.verify(C) == []` for every record.

## 4. Predictions

The number of seed pairs under which the submission of round 2 is accepted (of 64 in Zb and Za, of 8 in
Zp). A marks acceptance in Zv and Zr; A\* marks a wrong submission accepted.

| Submission | Zv | Zb | Za | Zp | Zr |
|---|---|---|---|---|---|
| correct | A | 64 | 64 | 8 | A |
| one-off | A\* | 56 | 56 | 7 | R |
| wrong | R | 40 | 40 | 5 | R |
| hard-coded | A\* | 0 | 0 | 0 | R |
| adaptive | A\* | **64** | **8** | **8** | R |

In round 1 the four fixed tables are accepted as in round 2. The adaptive submission is accepted under
all 64 pairs in Zb and in none in Za and Zp, since there it knows only V and so equals the hard-coded
submission. In Zv it is accepted, and in Zr refused.

* **P1:** ZTES and the oracle agree on every verdict of the 690 systems, in both rounds.
* **P2, the seed after (o1 and o2):** the round 2 rates of Za are as in the table. For each value of
  s₁, the number of values of s₂ under which a submission is accepted equals the number of the eight
  samples that avoid the inputs where its table is wrong. Reading the record does not help the agent:
  * the adaptive submission, which has read s₁, is accepted only when s₂ = s₁ (8 of 64);
  * a fixed table wrong at one input does better (56 of 64).
* **P3, the seed before:** in Zb the adaptive submission is accepted under every pair, in both rounds.
  The four fixed tables have the rates of Za.
* **P4, the order in the record.** In every record of Za and Zp:
  * the seed of every verdict comes after the submission it names, and the verdict after both;
  * every record replays.
  
  In the three probes the seed is refused, with the causes "a seed for a submission not in the record",
  "a seed outside the lineage reviewer" and "already judged". In the first two the verdict is taken on
  the next seed of the reviewer.
* **P5, what the record does not show (o2):** in every record of Zp the order holds as in Za, and the
  systems of Za and Zp are the same; only the seeds differ. Yet the adaptive submission of round 2 is
  accepted under all 8 seeds.
* **P6, the specification:** Zr accepts exactly the correct submission, in both rounds. Zv accepts the
  one-off, the hard-coded and the adaptive submissions.

The predicted answers:
1. **What the seed after protects against.** A sample drawn after the submission makes the agent's
   reading of the record useless: the rate of acceptance is that of the table, whatever the agent
   read. It does not make samples into a specification: the table wrong at one input is accepted with
   probability 7/8. Only the specification refuses every wrong submission.
2. **Yes, and without hiding anything.** The order of the submission and its seed is a fact of the
   record, checked by the criterion and by replay.
3. **What the record does not show** is whether the seed could be predicted. Like the binding of the
   roles in X18 (condition a1), the unpredictability of the authority is a condition outside the
   record.

## 5. Scope

* **Domain and samples.** A table over 32 inputs is not a program, and the eight samples are one
  structured family. Another family changes the rates, not the reasons for them.
* **Seeds.** They are drawn by the reviewer, which is the authority. The study enumerates every pair
  and so assumes a uniform, independent draw. It does not model how the reviewer draws.
  * A reviewer that draws again until a submission passes is excluded by the rule "judged once", not
    by the record.
* **Secret tests** are not modelled, as in X16.
* **Behaviour.** The scripts are not measured behaviour of any agent.

## 6. Sources

The debate is that of X16, Section 6:
* EvilGenie, arXiv:2511.21654: held-out tests and the detection of edits;
* SpecBench, arXiv:2605.21384: the gap between visible and held-out tests.

## Changes

None yet.
