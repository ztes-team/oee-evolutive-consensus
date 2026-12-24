# The claims of the paper and their executable evidence

The paper: Radenković M, Radosavljević N, Labus A, Prokhorov S, Radenković B (2026), Evolutive
consensus for agentic AI: OEE incompleteness of external guardrails and the execution calculus for
safe evolutive agents, *Facta Universitatis, Series: Electronics and Energetics* 39(4):723–765,
https://doi.org/10.2298/FUEE2604723R.

Each row gives a claim in our words, with the section where the paper states it, and what this
repository executes for it.
* For a proof or a definition the evidence is an executed instance, not a proof; the proof is in
  the paper.
* **Check** names the test that runs the evidence, or the reason why nothing is executed. `tests/test_claims.py::test_every_claim_has_a_check` keeps the column
  complete.

Status:
* **E**: evidence exists in a system of ZTES Minimal 0.1.5 or OEE Heuristic Agents 1.1.0, copied
  into [`examples/`](../examples/README.md);
* **X5**: the registered study [X5](../experiments/guardrail-limits/README.md), run on 24 December 2026; every prediction holds;
* **X6–X9**: the registered studies [X6](../experiments/security-interleavings/README.md), [X7](../experiments/fixed-points/README.md), [X8](../experiments/execution-tensor/README.md) and [X9](../experiments/case-models/README.md), run on 24 December 2026; every prediction holds;
* **U**: holds under a narrower condition, see [Conditions](conditions.md);
* **O**: out of scope.

