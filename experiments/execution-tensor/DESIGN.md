# X8: the execution tensor, its spectrum and continuous representations

*Registered study X8. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Paper: §7.5, Appendix C (Definition C.2,
Lemma C.1, Propositions C.1–C.3, Corollary C.1), Appendix B.2 (C as a path through OEE space), OP8
(the continuous frequency calculus and the spectral continuity hypothesis).*

## 1. Question

The paper maps every admitted event to a coordinate κ_C(e) in a K-dimensional tensor and reads the
record through its spectrum. OP8 goes further:
* each admission is an impulse whose Fourier imprint has modulus 1, and whose phase encodes where
  the event lies;
* the aggregate spectrum is a continuous function of frequency;
* a purpose-specific observable changes little under an ordinary admission, while a phase
  transition registers as a jump.

The study makes these objects concrete on an executed record with a known rhythm and one governed
change of that rhythm, and asks whether they behave as stated.

## 2. The system: a metronome with a governed change

Abstractions `work`, `audit` and `rule`:
* `work` admits work items, while fewer than P of them follow the last audit.
* `audit` admits an audit as soon as exactly P work items follow the last one.
* `rule` admits one event once the 12th audit is recorded. The event carries version 2 of the
  criteria and ontologies of `work` and `audit`, with P = 5 instead of P = 8 (R1). Until it is
  recorded, `work` waits.
* `work` stops after the 30th audit.

**Positions.** Counted among the execution events (t = 0, 1, …), with the specification events left
out:
* work at 0–7, an audit at 8, and so on: the 12th audit is at t = 107;
* the event of `rule` is at t = 108;
* then cycles of 5 work items and an audit, the first audit under the new rule at t = 114 and the
  last at t = 216;
* in all 217 execution events: 186 work items, 30 audits, 1 rule.

A second record differs only in the payloads of `work` (a constant tag "a" or "b"), not in its
coordinates.

## 3. The objects

**The level of an event** is its abstraction: K = 3 levels, `work`, `audit`, `rule`.

**κ_C (Definition C.2), two readings.** Definition C.2 says that an event inherits its position at
another level "through its level-k predecessors", and says nothing of a level that has no
predecessor yet. Two readings are registered:
* **A (counts):** κ_A(e)_k is the number of level-k events up to and including e;
* **B (latest position):** κ_B(e)_k is the position, within the level-k subsequence, of the latest
  level-k event up to and including e, and 0 if there is none (the range {0, …, n−1} of the
  definition).

**The level signal and its continuous spectrum.**
* s_j(t) = 1 if the execution event at t is at level j.
* For a window W = [u, v): F_j^W(ξ) = Σ_{t∈W, s_j(t)=1} exp(−2πi ξ (t − u)). It is a trigonometric
  polynomial, a continuous function of ξ ∈ [0, 1/2].
* It is evaluated exactly on the grid ξ = k/1080, k = 0, …, 540, which contains every multiple of 1/9
  and of 1/6.
* W_before = [0, 108) holds the first regime; W_after = [109, 217) the second.

**Cross-level correlation (Proposition C.2):** Corr_jk(ξ) = F_j(ξ) · conj(F_k(ξ)).

**Phase coherence (the observable of the spectral continuity hypothesis):**
Q_m = |Σ_{audits t ≤ the current event} exp(−2πi t/9)| / m, where m is the number of audits so far.
It is the coherence of the audits at the rhythm of the first regime, read after every event once
the first audit is recorded.

## 4. Predictions

* **P1 (Lemma C.1, reading A):** the 217 events have 217 distinct coordinates; the tensor has
  exactly 217 non-zero entries.
* **P2 (reading B):** exactly 2 pairs of events share a coordinate, so 215 coordinates are distinct
  and Lemma C.1 fails for this reading:
  * the first audit with the work item before it;
  * the event of `rule` with the audit before it.
