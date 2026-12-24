# X8: the execution tensor, its spectrum and continuous representations

**Question.** Appendix C of the [paper](../../README.md) maps every admitted event to a coordinate of a
K-dimensional tensor and reads the record through its spectrum. OP8 goes further:
* each admission is an impulse whose Fourier imprint has modulus 1, and whose phase encodes where
  the event lies;
* the aggregate spectrum is a continuous function of frequency;
* a purpose-specific observable changes little under ordinary admissions, while a phase transition
  registers as a jump.

On an executed record with a known rhythm and one governed change of it, do these objects behave as
stated? The [design](DESIGN.md) was registered before the first run.

**Answer.** Every prediction holds, and two of them make the paper's statements precise:
* Lemma C.1 holds for one reading of Definition C.2 and fails for another.
* The spectrum is a faithful image of the coordinates of the record, not of the record itself.

## The record

The [metronome](system/DESIGN.md) admits work items and an audit after every P of them. After the
12th audit, `rule` admits one event that carries version 2 of the criteria and ontologies of `work`
and `audit`, with P = 5 instead of 8 (R1). The record has 217 execution events:
* 186 work items, 30 audits and 1 rule;
* the governed change is at position 108, and the first audit under the new rule at 114;
* it replays.

A second record differs only in the payloads of the work items.

## The continuous spectrum

![The continuous spectrum of the audits before and after the governed change](figures/spectrum.png)

F_audit(ξ) = Σ exp(−2πi ξ t) over the audits of a window is a trigonometric polynomial: a
continuous function of the frequency ξ, built from one unit imprint per admission.
* **Before the change:** peaks of height 12 exactly at 0, 1/9, 2/9, 3/9 and 4/9; the fundamental
  1/9 is the rhythm of one audit every 9 events.
* **After it:** peaks of height 18 exactly at 0, 1/6, 2/6 and 3/6.
* **The levels are in antiphase (Proposition C.2).** The cross-level correlation
  Corr_work,audit = F_work · conj(F_audit) at the fundamental is real and negative: −144 before and
  −324 after. Within a whole number of periods, the work items fill exactly the positions that the
  audits leave.

![A sliding spectrum of the audits across the governed change](figures/spectrogram.png)

A window that slides across the record shows the transition in one picture:
* windows that hold the change mix the two rhythms;
* the comb of k/9 gives way to the comb of k/6.

## The phase transition

![Imprints of the audits on the unit circle at ξ = 1/9](figures/imprints.png)

At ξ = 1/9 every audit of the first regime leaves its imprint at the same phase, and the mean imprint
has modulus 1. The 18 audits of the second regime fall on three phases and cancel.

![Phase coherence Q of the audits along the record](figures/coherence.png)

The phase coherence Q = |Σ imprints| / (number of audits) is the observable of the spectral
continuity hypothesis:
* It equals 1 after each of the first 12 audits, and it does not change at any event from position
  9 to 113. That includes the work items, the in-phase audits and the governed change itself.
* The first change comes at the first audit under the new rule, ΔQ = |12 + e^{2πi·2/9}|/13 − 1
  = −0.0605.

A governed change registers in this observable when its first consequence is admitted, not when the
change is.

## The tensor and its coordinates

![The record as a path through the coordinates (work, audit) of the execution tensor](figures/path.png)

**Two readings of Definition C.2.** It says that an event inherits its position at another level
"through its level-k predecessors". It does not say what an event inherits at a level that has no
event yet. Two readings were registered:

| Reading | Distinct coordinates of 217 events | Lemma C.1 (X[κ(e)] = 1 iff e ∈ C, \|C\| non-zero entries) |
|---|---|---|
| A: the number of events of each level so far | 217 | holds |
| B: the position of the latest event of each level, 0 if there is none (the range {0, …, n−1}) | 215 | fails: the first audit shares its coordinate with the work item before it, and the event of `rule` with the audit before it |

Reading A is injective for every record, because the coordinates sum to the position. The path of
the figure is that reading, projected on two of its three axes (Appendix B.2): a staircase whose
slope changes at the governed change.

**The spectrum sees coordinates, not payloads.**
* For each level, the discrete transform over the 217 positions satisfies Parseval: 186 · 217,
  30 · 217 and 1 · 217.
* The inverse recovers the level signal exactly.
* The two records that differ only in the payloads of `work` have the same levels, the same κ and
  the same spectra.

The map from records to spectra is therefore injective on the coordinates and not on the records.
The bijection between executive and objective reality that OP8 conjectures needs the payloads beside
the spectrum, or a reading of the spectrum that includes them.

**Forensic queries (Proposition C.3).** With each level kept as a sorted index, three queries each
locate their range with at most 2⌈log₂(n + 1)⌉ comparisons:
* the audits in a range;
* the position of the governed change;
* the audits after it.

| n | bound | audits in a range | the governed change | audits after it | a scan |
|---|---|---|---|---|---|
| 217 (the record) | 16 | 14 | 16 | 16 | 217 |
| 256 | 18 | 16 | 16 | 16 | 256 |
| 1,021 | 20 | 20 | 20 | 20 | 1,021 |
| 4,096 | 26 | 24 | 24 | 24 | 4,096 |
| 16,381 | 28 | 28 | 28 | 28 | 16,381 |

The longer sequences have the same rhythm, generated in Python, and are not ZTES records. The
generator reproduces the level sequence of the executed record exactly.

## What the results show

* The objects of Appendix C and OP8 can be computed from an executed record: the coordinates, the
  continuous spectrum, the correlation between levels, phase coherence and the forensic queries.
* Two statements of the paper become precise. Lemma C.1 holds for the reading of Definition C.2 by
  counts, not by latest positions ([Conditions, U3](../../docs/conditions.md#u3-the-coordinates-of-the-execution-tensor-definition-c2-lemma-c1)).
  The spectrum is injective on the coordinates of a record, not on the record
  ([U4](../../docs/conditions.md#u4-the-spectrum-and-the-record-op8)).
* Phase coherence stays constant under the ordinary admissions before a governed change, and jumps at
  its first consequence.

## What the results do not show

* The study shows the objects of OP8 on one constructed rhythm. It does not test the conjectured
  bijection in general, nor anomaly detection in deployed systems (OP7 (c)).
* The constancy of Q under ordinary admissions is a property of this observable. Another observable
  may behave differently.

## Run it

```bash
python experiments/execution-tensor/run.py            # under a second
python experiments/execution-tensor/run.py --check    # computes again and compares
pip install matplotlib numpy && python experiments/execution-tensor/plot.py   # the figures
```

## Files

| File | Contents |
|---|---|
| [`DESIGN.md`](DESIGN.md) | the registered design and its predictions |
| [`system/`](system/DESIGN.md) | the metronome |
| `run.py` | κ in two readings, the continuous spectra, the correlation, the coherence, Parseval, the queries |
| `plot.py` | the five figures, from the stored results and records |
| `results/` | the results, with the magnitudes of the spectra and Q at every event; the two records |
| `figures/` | the figures above |
