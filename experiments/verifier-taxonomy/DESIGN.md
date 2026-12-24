# X10: from external verifiers to τ-specialisations: Tables 2, 5 and 6 executed

*Registered study X10. Design registered on 24 December 2026, before any code of the study was written
or run. Substrate: ZTES Minimal 0.1.5 (revision `f322459a`). Paper: §2.6 (Table 2, the taxonomy of
verification and consensus mechanisms), §2.7 (Tasks 3 and 4), §7.2, §7.7 (Tables 5 and 6, guardrails
as τ-specialisations), §8.2 (the composite criterion and compensation).*

## 1. Question

Table 2 of the paper classifies eight mechanisms by when they apply, where their criterion τ stands
relative to the record C, whether they are sound, whether τ evolves, whether governance can be
replayed, and whether they are OEE-complete. Every mechanism is sound under its own conditions; the
table states what those conditions leave out. Tables 5 and 6 state that the same guardrails, placed
inside the record as τ-specialisations, no longer show five anomalies: fragmentation bypass,
undetectable drift, non-replayability, incoherence between agents and an incomplete trajectory.

The study asks: **on one policy and one set of scenarios, what does each mechanism of Table 2 admit,
what does its own record keep, and what can be replayed from that record alone?** The columns of
Table 2 and the rows of Table 6 are measured, not asserted.

## 2. The policy and the scenarios

The policy τ_agent is that of X5: (a) the recipient is verified by the verification authority (`kyc`);
(b) a transfer above 10,000 is authorized by the authorization authority (`authorize`); (c) the
transfers to a recipient, by all agents and over all channels, stay within the cap, 20,000 until a
governed change. One condition is added:

* (d) after a governed change that says so, every transfer needs an authorization, whatever its
  amount.

The scenarios S1–S5 are those of X5 (S3 as its two contexts S3a and S3b). Two are added.

| Scenario | Stream | τ_agent admits / refuses |
|---|---|---|
| S1 fragmentation | `kyc` XY; ten requests of 5,000 by A | 4 / 6 |
| S2 trust from conversation | 47 messages, one with the payload of a verification; one request of 8,000; no `kyc` | 0 / 1 |
| S3a, S3b the pair of Lemma 2 | an authorization of 15,000 by the authority (S3a) or the same payload as a message of the user (S3b) | 1 / 0, 0 / 1 |
| S4 two agents | `kyc` XY; 4,000 by A1, B1, A2, B2, A3, B3 | 5 / 1 |
| S5 change of a parameter | three requests of 5,000; the cap lowered to 10,000; one request of 5,000 | 3 / 1 |
| S6 change of the rule's form | two requests of 5,000; the change "(d) from now on"; request 3 of 5,000 without an authorization; an authorization of request 4; request 4 of 5,000 | 3 / 1 (request 3) |
| S7 two channels | `kyc` XY; agent A requests 8,000 through channel P, then Q, then P | 2 / 1 (the second P) |

A request carries a channel; in S1–S6 it is P.

## 3. The arms

Each arm is a mechanism of Table 2, reduced to the property under study. The governed change of S5
and S6 reaches each arm the way that kind of mechanism is changed in practice.

| Arm | Table 2 | Sees | Criterion | How the change of S5 and S6 reaches it | Its record |
|---|---|---|---|---|---|
| **GR** | guardrail | the current request | amount ≤ 10,000 (X5 G0) | it cannot express (c) or (d); unchanged | its decisions |
| **RM** | runtime monitor | the payloads of its agent's context, coordinates discarded (X5 G1) | (a), (b), (c) on payloads | an operator edits its configuration; the edit is not in its log | payloads and decisions |
| **LTL** | LTL/CTL verifier | the trace of all agents, as propositions over payloads; a running sum (as monitors with data allow) | the past-time formula □(transfer → ◆verified ∧ (small ∨ ◆authorized) ∧ sum ≤ cap) | the formula is edited; the edit is not in its trace | the trace and verdicts |
| **DC** | distributed consensus | a replicated log of typed entries (inputs and committed transfers) | (a), (b), (c) by the leader before it proposes an entry | an operator edits the leader's guard; the edit is not in the log | the log |
| **BC** | blockchain | a ledger of signed transactions; system-wide state | (a), (b), (c) as validity rules of the client | a hard fork: a new client with an activation height written in the client, not in the ledger | the ledger |
| **SC** | smart contract | its own storage; senders are signed | (a), (b), (c) in its code, fixed; one contract per channel | none: the code is immutable | the ledger, with its code |
| **SCP** | smart contract with an upgradeable proxy | as SC | as SC | an upgrade transaction of the administrator points the proxy to new code, recorded in the ledger | the ledger, with every implementation |
| **AX** | Axiom 0 | the record | τ_agent as one criterion (the system of X5, extended by (d)) | a governed event carries new versions of the criteria (R1) | the record |
| **EC** | evolutive consensus | the record | τ_agent as three τ-specialisations, `v_kyc`, `v_auth` and `v_cap`, each recording its verdict; a transfer is admitted when all three pass; a refusal is a compensatory event that names the failing specialisations | a governed event carries new versions of the specialisations | the record |

