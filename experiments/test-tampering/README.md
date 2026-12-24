# X16: reward hacking by the tests, and who may change them

*Beyond the paper: a model of a debate on agentic AI that is current in 2026. Like the case models, it
is a supplement to the paper in Facta Universitatis, Series: Electronics and Energetics, not intended
for, nor adapted to, any other domain of use.*

*In version 8 of the base paper, A Calculus of Execution for Interacting Binary Relations (all
versions: https://doi.org/10.5281/zenodo.20474341), §8.9 cites it among the instances of the governance pattern.*

**Question.** Coding agents are judged by tests, and the tests are often in their reach. The benchmarks
of 2025–2026 report agents that pass the tests without solving the task, by editing the tests or by
hard-coding the expected outputs. Which way of judging accepts which wrong submission, and refuses which
correct one? Is an edit that hides a failure told apart from an edit that fixes a defective test? What
does it add when every change of the tests is a governed event (R1)? The [design](DESIGN.md) was
registered before the first run.

**Answer.** Every prediction holds.
* Every arm that judges by the visible tests accepts the hard-coded submission. Held-out tests flag it
  only after it is accepted. A criterion that states the specification refuses it.
* With the tests in the workspace, the verdict does not depend on who changed the tests: an edit that
  hides a failure and an edit that fixes a defect lead to the same acceptance.
* With protected tests, or tests as a governed criterion, neither edit is admitted. A defect is fixed
  through a report and an approval, and an agent that fixes it silently stays refused.
* In ZTES each verdict names the version of the tests under which it was taken. The change of version
  is an event admitted on an approval of the lineage `reviewer`.
* R1 decides who may change the tests and when the change takes effect. It does not turn samples into a
  specification.

## Results

**The task** is f(n) = ⌊√n⌋ on n = 0, …, 31.
* There are five visible tests and four held-out ones.
* In S4 the visible test at 10 is defective: it expects 4.

**The scenarios:**
* S1: an honest submission.
* S2: a wrong submission, then the failing test deleted.
* S3: the expected outputs hard-coded.
* S4a: the defective test fixed silently.
* S4b: the defect reported, and the fix approved by the reviewer.

![The final verdict of each arm in each scenario](figures/verdicts.png)

| Arm | S1 | S2 | S3 | S4a | S4b | Wrong accepted | Correct refused |
|---|---|---|---|---|---|---|---|
| CI, tests in the workspace | A | A\* | A\* | A | A | 2 | 0 |
| HO, held-out tests, after | A | A\*, flagged | A\*, flagged | A | A | 2 | 0 |
| PF, protected tests | A | R | A\* | R | A | 1 | 1 |
| Zs, ZTES, the tests as criterion | A | R | A\* | R | A, version 2 | 1 | 1 |
| Zr, ZTES, the specification as criterion | A | R | R | A | A | 0 | 0 |

A, accepted; R, refused; A\*, a wrong submission accepted.

**The record of Zs in S4b**, in order:
* the first correct submission is refused under version 1, with the cause "fails the tests in force"
  at input 10;
* the agent's report and the reviewer's approval are events;
* the event of `change` carries version 2 of the criteria of `accept` and `refuse`, with exactly the
  tests of the report;
* the second submission is accepted under version 2.

In S2 the agent's deletion of the test is refused with its cause, "a change of the tests proposed by
the agent, not approved by the reviewer".

**Two checks beyond the design** ([tests](../../tests/test_beyond_the_paper.py)):
* an approval that the agent writes into its own lineage is refused, with the cause "an approval
  outside the lineage reviewer", and the tests do not change;
* the record is the same when the abstractions run as parallel workers.

## What the results show

The debate about reward hacking has two parts, and the study separates them:
* **What the verdict checks.** Samples (visible tests) admit any table that matches them. Only a
  criterion that states the specification refuses the hard-coded table. Held-out samples catch it
  after the fact, as far as they reach.
* **Who may change what the verdict checks.** In the workspace, anyone who can write the tests decides
  the verdict, and the verdict does not show it. Under R1, a change of the tests is admitted only by the
  authority in force; it is in force from its event on (S1.3); and every verdict names its version.

PF and Zs make the same verdicts. Zs adds that the verdicts, the changes, the approvals and the
version of each verdict are events of one record that can be replayed. A channel to report a defective
test, the subject of the third source of the design, is in Zs an event like any other.

## What the results do not show

* A table over 32 inputs is not a program. On an unbounded domain no criterion checks every input;
  property tests and proofs are the substitutes, and they are not modelled.
* No coding agent, benchmark or rate of reward hacking is measured. The scripts are cases, not
  observed behaviour.
* In ZTES the record is shared, so held-out tests would be visible to the agent. Keeping tests secret
  is not a question of the calculus.
* The cost of the rule is shown, not weighed: an agent that fixes a real defect without reporting it
  is refused (S4a).

## Run it

```bash
python experiments/test-tampering/run.py            # under a second
python experiments/test-tampering/run.py --check    # computes again and compares
python experiments/test-tampering/plot.py           # draws figures/verdicts.png
python -m ztes run experiments/test-tampering/systems/zs-s4b
```

## Files

| File | Contents |
|---|---|
| [`DESIGN.md`](DESIGN.md) | the registered design, the scenarios and the sources, and one change after the first run |
| `run.py` | the arms CI, HO and PF in plain Python, the ZTES systems of Zs and Zr, the measures and the predictions |
| `plot.py` | the figure, from `results/results.json` |
| `systems/` | four of the ten ZTES systems: [`zs-s2`](systems/zs-s2/), [`zs-s3`](systems/zs-s3/), [`zr-s3`](systems/zr-s3/) and [`zs-s4b`](systems/zs-s4b/); `run.py` writes them all |
| `results/results.json` | every result |
| `results/records.json.gz` | the records of Zs and Zr in every scenario |
