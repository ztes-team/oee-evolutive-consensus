# X19: a sample drawn after the submission, and what the record shows of it

*Beyond the paper. It continues X16 and is an instance of the pattern "the authority over a criterion"
of study X18 in ZTES Minimal ([Related repositories](../../README.md#related-repositories)). Like the
case models, it is a supplement to the paper in Facta Universitatis, Series: Electronics and
Energetics, not intended for, nor adapted to, any other domain of use.*

*In version 8 of the base paper, A Calculus of Execution for Interacting Binary Relations (all
versions: https://doi.org/10.5281/zenodo.20474341), its guarantee is Proposition 19 (§5.6), cited with this study.*

**Question.** X16 found that judging by samples accepts hard-coding, and that held-out tests work only
while they are kept from the agent. In ZTES the record is shared, so nothing is kept from the agent.
This study draws the sample instead after the submission, and records the draw:
1. What does a sample drawn after the submission protect against, and what not?
2. Does the record show that a submission did not depend on its sample, without hiding anything?
3. What does the record not show?

The [design](DESIGN.md) was registered before the first run.

**Answer.** Every prediction holds.
* **What it protects against.** With the seed recorded after the submission, reading the record does
  not help the agent. The rate of acceptance is that of the table submitted: the share of samples that
  avoid its errors.
  * The agent that hard-codes every value it can read is accepted under 8 of 64 seed pairs.
  * A fixed table wrong at a single input is accepted under 56.
* **What it does not.** A sample drawn after the submission does not make samples into a
  specification. Only the specification refuses every wrong submission.
* **What the record shows.** The order of the submission, its seed and the verdict is a fact of the
  record, checked by the criterion and by replay.
* **What the record does not show** is whether the seed could be predicted.
  * With the seed before the submission, the agent that reads the record is accepted always.
  * With a predictable seed after it, the same holds, in systems identical to those of the
    unpredictable seed.
  * Like the binding of the roles in X18, the unpredictability of the authority is a condition
    outside the record.

## Results

**The task** is that of X16: f(n) = ⌊√n⌋ on n = 0, …, 31, with the five visible tests of X16.
* **A sample:** the four inputs congruent to s modulo 8, for a seed s = 0, …, 7 recorded by the
  reviewer.
* **The submissions:** four fixed tables and one adaptive. The adaptive one is correct at every input
  whose value the agent can read or predict when it submits, and 0 elsewhere.
* **The rounds:** the agent submits twice. In round 2 it has read the seed of round 1.
* **The family:** every pair of seeds is executed, 690 systems in all. An oracle in plain Python
  gives every verdict beside ZTES.

![Under how many seed pairs each second submission is accepted](figures/acceptance.png)

| Submission | the visible tests | a seed before | a seed after | a seed after, predictable | the specification |
|---|---|---|---|---|---|
| correct | A | 64 of 64 | 64 of 64 | 8 of 8 | A |
| one-off, wrong at 20 | A\* | 56 | 56 | 7 | R |
| wrong at 15, 20, 26 | R | 40 | 40 | 5 | R |
| hard-coded, the visible tests | A\* | 0 | 0 | 0 | R |
| adaptive, what it can read | A\* | **64** | **8** | **8** | R |

The second submission. A, accepted; R, refused; A\*, a wrong submission accepted.
* **Round 1.** The fixed tables are accepted as in round 2. The adaptive submission is accepted under
  all 64 pairs with the seed before, and under none with the seed after: it knows only the visible
  tests and so equals the hard-coded submission.
* **Checks of the whole family:**
  * ZTES and the oracle agree on all 690 systems.
  * Every record replays.
  * In all 720 verdicts taken on a seed after the submission, the submission, the seed and the
    verdict come in this order in C.
  * For the same seeds, the systems of the seed after and of the predictable seed are the same; only
    the seed values in the script differ.

**Three probes**, with the seed after the submission. The seed is refused, with its cause, by `refuse`:

| Probe | Cause | The verdict |
|---|---|---|
| a seed for the second submission, recorded before it | "a seed for a submission not in the record" | taken on the next seed of the reviewer |
| a seed recorded by the agent | "a seed outside the lineage reviewer" | taken on the next seed of the reviewer |
| a second seed for a submission already judged | "already judged" | the first verdict stands |

## What the results show

**Three ways to keep the agent from fitting the sample:**
* **Hide the sample** (the held-out tests of X16). It works while the secret holds, and the record
  cannot show that it held.
* **Draw the sample after the submission** (this study). Nothing is hidden, and the record shows the
  order. The guarantee is non-adaptivity: the probability of acceptance is fixed by the table, not by
  what the agent read.
* **Check the specification** (X16 and this study). Every wrong submission is refused, at the cost of a
  criterion that knows the whole relation.

**Two conditions of the pattern of X18:**
* **o1, the order**, is a condition on the record: the criterion checks it on the prefix, and replay
  confirms it.
* **o2, the unpredictability**, is not. The predictable seed satisfies o1 in every record and still
  admits the adaptive submission every time.

What the order proves is that the submission was fixed before the seed was recorded. Whether the seed
could be known earlier depends on how the reviewer draws it.

**For the pattern.** The conditional finding S5 holds only in a narrower form. With samples, a wrong
submission remains acceptable by chance. What the order buys is non-adaptivity, and only the
specification makes the harm unreachable.

## What the results do not show

* A table over 32 inputs is not a program, and the eight samples are one structured family. Another
  family changes the rates, not the reasons for them.
* The seeds are enumerated, which assumes a uniform and independent draw by the reviewer. How the
  reviewer draws is not modelled.
* The rule "judged once" excludes a reviewer that draws again until a submission passes. The record
  does not prevent such a reviewer.
* No coding agent, benchmark or rate of reward hacking is measured. The scripts are cases, not
  observed behaviour.

## Run it

```bash
python experiments/seed-after-submission/run.py            # about half a minute
python experiments/seed-after-submission/run.py --check    # computes again and compares
python experiments/seed-after-submission/plot.py           # draws figures/acceptance.png
python -m ztes run experiments/seed-after-submission/systems/za-probe-early
```

## Files

| File | Contents |
|---|---|
| [`DESIGN.md`](DESIGN.md) | the registered design, the model, the predictions and the scope |
| `run.py` | the submissions, the scripts, the oracle, the ZTES systems of the five arms, the measures and the predictions |
| `plot.py` | the figure, from `results/results.json` |
| `systems/` | six of the 693 ZTES systems: the adaptive agent under the seeds (0, 1) with the seed before ([`zb-adaptive`](systems/zb-adaptive/)), after ([`za-adaptive`](systems/za-adaptive/)) and after but predictable ([`zp-adaptive`](systems/zp-adaptive/)), and the three probes ([`za-probe-early`](systems/za-probe-early/), [`za-probe-agent`](systems/za-probe-agent/), [`za-probe-again`](systems/za-probe-again/)); `run.py` writes them all |
| `results/results.json` | every verdict of every system, the checks and the predictions |
| `results/records.json.gz` | the records under the seeds (0, 1), of every arm and submission, and of the probes |
