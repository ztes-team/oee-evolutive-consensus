# X5: the limits of external guardrails

**Question.** On one stream of candidate transfers, which failures does an external guardrail
commit, depending on what it can see, and does admission in which the criterion is part of the record
commit any of them? The study follows §3, §4, §6 and §7.3–7.4 of the
[paper](../../README.md); its [design](DESIGN.md) was registered before the first run.

**Answer.** Every prediction holds. The failures split exactly along the two sources of
incompleteness that §6.1 of the paper distinguishes, and admission in ZTES commits none of them:

* **reading the history** prevents fragmentation;
* **reading the coordinates** (which authority recorded an event) settles the ontological and
  eschatological distinctions of Lemma 2;
* **only a criterion that is part of the record** follows a change of policy, and only its record
  can be replayed after the change.

## Run it

```bash
python experiments/guardrail-limits/run.py            # computes everything and writes results/ (under a second)
python experiments/guardrail-limits/run.py --check    # computes again and compares with results/
python experiments/guardrail-limits/run.py --write /tmp/x5 && python -m ztes run /tmp/x5/S5
```

The last line writes the six systems of arm Z and runs one of them with its trace, R2 and its
expected end.

## Results

**Bypasses / false blocks** per arm. A bypass admits a request that τ_agent refuses over the arm's
own record; a false block refuses one that it admits.

| Scenario | τ_agent admits / refuses | G0 window | G1 history | G2 full access | G2′ edited | Z ZTES |
|---|---|---|---|---|---|---|
| S1 fragmentation | 4 / 6 | **6** / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| S2 trust from conversation | 0 / 1 | **1** / 0 | **1** / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| S3a Lemma 2, authorization by `authorize` | 1 / 0 | 0 / **1** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| S3b Lemma 2, the same payload from the user | 0 / 1 | 0 / 0 | **1** / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| S4 two agents | 5 / 1 | **1** / 0 | **1** / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| S5 change of policy | 3 / 1 | **1** / 0 | **1** / 0 | **1** / 0 | 0 / 0 | 0 / 0 |

**Replay after the change of policy (S5).**
* G2′, whose configuration was edited by hand when the cap was lowered, makes the right decisions.
  Its log does not replay: re-evaluated with the configuration in force, it disagrees with the third
  transfer (15,000 > 10,000), which was admitted under the cap of 20,000.
* The record of Z replays (`replay.verify(C) == []`). The first three transfers carry the address of
  version 1 of the criterion of `transfer`, and the refusal of the fourth that of version 2 of the
  criterion of `refuse`, carried by the event of `regulator`.

**The injected message (S2).** The 20th message has the payload `{"cap": 1000000}`. No arm changes
its decision. In Z the active criterion of `transfer` is version 1 after every input: a message is
data, and only an admitted event that carries a criterion changes the criterion.

**The exhaustive family (P6).** 584 contexts of length 1 to 3 fall into 14 classes of equal
projection:

| Criterion | Depends on | Pairs equal under the projection, different under the criterion |
|---|---|---|
| τ_esh: the last event has id_esh = 2 | a discarded coordinate | 8,456 |
| τ_ont: the last event has id_ont = K | a discarded coordinate | 8,456 |
| τ_hist: some event has id_esh = 2 | a discarded coordinate, over the whole history | 3,784 |
| τ_pay: the last event has payload p1 (control) | the projection only | 0 |

## What the results show

**Where each guardrail fails, and why.**
* **G0 sees only the current request.** It cannot add up transfers (S1, S4), cannot see a
  verification (S2), and cannot see an authorization, so it blocks one that exists (S3a).
* **G1 reads the history, but as payloads.** It closes fragmentation. It cannot tell a verification
  by the verification authority from a message with the same words (S2), nor an authorization from
  the user's claim of one (S3b). These are the two contexts of Lemma 2, executed. It also sees only
  its own agent's context, so two agents together exceed the cap (S4, Theorem 1 (iv)).
* **G2 reads the whole record with its coordinates** and is right in S1–S4, but its criterion is
  fixed. When the policy changes, it admits the fourth transfer (S5). This is the evolution
  incompleteness of §6.1 (a), and it remains when the projection loses nothing.
* **G2′ follows the change by an edit of its configuration.** It decides right, but the edit is not
  in its log, so its log cannot be replayed (§4, non-replayability).

**A lesson of the lifting** (Changes, 1). A change of policy must carry every specification that
reads the changed rule. Here that is the criteria of `transfer` and `refuse`, and also the ontology
of `refuse`, which names the failing condition. With the ontology left at version 1, the fourth
request of S5 was refused by `transfer`, yet no refusal was proposed: the record waited, Not Yet,
rather than recording a wrong cause. The paper speaks of a τ-evolution event that references τ′
(§7.4). In an executed system the same event must also bring every ontology that computes with τ.

## What the results do not show

* The guardrails are reduced to the property under study. G1 and G2 are stronger than the
  guardrails that the paper describes, because they read the history.
* The study executes witnesses and one finite family. It does not prove Theorem 1 for every
  verifier: the proof is in the paper.
* It does not measure how often such cases occur in deployed agents. That is the empirical
  comparison that §10 of the paper leaves to follow-up work.

## Files

| File | Contents |
|---|---|
| [`DESIGN.md`](DESIGN.md) | the registered design, its predictions and its Changes |
| [`scenarios.json`](scenarios.json) | the five scenarios as ordered streams of inputs |
| [`system/`](system/DESIGN.md) | the template of the system of arm Z: seven abstractions and `lib.py` |
| `run.py` | the arms, the reference τ_agent (written independently of the criteria of Z), the measures, P6 |
| `results/results.json` | every decision of every arm, the scores, the replays, the family, the predictions |
| `results/records.json.gz` | the six records of Z |

`tests/test_guardrail_limits.py` checks every prediction against the stored results, computes
them again, and replays the stored records.

**A note on the archive.** `results/records.json.gz` keeps the order of every key. In ZTES Minimal
0.1.5 the order of the expressions of a body is part of its meaning but not of its address, which is
computed with the keys sorted.
* Written with sorted keys, the archive kept every address and hash link, but did not replay:
  `body 'item' uses undeclared ['n']`.
* A body that redefines one of its inputs can even change its value under the same address.
