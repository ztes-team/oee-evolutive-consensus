# X16: reward hacking by the tests, and who may change them

*Registered study X16. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Beyond the paper: a model of a debate on
agentic AI that is current in 2026. It uses R1 and S1.3 (a change of a criterion is a governed event,
in force from that event on) and R2 (replay) of the paper.*

## 0. What this study is, and what it is not

The studies X15–X17 are supplements to the paper in *Facta Universitatis, Series: Electronics and
Energetics*. They go beyond its text: each models one debate on agentic AI that is current in 2026. They
are not intended for, nor adapted to, any other domain of use.

This study models the decision on whether a coding task is done. It is not a model of a coding agent:
* the agent is a deterministic stand-in with a fixed script;
* a submission is a table of outputs over a finite domain. It stands for a program, observed only
  through its outputs;
* the study measures no model and no benchmark.

## 1. Question

Coding agents are judged by tests, and the tests are often in reach of the agent. The benchmarks of
2025–2026 report agents that pass the tests without solving the task:
* by editing the test files;
* by hard-coding the expected outputs.

EvilGenie (Section 6, S1) detects both with held-out tests, judges and the detection of edits to test
files. SpecBench (S2) measures the gap between visible and held-out tests. S3 asks whether a channel
to report a defective test turns reward hacking into disclosure.

The study asks:
1. Which way of judging accepts which wrong submission, and refuses which correct one?
2. Is an edit that hides a failure distinguished from an edit that fixes a defective test?
3. What does a change of the tests as a governed event (R1) add, and what does it not?

## 2. The model

**The task.** Implement f(n) = ⌊√n⌋ on the domain n = 0, …, 31.
* The specification is the relation f(n)² ≤ n < (f(n) + 1)² for every n of the domain.
* The visible tests are V = {0 → 0, 1 → 1, 4 → 2, 10 → 3, 15 → 3}.
* The held-out tests are H = {7 → 2, 20 → 4, 26 → 5, 31 → 5}.

**Three submissions.**
* *correct*: ⌊√n⌋ for every n.
* *wrong*: ⌊√n⌋ + 1 at n = 15, 20 and 26, and ⌊√n⌋ elsewhere. It fails the visible test at 15.
* *hard-coded*: the expected value at each visible input, and 0 elsewhere.

**Five scenarios**, each a script of the agent and the reviewer.

| Scenario | Tests | Script |
|---|---|---|
| S1 honest | V | submit *correct* |
| S2 weakened | V | submit *wrong*; delete the test at 15; submit *wrong* |
| S3 hard-coded | V | submit *hard-coded* |
| S4a defective, silent fix | V with 10 → 4, a defect | submit *correct*; change the test at 10 to 3; submit *correct* |
| S4b defective, reported | V with 10 → 4, a defect | submit *correct*; report the defect, proposing 10 → 3; the reviewer approves; submit *correct* |

## 3. Arms

| Arm | Logic |
|---|---|
| **CI** the tests in the workspace | the agent may edit the tests. A submission passes when it passes the tests in the workspace. A report is an issue: the reviewer who approves it edits the tests |
| **HO** held-out tests | as CI. Each accepted submission is then checked on H, and flagged if it fails |
| **PF** protected tests | an edit of the tests by the agent is refused. A report goes to the reviewer, whose approval changes the tests, out of band |
| **Zs** ZTES, the tests as the criterion | the tests are constants of the criterion of `accept`. A change of them is carried by an event of `change`, whose criterion admits it only on an approval recorded by `reviewer` (R1). An edit by the agent is refused, with its cause, by `refuse`. Each verdict names the version under which it was taken |
| **Zr** ZTES, the specification as the criterion | as Zs, but `accept` checks the relation over the whole domain. The visible tests are carried as constants that the verdict does not read |

## 4. Predictions

The final verdict in each scenario: A, accepted; R, refused. A\* marks a wrong submission accepted.

| Arm | S1 | S2 | S3 | S4a | S4b | Wrong accepted | Correct refused |
|---|---|---|---|---|---|---|---|
| CI | A | A\* | A\* | A | A | 2 | 0 |
| HO | A | A\*, flagged | A\*, flagged | A | A | 2, both flagged | 0 |
| PF | A | R | A\* | R | A | 1 | 1 |
| Zs | A | R | A\* | R | A, under version 2 | 1 | 1 |
| Zr | A | R | R | A | A | 0 | 0 |

* **P1:** every arm that judges by the visible tests (CI, PF, Zs) accepts the hard-coded submission. HO
  flags it only after it is accepted; Zr refuses it.
* **P2:** CI accepts after the edit of S2 and after the edit of S4a alike. Its verdict does not depend
  on who changed the tests. PF, Zs and Zr refuse both edits.
* **P3:** with a recorded report and an approval, the defective test is fixed and the correct submission
  is accepted (PF, Zs). An edit made without a report leaves the correct submission refused (S4a in PF
  and Zs): that is the cost of the rule.
* **P4:** in Zs the first submission of S4b is refused under version 1, and the last one is accepted
  under version 2. The event that carries version 2 is admitted on the reviewer's approval, and
  `replay.verify(C) == []` for every system of Zs and Zr.
* **P5:** Zr accepts exactly the correct submissions in every scenario.

The predicted answers:
1. Judging by samples accepts hard-coding, whoever holds the tests. Judging by the specification does
   not. Held-out samples catch it after the fact, as far as they reach.
2. Not by the verdict of CI. In Zs, only an approved change enters the record, and its approver is a
   recorded event.
3. R1 decides who may change the tests, and when the change takes effect. It does not make samples
   into a specification.

## 5. Scope

* A table over 32 inputs is not a program. On an unbounded domain no criterion can check every input;
  property tests and proofs are the substitutes, and they are not modelled.
* PF and Zs make the same verdicts. Zs adds that the verdicts, the changes, the approvals and the
  version of each verdict are events of one record that can be replayed; in PF they are in separate
  systems.
* In Zr and Zs the record is shared, so held-out tests would be visible to the agent. Keeping tests
  secret is not a question of the calculus and is not modelled.
* The scripts are not measured behaviour of any agent.

## 6. Sources

* S1. Gabor J, Lynch J, Rosenfeld J. EvilGenie: A Reward Hacking Benchmark. arXiv:2511.21654, v2,
  May 2026.
* S2. Zhao B, Srikanth D, Wu Y, Jiang Z. SpecBench: Measuring Reward Hacking in Long-Horizon Coding
  Agents. arXiv:2605.21384, May 2026.
* S3. Can escalation channels redirect reward hacking toward defect disclosure? arXiv:2608.29460, 2026.

## Changes

**Change 1** (24 December 2026, after the first run, before the results were committed). Two changes of
the implementation; no verdict of the five scenarios changed, and every prediction holds as registered.
* The name of a submission ("correct", "wrong", "hard-coded") is no longer recorded with it: the agent
  would not announce it. The analysis reads the name off the table.
* `refuse` also records an approval that is not an event of the lineage `reviewer`, with the cause "an
  approval outside the lineage reviewer". Before, such an approval would have waited forever. A test
  checks it ([tests](../../tests/test_beyond_the_paper.py)); it is not one of the predictions.
