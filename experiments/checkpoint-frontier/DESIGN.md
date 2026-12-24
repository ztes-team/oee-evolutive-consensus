# X14: a checkpoint of the record without forensic loss (OP2), and what a criterion needs from the past

*Registered study X14. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Paper: OP2 (state abstraction without
forensic loss; Merkle-tree prefixes as a candidate), §10 (context cost), App. B (every prefix is a
proof). The records are those of the three writings of [X13](../admission-cost/DESIGN.md).*

## 1. Question

OP2 asks for an abstraction C′ of the record that keeps forensic completeness, all three coordinates of
every admitted event, at a lower cost of storage. It names Merkle-tree prefixes as a candidate. The
study separates two things that a checkpoint must keep:
1. **Evidence:** can every event of a dropped prefix still be proven, with all its coordinates, from a
   root of a few bytes and an archive kept elsewhere?
2. **What the criteria need:** which events of the prefix must stay at hand, the frontier, so that
   every later admission can be judged again? How does it depend on how the criterion is written?

## 2. Method

**The records** are those of X13 at n = 1,000 requests, for its three writings of one policy:
* A reads every admitted transfer;
* B reads the latest transfer, which carries the totals;
* C reads the last 20 transfers.

Each record has 2,007 events.

**A checkpoint at position k** keeps three things:
* the Merkle root of the events 0 … k − 1, built as in RFC 6962: a leaf hashes 0x00 followed by the
  canonical JSON of the event, a node hashes 0x01 followed by its two children;
* the specifications admitted before k;
* the frontier: the events before k that the criteria of the suffix read, given by the bindings of
  each writing (A: every transfer; B: the latest transfer and the latest request; C: the last 20
  transfers and the latest request).

The events before k go to an archive. The checkpoints are at k ∈ {500, 1,000, 1,500}.

## 3. Measures

* **Proofs:** for every event before k, the length of its proof of membership and whether it verifies
  against the root. For every 97th event, whether a change of one field of its coordinates or payload
  is detected.
* **The frontier:** its number of events and bytes, against the events and bytes of the prefix.
* **Judging again from the checkpoint:** for every decision of the suffix, the policy evaluated over the
  frontier and the suffix before it, against the recorded decision. A is also judged from a frontier of
  B's size, its latest transfer only, to show what a frontier too small loses.

## 4. Predictions

* **P1:** every proof has ⌊log₂ k⌋ or ⌈log₂ k⌉ hashes and verifies; every changed field is detected.
* **P2:** the frontier of B has 2 events and that of C 21 at every k. That of A has every transfer before
  k, and grows with k until the cap is reached.
* **P3:** from its frontier, every decision of the suffix is judged as recorded, for all three writings
  and every k.
* **P4:** A judged from its latest transfer only disagrees with at least one recorded decision at every
  k.
* **P5:** the bytes kept by a checkpoint (root, specifications and frontier) are less than 5 % of the
  bytes of the prefix for B and C at k = 1,500, and more than 25 % for A.

## 5. Scope

* Judging again is done by the policy of each writing in plain Python, over the frontier and the suffix.
  ZTES's own replay needs the whole record, with its hash links. The study shows what a checkpoint
  must keep. It does not change the substrate.
* The frontier is read from the bindings that each writing declares. That is the horizon of Definition
  10, narrowed by the kind of each binding.
* The archive is assumed available when a proof is asked for. The root guarantees what the archive
  returns, not that it is still there.

## 6. Implementation

* `experiments/checkpoint-frontier/run.py`: the records, the Merkle trees and proofs, the frontiers,
  judging again, and the predictions; `--check` computes everything again.
* `tests/test_checkpoint_frontier.py`.

## Changes

**Change 1** (24 December 2026, after the first run). P1 and P5 do not hold, and stay as registered. A
post-hoc analysis is added and labelled as such:
* **P1.** In an RFC 6962 tree whose size is not a power of two, the leaves of the smaller right subtrees
  lie higher, so some proofs are shorter than ⌊log₂ k⌋. The analysis checks the bound that such proofs
  do meet, at most ⌈log₂ k⌉ hashes, together with the validity of every proof and the detection of
  every change.
* **P5.** The specifications of these systems carry the scenario of the study as a constant, 1,000
  requests, about 75 kB, and a checkpoint must keep them. The analysis reports the share kept without
  the specifications.
