# Conditions

Five results of the paper hold under a condition narrower than the one stated. This page computes or
executes each case and says what still holds. The computations of U1 and U2 are in
[`scripts/conditions.py`](../scripts/conditions.py), plain Python, and `tests/test_conditions.py`
checks that their tables below are its output; U3 and U4 are results of study X8, U5 of study X10.

```bash
python scripts/conditions.py
```

## U1. Rank separation (Lemma 1, §5.1; Appendix A.2)

**The statement.** Lemma 1 gives the ranks ρ(C) = ρ(X)+1, ρ(ωτ) = ρ(X)+2 and ρ(τ) = ρ(X)+3, so that
C, ωτ and τ are strictly separated. The paper says that the exact offsets depend on the coding, and
that the separation holds under every standard coding.

**The computation.** It uses the standard coding:
* Kuratowski pairs, {{x}, {x, y}};
* natural numbers as von Neumann ordinals;
* a sequence ⟨e₁, …, eₙ⟩ as the function {(1, e₁), …, (n, eₙ)};
* τ as the graph of a function on ωτ × C.

Take X = {∅, {∅}}, so ρ(X) = 2, ωτ = {(∅, {∅})}, and C = ⟨∅, …, ∅⟩ of length n:

| length of C | ρ(C) | ρ(ωτ) | ρ(τ) at least |
|---|---|---|---|
| 1 | ρ(X)+2 | ρ(X)+2 | ρ(X)+7 |
| 2 | ρ(X)+3 | ρ(X)+2 | ρ(X)+8 |
| 5 | ρ(X)+6 | ρ(X)+2 | ρ(X)+11 |
| 8 | ρ(X)+9 | ρ(X)+2 | ρ(X)+14 |

The last column is the rank of a set that contains one entry of the graph of τ, ((ωτ, C), true). The
graph over every context only raises it.

**What holds.**
* **τ is above C, at every length.** τ is a function whose arguments contain C, so every entry of
  its graph has a rank above ρ(C). The conclusion that τ is not constituted by C (Theorem 1 (i),
  Corollary 2) therefore does not depend on the coding.
* **τ is above ωτ,** for the same reason.

**What does not hold under this coding.**
* **The offsets +1, +2, +3.** As the paper itself says, they depend on the coding.
* **The order ρ(C) < ρ(ωτ).** The rank of a sequence grows with its length, through the positions
  1, …, n. At length 1 it equals the rank of ωτ, and from length 2 on it is above it.
* **The statement that the separation holds under every standard coding** holds for the pair τ, C
  and for the pair τ, ωτ. For the pair ωτ, C it does not hold under this coding.

The proofs of Lemma 2 and of Theorem 1 (i), (ii) and (iv) do not use the order of ωτ and C. They use
that τ is above C, that τ is not an event of C (the definition in §6.1) and that a projection loses
coordinates. Theorem 1 (iii) states ranks of eschatological levels, ρ(Cᵏ) = ρ(X)+1+k, which this
page does not compute.

## U2. Monotone criteria and the fixed point (Corollary 1, §8.3–8.4)

**The statement.** §8.4 requires that each component of the criterion be monotone: true at a prefix
implies true at every extension. Under this condition Corollary 1 obtains a fixed point of the
admission operator F_τ(C) = C ∪ {admissible candidates} from Tarski's theorem.

The financial criterion of OP1 includes a limit on the accumulated transfers. It is not monotone in
this sense: a transfer admissible after one record becomes inadmissible after a longer one.

**The computation.** Take a cap of 20,000 on the transfers to one recipient and three candidates of
12,000, 9,000 and 8,000. The criterion admits 9,000 after the empty record, and refuses it after
12,000.

Admitted one at a time, each judged on the record as it stands (Axiom 0), the six orders of the
candidates end as follows:

| order of admission | admitted |
|---|---|
| 3 of the 6 orders | 12,000, 8,000 |
| 3 of the 6 orders | 9,000, 8,000 |

The set operator F_τ, which judges every candidate against the same C, admits all three in one step:
its fixed point is 12,000, 9,000 and 8,000, a total of 29,000, above the cap.

**What holds.**
* **Admission one at a time always ends,** because the candidates are finite and the record only
  grows. The paper also states this condition: the recursion terminates when E is finite.
* **Each end is admissible.**

**What does not hold for such a criterion.**
* **Order independence.** The two ends are incomparable fixed points of admission, and which one is
  reached depends on the order; neither is least.
* **The set operator.** It is not monotone here: F_τ(∅) is not contained in F_τ({12,000}). Its fixed
  point admits candidates that are admissible one by one but not together.

For monotone criteria, as §8.4 requires, neither case arises.

**Executed:** [study X7](../experiments/fixed-points/README.md) runs both readings on ZTES.
* The cap reaches {12,000, 8,000} or {9,000, 8,000} according to whether 12,000 is judged before
  9,000, in 3 of the 6 orders each, and in 20 runs by parallel workers.
* A monotone control reaches one outcome through six different histories.

## U3. The coordinates of the execution tensor (Definition C.2, Lemma C.1)

Definition C.2 lets an event inherit its position at another level through its predecessors at that
level. It does not say what an event inherits at a level that has no event yet.
[Study X8](../experiments/execution-tensor/README.md) registered two readings:
* **Counting the events of each level so far.** This reading is injective on every record, because
  the coordinates sum to the position, and Lemma C.1 holds.
* **The position of the latest event of each level, 0 if there is none,** in the range {0, …, n−1} of
  the definition. On the executed record of 217 events, two pairs share a coordinate: the first
  event of a level and the event before it. Lemma C.1 fails.

The lemma needs the first reading, or a value outside {0, …, n−1} for a level without predecessors.

## U4. The spectrum and the record (OP8)

OP8 conjectures that the map from a record to its spectrum is injective, because the coordinates are
unique. In [study X8](../experiments/execution-tensor/README.md), two records that differ only in
payloads have the same coordinates and the same spectra. The spectrum is a faithful image of the
coordinates, since Parseval holds and the inverse is exact. It is not an image of the record. A
bijection between the record and its spectral representation needs the payloads beside the spectrum.

## U5. Smart contracts and the evolution of τ (Table 2, §2.6)

Table 2 says of smart contracts that τ does not evolve and that governance cannot be replayed.
[Study X10](../experiments/verifier-taxonomy/README.md) measured two contracts on one policy:
* **An immutable contract (SC)** behaves as the table says. Its code is in the ledger and replays, but
  a change of the policy does not reach it, so it admits a bypass after each change.
* **A contract behind an upgradeable proxy (SCP)** follows both changes. The upgrade is a transaction
  of the ledger, and replay of the ledger re-executes the code of each version, with no disagreement.

The entry holds for contracts without an upgrade mechanism. What SCP still lacks is the shared
record: each contract keeps its own storage, so a cap across two contracts is exceeded (S7 of X10). It
is therefore not OEE-complete, as the table says.

