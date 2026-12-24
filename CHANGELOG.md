# Changelog

## Unreleased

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
* The planned studies X6–X8 (`experiments/README.md`).
* The conditions (`docs/conditions.md`, `scripts/conditions.py`, `tests/test_conditions.py`): the ranks
  of Lemma 1 under the standard coding, and a criterion with a cumulative cap in Corollary 1.
* The implementation contract of §9.1 mapped to ZTES Minimal 0.1.5 (`docs/contract.md`).
* Ten systems copied unchanged from ZTES Minimal 0.1.5 and OEE Heuristic Agents 1.1.0, with their
  digests in `examples/SHA256SUMS.txt` and `tests/test_examples.py`.
* ZTES Minimal is installed at the revision of release 0.1.5 (`requirements.txt`).
* README, citation metadata with the ZTES team as the author, licenses (MIT for code, CC BY 4.0 for
  records, results and documentation) and CI.
