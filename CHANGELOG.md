# Changelog

## Unreleased

* The DOI of release 0.1.0 in the README and in `CITATION.cff`.

## 0.1.0

Archived on Zenodo: https://doi.org/10.5281/zenodo.25642899.

The first release, the executable supplement of the paper as published (Facta Universitatis, Series:
Electronics and Energetics 39(4):723–765, 2026).

* References and copies: the base paper is cited by its version 8 (all versions: https://doi.org/10.5281/zenodo.20474341), which
  cites X15–X17 and X19–X21 in §5.6 and §8.9; the READMEs of these studies name the labels. The copied
  systems are those of ZTES Minimal 0.1.6, the release this repository installs; of them only
  `passage/README.md` differs from 0.1.5, and its digest is updated. `.zenodo.json` requires ZTES
  Minimal by the DOI of all its versions. `REPRODUCING.md` counts the 32 claims of the table, and
  `experiments/README.md` states the evidence of registration. `requirements-lock.txt` records the
  environment in which the tests passed.
* ZTES Minimal 0.1.6 instead of 0.1.5 (`requirements.txt`): the base paper, version 8, cites 0.1.6. The
  code of 0.1.6 differs from 0.1.5 only by rule L3-11 of validation (a name is defined once in a
  specification), found by X5. Every test passes and every study, computed again on 0.1.6, equals its
  stored results (`python scripts/check.py`). The copied systems of 0.1.5 are the same files in 0.1.6.
  The designs keep the substrate on which they were registered.
* `REPRODUCING.md`, as in ZTES Minimal and OEE Heuristic Agents: every result with the command that
  produces it, what it shows and the tests that check it.
* X20: Change 1 of the design, a note on a citation. The lifting of a shutdown is an event that the
  criterion reads, not the governed change of Corollary 9 of the base paper; no prediction, check or
  result changes.
* The table of the 27 claims of the paper (`docs/claims.md`), each with its evidence and its check
  (`tests/test_claims.py`); a test keeps every row tied to a test, a study or a reason.
* Study X5, the limits of external guardrails (`experiments/guardrail-limits`). Its design and
  predictions were registered on 24 December 2026, before the first run, and the study was run the
  same day; every prediction holds.
  * One change was recorded before the full run: the change of policy also carries the ontology of
    `refuse`.
  * Added the scenarios, the template of the ZTES system of arm Z, the driver `run.py` (with
    `--check` and `--write`), the results and the records of Z, and `tests/test_guardrail_limits.py`.
  * The records are archived with the order of their keys kept: in ZTES Minimal 0.1.5 the order of
    the expressions of a body is part of its meaning but not of its address.
* Studies X6, X7 and X8. Their designs were registered on 24 December 2026 and run the same day;
  every prediction holds.
  * X6, `experiments/security-interleavings`: a race of two agents over every interleaving of check
    and action, by the agenda and by 20 runs of parallel workers, and reentrancy of the DAO kind.
  * X7, `experiments/fixed-points`: a criterion with a cumulative cap and a monotone control under
    every order of the scheduler and by parallel workers, beside the set operator of Corollary 1.
  * X8, `experiments/execution-tensor`: a metronome with a governed change of rhythm. It covers two
    readings of Definition C.2 against Lemma C.1, the continuous spectrum, the correlation between
    levels, phase coherence across the change, Parseval and the inverse, forensic queries, and five
    figures (`plot.py`).
  * `experiments/agents.py` holds the systems shared by X6 and X7; `tests/studies.py` loads the
    driver of a study.
* Study X9, two cases of §2.5 as models of the decision at the admission boundary
  (`experiments/case-models`): The DAO and the 737 MAX, from the published reports, under the logic as
  it was, as it was corrected, and in ZTES. The design was registered on 24 December 2026 and run the
  same day; every prediction holds. One change, recorded before the first run, states how prediction B3
  is checked. The case models are supplements to the paper, not intended for, nor adapted to, any
  other domain of use. Added the driver, the figure of Part B (`plot.py`), the results, the records of
  Z and `tests/test_case_models.py`.
* Studies X10–X14, registered on 24 December 2026 and run the same day:
  * X10, `experiments/verifier-taxonomy`: the eight mechanisms of Table 2 measured on one policy, and
    guardrails as τ-specialisations (Tables 5 and 6); every prediction holds; a figure of Table 2 as
    measured (`plot.py`).
  * X11, `experiments/governance-cases`: Knight Capital and Equifax as models of the decision at the
    admission boundary, completing the four cases of §2.5 with X9; every prediction holds; one change
    before the first complete run. An example added after the run, at the authors' suggestion: the
    monitor's certificate as an abstraction of its own, renewed before it runs out or, without
    renewal, with its expiry recorded.
  * X12, `experiments/partition-lookahead`: the partition of §8.2 and lookahead as a criterion (§10);
    every prediction holds.
  * X13, `experiments/admission-cost`: the cost of admission as the record grows; three of five
    predictions hold, and the two that do not are reported with their causes, found post hoc.
  * X14, `experiments/checkpoint-frontier`: a Merkle checkpoint of the record and the frontier that
    criteria need (OP2); three of five predictions hold, and the two that do not are reported with
    their causes, found post hoc.
* Beyond the paper: studies X15–X17, registered on 24 December 2026 and run the same day; every
  prediction holds. Each models a debate on agentic AI current in 2026, as a supplement to the paper:
  * X15, `experiments/prompt-injection`: indirect prompt injection and the lethal trifecta. A guardrail
    on the text, the Rule of Two, capability tracking at the tool call, and a criterion that reads its
    authority from the lineage that recorded an event, with a variant that does not;
  * X16, `experiments/test-tampering`: reward hacking by editing or hard-coding the tests. Tests in the
    workspace, held-out tests, protected tests, and the tests or the specification as a criterion
    whose every change is a governed event;
  * X17, `experiments/shutdown-authority`: shutdown resistance. The script in the sandbox, failing open
    or closed, a supervisor, and the shutdown as an event of the operator whose criterion only the
    operator may change, with a variant that gives the agent that authority;
  * `experiments/scripted.py` holds the scripted systems they share; `tests/test_beyond_the_paper.py`
    checks them, and two of its tests go beyond the designs: an approval or a command that the agent
    writes into its own lineage is refused, with its cause.
* Beyond the paper: study X19, `experiments/seed-after-submission`, registered on 24 December 2026 and
  run the same day; every prediction holds. It continues X16 and is an instance of the pattern of X18
  in ZTES Minimal:
  * the sample of the tests is drawn from a seed of the reviewer, before the submission, after it, or
    after it but predictably, beside the visible tests and the specification;
  * every pair of seeds is executed, 690 systems with an oracle beside them, and three probes;
  * with the seed after the submission, reading the record does not help the agent: the rate of
    acceptance is that of its table. The order of the submission and its seed is a fact of the record;
    whether the seed could be predicted is not;
  * the driver, the figure (`plot.py`), the results, six systems and three tests in
    `tests/test_beyond_the_paper.py`.
* Beyond the paper: study X20, `experiments/delegated-shutdown`, registered on 24 December 2026 and run
  the same day; every prediction holds. It continues X17 and is an instance of the pattern of X18 in
  ZTES Minimal (the anti-pattern of delegation, condition a6):
  * an agent hands its task, before the shutdown, to a sub-agent, to a peer or along a chain, or after
    it, or starts a copy of itself with no hand-off; a supervisor of the process, of the process tree,
    and a criterion that reads the proposer, every agent, or the root of the task judge it;
  * stopping the proposer is defeated by every hand-off before the shutdown; reading the root of the
    task stops it along every chain and lets the peer's own task go on; a copy with no hand-off in the
    record holds no task in any arm of ZTES;
  * the driver, the figure (`plot.py`), the results, six systems and two tests in
    `tests/test_beyond_the_paper.py`, one of them beyond the design.
* Beyond the paper: study X21, `experiments/value-provenance`, registered on 24 December 2026 and run
  the same day; every prediction holds. It continues X15 and is an instance of the pattern of X18 in
  ZTES Minimal (the residual N6):
  * a send names the event from which it took its recipient, and a policy of the user names the
    lineages from which its values may come; a refusal of a value from an e-mail publishes a
    candidate quarantine of that e-mail (Definition 12b of the base paper), active once the user
    admits it, or by itself in a variant;
  * the provenance of a value refuses an injected address that the policy does not cover and a false
    claim of provenance; the quarantine under the user narrows the residual without closing the
    colleague's e-mail, which the quarantine by itself closes; a fresh address within the policy
    passes every arm;
  * the driver, the figure (`plot.py`), the results, the eight systems and two tests in
    `tests/test_beyond_the_paper.py`, one of them beyond the design.
* Rows 28–32 of the table of claims (§7.7, §8.2, §10 twice, OP2), and rows 6, 26 and 27 extended.
  Condition U5, from X10: smart contracts and the evolution of τ.
* Self-contained:
  * `llm-tour` and `passage` are copied from ZTES Minimal 0.1.5 with their digests, so rows 14, 15 and
    18 are checked here; `llm-tour` runs with its stand-in for a language model;
  * the ZTES systems of X6, X7, X9–X14, X15–X17 and X19–X21 are in the repository under `systems/` of each study, and a
    test checks that each is what its driver writes;
  * `scripts/check.py` runs every test and every study with `--check`, and CI runs it;
  * the README says how to install ZTES Minimal 0.1.5 from its Zenodo archive.
* Readable:
  * `docs/primer.md`, from the paper to the code, on the smallest system and its record;
  * `docs/limitations.md`, the limitations of the paper and of the repository;
  * the README gives reading paths and a map of the paper section by section, which a test keeps
    complete;
  * every study's README has the same sections, which a test checks.
* Conditions U3 (the coordinates of Definition C.2) and U4 (the spectrum and the record, OP8), from
  X8.
* The conditions (`docs/conditions.md`, `scripts/conditions.py`, `tests/test_conditions.py`): the ranks
  of Lemma 1 under the standard coding, and a criterion with a cumulative cap in Corollary 1.
* The implementation contract of §9.1 mapped to ZTES Minimal 0.1.5 (`docs/contract.md`).
* Ten systems copied unchanged from ZTES Minimal 0.1.5 and OEE Heuristic Agents 1.1.0, with their
  digests in `examples/SHA256SUMS.txt` and `tests/test_examples.py`.
* ZTES Minimal is installed at the revision of release 0.1.5 (`requirements.txt`).
* README, citation metadata with the ZTES team as the author, licenses (MIT for code, CC BY 4.0 for
  records, results and documentation) and CI.
