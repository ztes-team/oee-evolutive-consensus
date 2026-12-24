# Studies

The studies of this repository continue the numbering of the registered studies of the ZTES team:
X1–X3 are in ZTES Minimal and X4 in OEE Blockchain ([Related repositories](../README.md#related-repositories)).
A design, with its predictions, is committed before the first run, and every later change is recorded
under Changes in the design.

| Study | Claims of the paper | State |
|---|---|---|
| [X5, the limits of external guardrails](guardrail-limits/README.md) | §3, §4, Lemma 2, Theorem 1 (i), (ii), (iv), Theorem 2, §7.3–7.4 | [design](guardrail-limits/DESIGN.md) registered and run on 24 December 2026; every prediction holds; one change, recorded before the full run |
| [X6, security under interleavings](security-interleavings/README.md) | §7.3, Theorem 1 (iii): TOCTOU, a race of two agents and reentrancy of the DAO kind, over every interleaving of check and action, by the agenda and by parallel workers | [design](security-interleavings/DESIGN.md) registered and run on 24 December 2026; every prediction holds |
| [X7, fixed points and fair orders](fixed-points/README.md) | Corollary 1, §8.4: the fixed points reached by every order of the scheduler and by parallel workers, for a criterion with a cumulative cap and a monotone control; the set operator beside them ([Conditions, U2](../docs/conditions.md#u2-monotone-criteria-and-the-fixed-point-corollary-1-8384)) | [design](fixed-points/DESIGN.md) registered and run on 24 December 2026; every prediction holds |
| [X8, the execution tensor, its spectrum and continuous representations](execution-tensor/README.md) | Appendix C, Appendix B.2, OP8: two readings of κ_C (Definition C.2) and Lemma C.1; the continuous spectrum of a governed rhythm; the correlation between levels; phase coherence and the phase transition; Parseval and the inverse; forensic queries | [design](execution-tensor/DESIGN.md) registered and run on 24 December 2026; every prediction holds |
| [X9, two cases of §2.5 as models of the decision at the admission boundary](case-models/README.md) | §2.5, Theorem 1 (iii), Lemma 2, the corollary on projection-dependent bypass, Theorem 2, §7.3: the split of The DAO and the decision of MCAS on the 737 MAX, from the published reports, under the logic as it was, as it was corrected, and in ZTES | [design](case-models/DESIGN.md) registered and run on 24 December 2026; every prediction holds; one change, recorded before the first run |
| [X10, from external verifiers to τ-specialisations](verifier-taxonomy/README.md) | §2.6 Table 2, §2.7 Tasks 3 and 4, §7.2, §7.7 Tables 5 and 6, §8.2: the eight mechanisms of Table 2 (guardrail, runtime monitor, LTL verifier, distributed consensus, blockchain, smart contract, Axiom 0, evolutive consensus) on one policy; what each admits, keeps and can replay | [design](verifier-taxonomy/DESIGN.md) registered and run on 24 December 2026; every prediction holds |
| [X11, Knight Capital and Equifax](governance-cases/README.md) | §1.1, §2.5 [21], [23], R1, §8.2: the two other cases of §2.5 as models of the decision at the admission boundary, from the published reports: the logic as it was, each corrective step alone, both, and ZTES | [design](governance-cases/DESIGN.md) registered and run on 24 December 2026; every prediction holds; one change, recorded before the first complete run |
| [X12, the partition of §8.2 and lookahead](partition-lookahead/README.md) | §8.2, §8.3, §10: Admissible, Reachable and their complement at every context of a small system; a myopic criterion that strands a required event; a criterion that looks ahead over hypothetical continuations, and those continuations as executions | [design](partition-lookahead/DESIGN.md) registered and run on 24 December 2026; every prediction holds |
| [X13, the cost of admission as the record grows](admission-cost/README.md) | §10 (context cost), OP1 (b), OP2: one policy written three ways (the full history, an aggregate carried by the events, a bounded window); the time of execution and of replay against the length of the record | [design](admission-cost/DESIGN.md) registered and run on 24 December 2026; three of five predictions hold, two do not (the exponents), with their cause found post hoc |
| [X14, a checkpoint without forensic loss](checkpoint-frontier/README.md) | OP2, §10, App. B: a Merkle root of a dropped prefix, proofs of membership of every event with all its coordinates, and the frontier that the criteria still read, for the three writings of X13 | [design](checkpoint-frontier/DESIGN.md) registered and run on 24 December 2026; three of five predictions hold, two do not, with their cause found post hoc |

## Beyond the paper

Three studies model debates on agentic AI that are current in 2026 and that the paper does not treat.
Like the case models, they are supplements to the paper in *Facta Universitatis, Series: Electronics
and Energetics*, not intended for, nor adapted to, any other domain of use.

| Study | The debate, and what of the paper it uses | State |
|---|---|---|
| [X15, indirect prompt injection and the provenance of an action](prompt-injection/DESIGN.md) | the lethal trifecta, the Rule of Two and capability tracking; §3–§4, §7.1, R2: a guardrail on the text, the Rule of Two, a check at the tool call, and a criterion that reads its authority from the coordinate of an event | design registered on 24 December 2026 |
| [X16, reward hacking by the tests, and who may change them](test-tampering/DESIGN.md) | reward hacking of coding agents by editing or hard-coding the tests; R1, S1.3, R2: the tests in the workspace, held-out tests, protected tests, and the tests or the specification as a criterion whose every change is a governed event | design registered on 24 December 2026 |
| [X17, shutdown resistance, and the authority over the criterion](shutdown-authority/DESIGN.md) | shutdown resistance of agents that tamper with the mechanism; Axiom 0, R1, R2: the script in the sandbox, failing open or closed, a supervisor, and the shutdown as an event of the operator whose criterion only the operator may change | design registered on 24 December 2026 |