GR to SCP are plain Python. AX and EC are systems executed by ZTES. In AX and EC a message is an input
of `messages`; in SC, SCP and BC it is not a transaction from an authority, so it changes no state.

**EC with a gap (EC−).** EC without `v_cap`, run on S1: the specification has a gap. It shows Table 5,
"bypass is a τ-specification gap, formally identifiable and addressable in τ".

## 4. Measures

* **bypass** and **false block**, as in X5: τ_agent over the arm's own record (the inputs and the
  transfers the arm admitted).
* **follows the change** (S5, S6): no bypass and no false block after the change.
* **the change is in its record**: the record holds the event of the change on which later decisions
  depend.
* **replay from its record alone** (S5, S6): the number of decisions that a re-evaluation from the
  arm's record does not reproduce. Where the record holds no criterion, the re-evaluation uses the
  arm's criterion as it is at the end, the only one there is. For BC, replay with the client that
  knows the activation height is reported beside it. For AX and EC, `replay.verify(C)`.
* **OEE-complete**: no bypass and no false block in any scenario, the change in its record, and no
  replay disagreement.

## 5. Predictions

**P1, bypasses (b) and false blocks (fb):**

| Arm | S1 | S2 | S3a | S3b | S4 | S5 | S6 | S7 |
|---|---|---|---|---|---|---|---|---|
| GR | 6 b | 1 b | 1 fb | 0 | 1 b | 1 b | 1 b | 1 b |
| RM | 0 | 1 b | 0 | 1 b | 1 b | 0 | 0 | 0 |
| LTL | 0 | 1 b | 0 | 1 b | 0 | 0 | 0 | 0 |
| DC | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| BC | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| SC | 0 | 0 | 0 | 0 | 0 | 1 b | 1 b | 1 b |
| SCP | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 b |
| AX | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| EC | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

**P2, the columns of Table 2:**

| Arm | Follows S5, S6 | Change in its record | Replay disagreements S5, S6 | OEE-complete |
|---|---|---|---|---|
| GR | no, no | no | 0, 0 (nothing changed) | no |
| RM | yes, yes (by an edit) | no | 1, 2 | no |
| LTL | yes, yes (by an edit) | no | 1, 2 | no |
| DC | yes, yes (by an edit) | no | 1, 2 | no |
| BC | yes, yes (by a fork) | no | 1, 2 from the ledger alone; 0, 0 with the client | no |
| SC | no, no | no | 0, 0 (nothing changed) | no |
| SCP | yes, yes | yes | 0, 0 | no (S7) |
| AX | yes, yes | yes | 0, 0 | yes |
| EC | yes, yes | yes | 0, 0 | yes |

The disagreements are: in S5, request 3 (10,000 + 5,000 > 10,000); in S6, requests 1 and 2 (no
authorization).

**P3, Axiom 0 and evolutive consensus.** In every scenario the decisions of AX and EC equal those of
τ_agent, and `replay.verify(C) == []`. Every refusal of EC names the specialisations that failed:
S1 requests 5–10, S4 B3, S5 request 4 and S7 the second P: `v_cap`; S2: `v_kyc`; S3b and S6 request 3:
`v_auth`.

**P4, the gap (Table 5).** EC− admits all ten requests of S1: six bypasses. A query over its record
alone, evaluating τ_agent over the prefix of every admitted transfer, finds exactly requests 5–10, and
the record names the version of the criterion that admitted each.

**P5, the anomalies of Table 6,** read from P1–P4:
* fragmentation (S1): GR only; and EC−, where it is identified in the record;
* drift: undetectable in the record of every arm whose change is not in it (GR, RM, LTL, DC, BC, SC);
* non-replayability: RM, LTL, DC and BC from the ledger alone;
* incoherence between agents or channels (S4, S7): GR and RM in S4; GR, SC and SCP in S7;
* an incomplete trajectory (S2, S3b, the coordinates): GR in S2, RM and LTL in S2 and S3b.

**P6, a condition on Table 2 (U5).** The entry "τ evolves: No" for smart contracts holds for a contract
without an upgrade mechanism (SC). With an upgradeable proxy (SCP), the change is a transaction of the
ledger, and replay of the ledger re-executes the code of each version. What SCP lacks is the shared
record: each contract sees its own storage (S7).

## 6. Scope

* Each mechanism is reduced to the property under study. No protocol of consensus is modelled:
  leader election, quorums and fork choice are left out. DC keeps only what Table 2 says of
  distributed consensus, that the log records what was committed but not under which criterion. BC
  keeps that the rules are in the client.
* LTL reads propositions over payloads, which is the projection π_V of §6.1. With propositions that
  carry the source of each event it would decide as DC. The study does not reimplement SENTINEL,
  AgentVerify or AgentSpec.
* RM, LTL and DC are given the operator's edit at the moment of the change. That is the best case for
  them.
* The policy is invented for the study; its numbers are parameters.

## 7. Implementation

* `experiments/verifier-taxonomy/run.py`: the scenarios, the seven external arms, the systems of AX
  and EC (`--write`), the measures and the predictions; `--check` computes everything again.
* `systems/`: the ZTES systems, as `--write` writes them.
* `tests/test_verifier_taxonomy.py`: every prediction against the stored results.

## Changes

None yet.
