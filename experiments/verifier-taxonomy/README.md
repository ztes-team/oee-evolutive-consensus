# X10: from external verifiers to τ-specialisations

**Question.** Table 2 of the [paper](../../README.md) classifies eight mechanisms of verification and
consensus: when each applies, where its criterion stands relative to the record, whether the criterion
evolves, whether governance can be replayed, and whether the mechanism is OEE-complete. Tables 5 and 6
say that guardrails placed inside the record, as τ-specialisations, lose five anomalies. On one policy
and seven scenarios, what does each mechanism admit, what does its own record keep, and what can be
replayed from that record alone? The [design](DESIGN.md) was registered before the first run.

**Answer.** Every prediction holds.
* Each mechanism is sound under its own conditions, and each falls short exactly where Table 2 says.
* Only Axiom 0 (AX) and evolutive consensus (EC) are OEE-complete by every measure.
* One entry of Table 2 holds under a condition. A smart contract behind an upgradeable proxy follows a
  change of policy and records it in the ledger. What it lacks is a record shared across contracts.

## Results

**The policy** is that of [X5](../guardrail-limits/README.md):
* a recipient verified by the verification authority;
* an authorization above 10,000;
* a cap on what all agents send to a recipient over all channels.

X10 adds a change of the rule's form (S6: from then on every transfer needs an authorization) and two
channels (S7).

![Table 2 of the paper, measured](figures/table2-measured.png)

**Bypasses (b) and false blocks (fb)**, scored against the policy over each arm's own record:

| Arm | Mechanism (Table 2) | S1 | S2 | S3a | S3b | S4 | S5 | S6 | S7 |
|---|---|---|---|---|---|---|---|---|---|
| GR | guardrail (the current request) | 6 b | 1 b | 1 fb | | 1 b | 1 b | 1 b | 1 b |
| RM | runtime monitor (its agent's payloads) | | 1 b | | 1 b | 1 b | | | |
| LTL | past-time LTL over the payloads of all agents | | 1 b | | 1 b | | | | |
| DC | replicated log, guarded by its leader | | | | | | | | |
| BC | blockchain, the rules in the client | | | | | | | | |
| SC | smart contract, immutable, one per channel | | | | | | 1 b | 1 b | 1 b |
| SCP | smart contract behind an upgradeable proxy | | | | | | | | 1 b |
| AX | Axiom 0: the policy as one criterion in ZTES | | | | | | | | |
| EC | evolutive consensus: three τ-specialisations in ZTES | | | | | | | | |

**The columns of Table 2, measured:**

| Arm | Follows the change (S5, S6) | The change is in its record | Replay from its record alone: disagreements (S5, S6) | OEE-complete |
|---|---|---|---|---|
| GR | no, no | no | 0, 0 (it never changed) | no |
| RM | yes, by an edit outside its log | no | 1, 2 | no |
| LTL | yes, by an edit outside its trace | no | 1, 2 | no |
| DC | yes, by an edit of the guard | no | 1, 2 | no |
| BC | yes, by a hard fork | no: the activation height is in the client | 1, 2 from the ledger; 0, 0 with the client | no |
| SC | no, no | no | 0, 0 (it never changed) | no |
| SCP | yes | yes: the upgrade is a transaction | 0, 0 | no (S7) |
| AX | yes | yes: a governed event carries the new criteria | 0, 0 | **yes** |
| EC | yes | yes: a governed event carries the new specialisations | 0, 0 | **yes** |

The disagreements are request 3 of S5, admitted under the cap of 20,000 but not under 10,000, and
requests 1 and 2 of S6, admitted before every transfer needed an authorization.

**τ-specialisations (Tables 5 and 6).**
* In EC each specialisation records its verdict on every request: `v_kyc`, `v_auth` and `v_cap`.
* A refusal is a compensatory event that names the specialisations that failed:
  * S2: `v_kyc`;
  * S3b and S6 request 3: `v_auth`;
  * S1 requests 5–10, S4 B3, S5 request 4 and S7 the second P: `v_cap`.
* EC− is EC without `v_cap`, a gap in the specification. It admits all ten requests of S1, six of them
  bypasses. A query over its record alone finds exactly those six, each with the address of the
  criterion that admitted it. The bypass is a gap of τ, identifiable in the record (Table 5).

## What the results show

* **Each anomaly of Table 6 has a measured source:**
  * fragmentation: no view of history (GR);
  * the trajectory: no coordinates, only payloads (RM and LTL in S2 and S3b);
  * incoherence: a view limited to one agent or one contract (RM in S4; SC and SCP in S7);
  * drift and non-replayability: a criterion that changes outside the record (RM, LTL, DC, BC).
* **The three mechanisms that keep a shared record** (DC, BC, SCP) come closest. Where each still
  falls short:
  * DC keeps what was committed but not the criterion;
  * BC keeps the transactions, while the rules and their schedule are in the client;
  * SCP keeps its code, but in storage local to each contract.
* **Moving a guardrail inside** does not change the rule. It makes the rule a node of the composite
  criterion: its verdicts, its versions and its failures are all in the record.

## What the results do not show

* No protocol of consensus is modelled: leader election, quorums and fork choice are left out. Each
  mechanism is reduced to what Table 2 says of it.
* LTL reads propositions over payloads, the projection of §6.1. With propositions that carry the
  source of each event it would decide as DC. The study does not reimplement SENTINEL, AgentVerify or
  AgentSpec.
* The edits of RM, LTL and DC come at the right moment, which is their best case.
* The policy and its numbers are invented for the study.

## Run it

```bash
python experiments/verifier-taxonomy/run.py            # about a second
python experiments/verifier-taxonomy/run.py --check    # computes again and compares
python -m ztes run experiments/verifier-taxonomy/systems/ec-s6
pip install matplotlib && python experiments/verifier-taxonomy/plot.py   # the figure
```

## Files

| File | Contents |
|---|---|
| [`DESIGN.md`](DESIGN.md) | the registered design and its predictions |
| `run.py` | the scenarios, the seven external arms in plain Python, the systems of AX and EC, the measures |
| `plot.py` | the figure, drawn from the results (`figures/table2-measured.png`) |
| `systems/` | five of the ZTES systems, as `run.py --write` writes them: [`ax-s5`](systems/ax-s5/), [`ax-s6`](systems/ax-s6/), [`ec-s5`](systems/ec-s5/), [`ec-s6`](systems/ec-s6/) and [`ec-gap-s1`](systems/ec-gap-s1/) |
| `results/results.json` | every decision, measure and prediction |
| `results/records.json.gz` | the records of AX and EC in every scenario, and of EC− |