| # | Paper | Claim | Kind | Evidence | Check | Status |
|---|---|---|---|---|---|---|
| 1 | §3.1–3.2 | the transfer agent: fragmentation, context blindness and non-replayability under external guardrails | example | X5, scenarios S1–S5 | `test_every_x5_prediction_holds` | X5 |
| 2 | §6.3, Lemma 2 | a projection that discards a coordinate on which admissibility depends cannot tell two contexts apart | proof by construction | X5 S3 and the exhaustive family (P6); `payment`: equal payloads with different grounds | `test_payment_equal_payloads_different_grounds`; `test_every_x5_prediction_holds` | X5, E |
| 3 | §6.4 (i), (ii) | epistemic and ontological incompleteness of a one-dimensional verifier | theorem | X5 S2 and S3 as instances | `test_every_x5_prediction_holds` | X5 |
| 4 | §6.4 (iii) | fractal incompleteness; the DAO reentrancy as its instance | theorem, example | X6, Part B: a contract that pays before it debits pays 10 times, and its monitor finds every call consistent; ZTES pays once. X9, Part A: `splitDAO` in the order of the sources; the monitor sees one tuple ten times, ZTES ten distinct coordinates, one split admitted and nine refused | `test_every_x6_prediction_holds`; `test_every_x9_prediction_holds` | X6, X9 |
| 5 | §6.4 (iv) | a verifier of one agent cannot see the governance of another agent on the shared record | theorem | X5 S4 | `test_every_x5_prediction_holds` | X5 |
| 6 | §6.4 corollary, §6.5 Theorem 2 | a bypass is a gap in the specification of the criterion, not a fault at run time | corollary | X5: bypasses counted per arm. X9: the corrections of The DAO and of MCAS are corrections of what the decision reads, and ZTES makes their decisions over its record | `test_every_x5_prediction_holds`; `test_every_x9_prediction_holds` | X5, X9 |
| 7 | §4, §7.4 | an external log records what was admitted but not under which criterion, so governance cannot be replayed | claim | X5 S5: the log of a guardrail replayed after an edit of its configuration; R2 in ZTES | `test_every_x5_prediction_holds` | X5 |
| 8 | §5.1, Lemma 1; App. A.2 | C, ωτ and τ have strictly separated ranks | proof | ranks computed under the standard coding | `test_ranks_under_the_standard_coding` | U |
| 9 | §5.2, Axiom 0 | an event enters the record only when the criterion is true on the prefix | axiom | every system: each admission judged by the criterion version active on its prefix | `test_every_admission_is_judged_by_its_active_criterion` | E |
| 10 | §5.3 | time is a projection; a bounded window is a predicate over positions in the record | definition | `aco`: evaporation is a window of the last K tours, and every tour stays in the record | `test_the_window_is_a_horizon_over_positions_not_a_deletion` | E |
| 11 | §7.2 | a composite criterion τ₁ ∧ … ∧ τₙ is evaluated over the same record before an action | architecture | `agent`: an action is executed only on three recorded verdicts (ethics, energy, ecology) | `test_agent_acts_only_on_three_recorded_verdicts` | E |
| 12 | §7.2, §7.4 | a change of criterion is a governed event, and replay uses the criterion active at each prefix | claim | `sqrt2`, `dedekind-cut`, `agent` | `test_governed_changes_replay_under_the_version_active_at_each_prefix` | E |
| 13 | §7.3 | under one atomic admission boundary, TOCTOU, races and reentrancy cannot occur | claim under assumptions | X6: check-then-act exceeds the cap in 4 of 6 interleavings; ZTES never, by its agenda and in 20 runs by parallel workers | `test_every_x6_prediction_holds` | X6 |
| 14 | §7.3 | content injected into the context is data and cannot change the criterion | claim | X5 S2 (a message shaped as a change of policy); `llm-tour`: what a language model answers is a candidate that the criterion recomputes, whatever the answer claims (run with a stand-in, no model or network) | `test_every_x5_prediction_holds`; `test_an_answer_of_a_language_model_is_data_that_the_criterion_judges` | X5, E |
| 15 | §7.4 | external state enters as a governed event and is replayed like any other | claim | `llm-tour`: the answers of an external service are admitted as evidence; replay reads them in the record, never calls the service, and finds a changed input | `test_replay_reads_the_answers_in_the_record_and_never_calls_the_service` | E |
| 16 | §7.7, §8.2 | a failure leaves a compensatory event under a criterion of its own | claim | `agent`: a measured overrun of water is compensated before the next action | `test_agent_compensates_a_measured_overrun` | E |
| 17 | §8.1–8.2 | evolutive consensus: every criterion is true on one record; to vote is to be admitted | definition | `ksat/random20`: every clause admits a vote for the same model | `test_ksat_consensus_is_the_vote_of_every_clause` | E |
| 18 | §8.3, Corollary 1 | a fixed point exists; different fair orders may reach different fixed points | corollary | X7: a cap reaches two incomparable fixed points depending on the order, a monotone control one outcome through six histories; `passage`: under random schedules of parallel workers a rhythm merge gives one passage, and equal merge streams give equal passages; study X4 of OEE Blockchain | `test_every_x7_prediction_holds`; `test_a_rhythm_merge_gives_one_passage_under_every_schedule`; `test_a_snapshot_passage_is_determined_by_its_merge_stream`; reason: X4 is in OEE Blockchain | X7, E |
| 19 | §8.3 (iii) | a gap in the specification is visible as non-convergence | corollary | `ksat/php43`: the record ends in a refutation, checked at every step; `finish-unreachable`: a goal never reached, and the record shows why | `test_ksat_refutation_is_recorded_and_checked`; `test_an_unreachable_goal_is_visible_in_the_record` | E |
| 20 | §8.4 | monotone components of the criterion as the sufficient condition | assumption | a criterion with a cumulative cap, admitted one at a time and by the set operator | `test_a_cumulative_cap_is_not_monotone`; `test_every_x7_prediction_holds` | U, X7 |
| 21 | App. B, Theorem 3 | the record is the complete proof of its admissions, and every prefix is a valid partial proof | theorem | every system replays; the eight defective mechanisms of ZTES Minimal are each found by replay | `test_every_system_replays`; `test_each_defective_mechanism_is_found_by_replay` | E |
| 22 | App. C, Lemma C.1 | X[κ_C(e)] = 1 if and only if e is in C | lemma | X8: holds for reading A of Definition C.2 (counts), fails for reading B (latest position, 0 if none) by two collisions | `test_every_x8_prediction_holds` | X8, U |
| 23 | App. C, Prop. C.1–C.2, Cor. C.1 | the spectrum of the execution tensor and the correlation between levels | claim | `goldbach-governed-convolution`: a one-dimensional integer transform (NTT) over a governed record; X8: the continuous spectrum of a governed rhythm, levels in antiphase | `test_the_spectral_system_regenerates_and_replays`; `test_every_x8_prediction_holds` | E, X8 |
| 24 | App. C, Prop. C.3 | forensic queries in 𝒪(log n + \|result\|) under five indexes | complexity | X8: at most 2⌈log₂(n + 1)⌉ comparisons for n up to 16,381, against n for a scan | `test_every_x8_prediction_holds` | X8 |
| 25 | §9.1, Table 7 | the minimal implementation contract | contract | [the contract and ZTES Minimal](contract.md) | `test_the_contract_names_existing_modules_and_fields` | E |
| 26 | §2.5, §2.6 | historical cases and the taxonomy of mechanisms | survey | X9: The DAO and the 737 MAX as models of the decision at the admission boundary, from the published reports; each case has two gaps, the projection named by the paper and a decision that does not read what it has admitted; Knight Capital, Equifax and the taxonomy are not executed | `test_every_x9_prediction_holds`; reason: the other cases and the taxonomy are a survey | X9, O |
| 27 | §9.2 | open problems OP1–OP8 | open problems | X8 makes the objects of OP8 concrete: unit imprints, the continuous spectrum, phase coherence across a governed change; the spectrum is injective on coordinates, not on records | `test_every_x8_prediction_holds`; reason: OP1–OP7 are open problems | O, X8 |