* **P3 (the spectrum shows the rhythm):**
  * In W_before, |F_audit| attains its maximum, 12, exactly at ξ ∈ {0, 1/9, 2/9, 3/9, 4/9} on the
    grid, and is smaller elsewhere; the fundamental, the smallest positive maximizer, is 1/9.
  * In W_after the maximum is 18, exactly at ξ ∈ {0, 1/6, 2/6, 3/6}; the fundamental is 1/6.
* **P4 (levels in antiphase):** at the fundamental of each window, Corr_work,audit is real and
  negative: −144 in W_before and −324 in W_after (imaginary part below 10⁻⁹).
* **P5 (continuity and the phase transition):**
  * Q = 1 after each of the first 12 audits.
  * The change of Q is 0 at every execution event from t = 9 to t = 113. That includes the work
    items, the 2nd to 12th audits, the event of `rule` at t = 108, and the work items after it.
  * The first non-zero change is at the first audit under the new rule (t = 114), where
    ΔQ = |12 + exp(2πi·2/9)|/13 − 1 = −0.0605 (to four decimals).
  * A governed change thus registers in this observable only when its first consequence is
    admitted, not when the change itself is.
* **P6 (the spectrum is a faithful image of the coordinates, not of the record):**
  * For each level j, over all N = 217 positions, the discrete Fourier transform satisfies Parseval,
    Σ_k |X̂_j[k]|² = N · |level j| (186, 30 and 1 events).
  * The inverse transform recovers s_j exactly (error below 10⁻⁹ before rounding).
  * The records with tags "a" and "b" have identical level signals, κ and spectra, but they are
    different records. The map from records to spectra is injective on coordinates, not on
    records: the payloads are not in the tensor.
* **P7 (forensic queries, Proposition C.3):** with each level kept as a sorted list of positions, the
  study runs three queries:
  * the audits in a range of positions;
  * the position of the governed change;
  * the audits after it.

  Each needs at most 2⌈log₂(n + 1)⌉ comparisons to locate its range, where a scan compares all n
  events. This is checked on the executed record (n = 217) and on longer sequences of the same
  rhythm, up to n ≈ 2¹⁴, generated in Python (they are not ZTES records).

## 5. Figures (descriptive, not predictions)

`plot.py` draws, from the stored results:
1. **The continuous spectrum.** |F_audit(ξ)| over ξ ∈ [0, 1/2] for both windows: impulse trains of
   period 9 and 6 become combs of peaks at k/9 and k/6.
2. **The phase coherence Q over the record,** with the governed change and the first audit under the
   new rule marked.
3. **The imprints of the audits on the unit circle** at ξ = 1/9: one point before the change, a
   rotating set after it.
4. **A sliding-window spectrogram** of the audit signal: the transition from 1/9 to 1/6 in one
   picture.
5. **C as a path through OEE space** (Appendix B.2): κ_A projected on the plane (work, audit), a
   staircase whose slope changes at the governed change.

## 6. Scope

* The tensor and its spectra are computed from coordinates that the record holds; nothing is
  reconstructed.
* The study shows how the objects of OP8 behave on one constructed rhythm. It does not test the
  conjectured bijection between executive and objective reality in general.
* It does not test anomaly detection on deployed systems, which OP7 (c) leaves open.
* The continuity observed for Q is a property of this observable. Another purpose-specific
  observable may behave differently.

## 7. Implementation

* `experiments/execution-tensor/system/` is the metronome.
* `run.py` runs it twice (tags "a" and "b") and computes P1–P7; `--check` computes everything again
  and compares.
* The results are stored in `results/results.json`, the records in `results/records.json.gz`, with
  the order of their keys kept.
* `plot.py` draws the figures into `figures/`; it needs matplotlib, and the tests do not.
* `tests/test_execution_tensor.py` checks every prediction.

## Changes

None yet. Any change after registration is recorded here with its date and reason, before the run
it affects.
