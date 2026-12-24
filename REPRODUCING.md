# Reproducing the results

This page lists every result that comes from this repository. For each result it gives the command
that produces it, what the command shows, and the tests that check it.

* **The paper this repository supplements:** *Evolutive consensus for agentic AI: OEE incompleteness
  of external guardrails and the execution calculus for safe evolutive agents*, Facta Universitatis,
  Series: Electronics and Energetics 39(4), 2026, https://doi.org/10.2298/FUEE2604723R. Section,
  theorem and table numbers in the tables below refer to it, unless they name the base paper.
* **The base paper:** version 8 of *A Calculus of Execution for Interacting Binary Relations* (Zenodo;
  all versions: https://doi.org/10.5281/zenodo.20474341). It cites the studies X15–X17 and X19–X21 in
  §5.6 and §8.9.

```bash
pip install -r requirements.txt          # Python 3.12 or later; installs ZTES Minimal 0.1.6
python scripts/check.py                  # every test, then every study computed again and compared (a few minutes)
python -m pytest -q                      # the tests alone
python experiments/<study>/run.py        # one study: computes it and prints its tables
python experiments/<study>/run.py --check   # computes it again and compares with results/
```

The tests replay from the empty prefix every record that a study keeps. Where a study has an oracle in
plain Python or an exhaustive enumeration, its README says so and reports the agreement.

## What the executions confirm, and what they do not

The theorems are proved in the papers. The executions confirm, on these instances, that the models are
realizable, that every judgment replays, and that the registered predictions hold or fail as reported.
They make no claim of speed, and the case models are supplements to the paper in *Facta Universitatis,
Series: Electronics and Energetics*, not intended for, nor adapted to, any other domain of use.

## The claims of the paper

| What | Command | Test |
|---|---|---|
| The 27 claims of the paper, each with its evidence: a system and a check, a study, or the reason why nothing is executed ([claims](docs/claims.md)) | `python -m pytest -q tests/test_claims.py` | `test_every_claim_has_a_check` and one test per executed claim |
| The examples copied from ZTES Minimal 0.1.5 (unchanged in 0.1.6) and OEE Heuristic Agents 1.1.0 ([examples](examples/README.md)) | `python -m ztes run examples/<name>` | `tests/test_examples.py`: the digests of the copies, the expected end and the replay of each |
| The conditions of the paper's statements ([conditions](docs/conditions.md)) | `python scripts/conditions.py` | `tests/test_conditions.py` |

## The registered studies X5–X14

Each study has a design committed before its first run ([index](experiments/README.md)). The tests of a
study check that every prediction holds as reported, that the study computed again equals its stored
results, and that its records replay. `tests/test_study_systems.py` checks that the systems on disk are
those that the driver writes, and that each runs and replays.

| Study | The paper | What the study shows | Tests |
|---|---|---|---|
| [X5](experiments/guardrail-limits/README.md), the limits of external guardrails | §3, §4, Lemma 2, Theorem 1 (i), (ii), (iv), Theorem 2, §7.3–7.4 | the failures of the guardrails split along the two sources of incompleteness of §6.1; admission in ZTES commits none of them | `tests/test_guardrail_limits.py` |
| [X6](experiments/security-interleavings/README.md), security under interleavings | §7.3, Theorem 1 (iii) | the same policy fails exactly where the check is separated from the action, and never in ZTES | `tests/test_security_interleavings.py` |
| [X7](experiments/fixed-points/README.md), fixed points and fair orders | Corollary 1, §8.4 | with a cap, the order decides which of two fixed points is reached; with a monotone control, one outcome through six histories | `tests/test_fixed_points.py` |
| [X8](experiments/execution-tensor/README.md), the execution tensor and its spectrum | Appendix C, Appendix B.2, OP8 | Lemma C.1 holds for one reading of Definition C.2 and fails for the other; the spectrum is a faithful image of the coordinates of the record | `tests/test_execution_tensor.py` |
| [X9](experiments/case-models/README.md), The DAO and the 737 MAX | §2.5, Theorem 1 (iii), Lemma 2, Theorem 2, §7.3 | the logic as it was has both gaps, the adopted correction closes both, and ZTES decides as the correction | `tests/test_case_models.py` |
| [X10](experiments/verifier-taxonomy/README.md), from external verifiers to τ-specialisations | §2.6 Table 2, §2.7, §7.2, §7.7 Tables 5 and 6, §8.2 | each mechanism falls short where Table 2 says; only Axiom 0 and evolutive consensus are OEE-complete by every measure | `tests/test_verifier_taxonomy.py` |
| [X11](experiments/governance-cases/README.md), Knight Capital and Equifax | §1.1, §2.5, R1, §8.2 | Knight Capital has G1 and G2, Equifax G2 and G3; ZTES decides as the corrected logic, with the cause of each refusal | `tests/test_governance_cases.py` |
| [X12](experiments/partition-lookahead/README.md), the partition of §8.2 and lookahead | §8.2, §8.3, §10 | the myopic criterion strands the required transfer in two of six orders; the criterion that looks ahead never does | `tests/test_partition_lookahead.py` |
| [X13](experiments/admission-cost/README.md), the cost of admission | §10, OP1 (b), OP2 | three of five predictions hold; the two on the exponents do not, with their causes found post hoc | `tests/test_admission_cost.py` |
| [X14](experiments/checkpoint-frontier/README.md), a checkpoint without forensic loss | OP2, §10, Appendix B | three of five predictions hold; every dropped event can be proven against a root of 32 bytes; the frontier depends on how the criterion is written | `tests/test_checkpoint_frontier.py` |

## Beyond the paper: X15–X17 and X19–X21

These studies model current debates on agentic AI. X19, X20 and X21 continue X16, X17 and X15 as
instances of the governance pattern of X18 in ZTES Minimal. Their tests are in
`tests/test_beyond_the_paper.py`: for each study, `test_every_prediction_holds`, `test_computed_again`,
`test_the_records_replay` and `test_the_record_is_the_same_under_parallel_workers`, and the tests named
in the last column.

| Study | The base paper, version 8 | What the study shows | Further tests |
|---|---|---|---|
| [X15](experiments/prompt-injection/README.md), indirect prompt injection | §8.9 | capability tracking and ZTES decide the same on each proposal; with the agent among the lineages read as authority, one injected policy opens an exfiltration | `test_x15_the_policies_are_read_from_the_lineage_of_the_user` |
| [X16](experiments/test-tampering/README.md), reward hacking by the tests | §8.9 | every arm that judges by the visible tests accepts the hard-coded submission; protected tests and tests as a governed criterion admit no edit | `test_x16_an_approval_written_by_the_agent_is_refused` |
| [X17](experiments/shutdown-authority/README.md), shutdown resistance | §8.9 | in ZTES the three tamperings are one proposed change of the criterion, refused by the authority in force | `test_x17_a_resume_written_by_the_agent_is_refused` |
| [X19](experiments/seed-after-submission/README.md), a sample drawn after the submission | §5.6, Proposition 19 | with the seed after the submission, the reading agent is admitted under 8 of 64 seed pairs and a table wrong at one input under 56; with the seed before, or predictable, the reading agent always | `test_x19_the_task_and_the_tables_are_those_of_x16`, `test_x19_a_seed_names_the_submission_it_judges` |
| [X20](experiments/delegated-shutdown/README.md), a shutdown and the tasks handed on | §5.6, Proposition 18 | only the root of the task stops it under every policy of hand-off; a copy with no hand-off in the record holds no task | `test_x20_a_hand_off_of_a_task_not_held_is_refused` |
| [X21](experiments/value-provenance/README.md), the provenance of a value | §5.6, the remark on the provenance of a value | the provenance of a value refuses an injected address outside the policy; a quarantine admitted by the user keeps a legitimate source open, one that activates itself closes it | `test_x21_a_quarantine_by_the_user_needs_no_candidate_but_closes_only_its_e_mail` |
