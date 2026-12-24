# X14: a checkpoint without forensic loss, and what a criterion needs from the past

**Question.** OP2 of the [paper](../../README.md) asks for an abstraction of the record that keeps
every admitted event provable, with all its coordinates, at a lower cost, and names Merkle-tree
prefixes as a candidate. On the records of the three writings of [X13](../admission-cost/README.md), a
checkpoint at position k keeps:
* a Merkle root of the dropped prefix;
* the specifications;
* the frontier: the events of the prefix that later criteria still read.

The study asks two things:
* can every dropped event still be proven?
* is the frontier enough to judge every later decision again?

The [design](DESIGN.md) was registered before the first run.

**Answer.**
* Three of the five predictions hold. Two do not, for causes found post hoc and labelled as such.
* **Every dropped event can be proven** against a root of 32 bytes, and every changed field is
  detected.
* **The frontier depends on how the criterion is written, not on the policy:**
  * the criterion that reads an aggregate carried by the latest event (B) needs 2 events of the past;
  * the windowed one (C) needs 21;
  * the one that reads the full history (A) needs every transfer before k.
* **From its frontier, every later decision is judged as recorded.**

## Results

Records of 2,007 events (1,000 requests). Checkpoints at k = 500, 1,000 and 1,500.

| Writing | Frontier at k = 500 / 1,000 / 1,500 | Decisions after k judged again | Disagreements |
|---|---|---|---|
| A, the full history | 247 / 497 / 501 events | 754 / 504 / 254 | 0 |
| B, a carried aggregate | 2 / 2 / 2 events | 754 / 504 / 254 | 0 |
| C, a window of 20 | 21 / 21 / 21 events | 754 / 504 / 254 | 0 |

**What A loses with too small a frontier.** Judged from its latest transfer only, A disagrees with 500,
500 and 254 recorded decisions at the three checkpoints.

**The verdicts:**
* **P1 does not hold as stated.** Every proof verifies and every changed field is detected (proofs for
  every event before k; a changed coordinate and a changed payload for every 97th event). But in an
  RFC 6962 tree whose size is not a power of two, some leaves lie higher, so some proofs are shorter
  than ⌊log₂ k⌋: 7 to 9 hashes at k = 500, and 8 to 11 at k = 1,500. All stay within ⌈log₂ k⌉.
* **P2, P3 and P4 hold.**
* **P5 does not hold.** At k = 1,500 a checkpoint of B keeps 12.3 % of the bytes of the prefix, C 14.4 %
  and A 42.4 %. The cause is the specifications: these systems carry the scenario of the study (1,000
  requests, about 75 kB) as a constant, and a checkpoint must keep the specifications.

**Post hoc, without the specifications** (root and frontier only, at k = 500 / 1,000 / 1,500):

| Writing | Share of the prefix kept |
|---|---|
| A | 34.4 % / 40.8 % / 29.3 % |
| B | 0.30 % / 0.18 % / 0.13 % |
| C | 2.9 % / 1.7 % / 1.2 % |

## What the results show

* **OP2 has two parts, and they separate.**
  * **The evidence part is solved by a Merkle root.** Any dropped event, with all its coordinates, can
    be proven with at most ⌈log₂ k⌉ hashes against a root of 32 bytes. Any change to it is detected.
  * **The decision part depends on the horizon of each criterion,** narrowed by the kind of each of its
    bindings. That is a property of how τ is written.
* **A criterion written as in B makes the past it needs constant.** Together with X13 this gives the
  pattern for long-running systems:
  * each event that changes an aggregate carries it;
  * a checkpoint keeps the root, the specifications and the latest such events;
  * the rest can go to an archive without losing either proof or judgement.

## What the results do not show

* **Judging again is done by the policy of each writing in plain Python,** over the frontier and the
  suffix. ZTES's own replay needs the whole record and its hash links, so a checkpointed replay would
  need support in the substrate. The study shows what that support must keep.
* **The archive is assumed to be available.** The root guarantees what the archive returns, not that it
  is still there.

## Run it

```bash
python experiments/checkpoint-frontier/run.py            # a few seconds
python experiments/checkpoint-frontier/run.py --check    # computes again and compares
```

## Files

| File | Contents |
|---|---|
| [`DESIGN.md`](DESIGN.md) | the registered design and Change 1, the post-hoc analysis |
| `run.py` | the records of X13, the Merkle trees and proofs (RFC 6962 and RFC 9162), the frontiers, judging again |
| `results/results.json` | every checkpoint, the verdicts and the post-hoc analysis |
