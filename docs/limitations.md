# Limitations: those of the paper, and those of this repository

§8.4 and §10 of the [paper](../README.md) state the assumptions and the practical limitations of the
OEE execution model. This page lists each, with what the repository shows about it. It then lists the
limitations of the repository itself.

## The limitations that the paper states

| Paper | Limitation | What this repository shows |
|---|---|---|
| §8.4 | convergence is guaranteed for monotone τ; monotonicity is sufficient, not necessary | [X7](../experiments/fixed-points/README.md) and [Conditions, U2](conditions.md#u2-monotone-criteria-and-the-fixed-point-corollary-1-8384): a cap is not monotone; admission still ends, but the order chooses among fixed points. [X12](../experiments/partition-lookahead/README.md): a non-monotone criterion that looks ahead |
| §10, proof assistants | machine-checked formalisation of the full calculus is future work | nothing: the repository executes instances, it does not prove |
| §10, security scope | the results assume one atomic admission boundary for every relevant event | [X6](../experiments/security-interleavings/README.md) keeps the assumption and shows what fails where the check is separated from the action; relaxing it is not studied |
| §10, context cost | full C must be available to τ; long-running systems need an abstraction of state (OP2) | [X13](../experiments/admission-cost/README.md): the cost per admission against the length of the record, for three writings of one policy; [X14](../experiments/checkpoint-frontier/README.md): a Merkle checkpoint and the frontier that criteria need |
| §10, human normative input | translating natural-language requirements into τ is a separate problem | nothing: every policy here is written by hand |
| §10, empirical validation | a controlled comparison of OEE-governed and guardrail-based agentic systems is left to follow-up work | the studies are executed instances and finite families, not a field comparison; [X5](../experiments/guardrail-limits/README.md) and [X10](../experiments/verifier-taxonomy/README.md) say so in their scope |
| §10, sequence, not time | C is an ordered sequence; bounded windows are predicates over positions | `aco` (row 10 of the [claims](claims.md)) and the window of [X13](../experiments/admission-cost/README.md) |
| §10, predictive safety | lookahead is τ over a hypothetical extension of C | [X12](../experiments/partition-lookahead/README.md); its cost grows exponentially with the pending decisions, which the paper leaves open |
| §10, non-window conditions | criteria over windows are not monotone in the prefix order; convergence needs another argument (OP3) | not studied beyond X7 and X13 |

## The limitations of this repository

* **Instances, not proofs.** Every result is an executed instance or a finite family. Where the
  paper gives a proof, the repository points to it and does not repeat it.
* **One implementation.** Everything runs on ZTES Minimal 0.1.6. The studies were registered and first
  run on 0.1.5, and each of them, computed again on 0.1.6, equals its stored results. Two properties of
  0.1.5 are reported where a study met them:
  * the order of the expressions of a body is part of its meaning but not of its content address
    ([X5](../experiments/guardrail-limits/DESIGN.md), Changes). Rule L3-11 of 0.1.6, a name is defined
    once in a specification, closes it: a record kept with sorted keys now fails replay instead of
    being read differently;
  * a window narrows the decoding of a binding but not the list of positions that it builds
    ([X13](../experiments/admission-cost/README.md)). This is unchanged in 0.1.6.
* **Models, not reconstructions.** The historical cases of [X9](../experiments/case-models/README.md)
  and [X11](../experiments/governance-cases/README.md) model only the logic of a decision, from the
  published reports. They are supplements to the paper and are not intended for, nor adapted to, any
  other domain of use.
* **Mechanisms reduced to one property.** The mechanisms of Table 2 in
  [X10](../experiments/verifier-taxonomy/README.md) keep only what the table says of them. No consensus
  protocol, LTL tool or contract platform is reimplemented.
* **Timings from one machine.** The times of [X13](../experiments/admission-cost/README.md) are from one
  machine and vary from run to run. The checks compare everything else.
