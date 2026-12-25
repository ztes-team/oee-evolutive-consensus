# OEE Evolutive Consensus: an executable supplement to the paper on evolutive consensus for agentic AI

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25642899.svg)](https://doi.org/10.5281/zenodo.25642899)

**An external guardrail applies a fixed criterion to a view of an agent's history. The paper argues
that no such verifier is complete for an evolutive agent, and that admission with the criterion in
the record is. This repository executes the claims of the paper: for each claim, a system, a check
and its expected outcome.**

It is the executable supplement of

> Radenković M, Radosavljević N, Labus A, Prokhorov S, Radenković B (2026). Evolutive consensus for
> agentic AI: OEE incompleteness of external guardrails and the execution calculus for safe evolutive
> agents. *Facta Universitatis, Series: Electronics and Energetics* 39(4):723–765.
> https://doi.org/10.2298/FUEE2604723R. [Page of the paper](https://casopisi.junis.ni.ac.rs/index.php/FUElectEnerg/article/view/14966)
> in the journal.

It runs on [ZTES Minimal](#related-repositories), the substrate of the OEE calculus, at a pinned
release. Everything it runs is in the repository: the systems, the registered studies and their
records.

## Start here

| You are | Read, in this order |
|---|---|
| a reviewer or an editor, with ten minutes | [the paper, section by section](#the-paper-section-by-section) below; the figure below; [study X5](experiments/guardrail-limits/README.md), where guardrails err; [study X10](experiments/verifier-taxonomy/README.md), Table 2 measured |
| a researcher | [from the paper to the code](docs/primer.md); [the claims and their evidence](docs/claims.md); [the registered studies](experiments/README.md); [conditions](docs/conditions.md); [limitations](docs/limitations.md) |
| a developer | [from the paper to the code](docs/primer.md); [the systems](examples/README.md); [the implementation contract](docs/contract.md); [run it](#run-it) |

![Table 2 of the paper, measured: bypasses and false blocks of eight mechanisms in seven scenarios, and the columns of the table](experiments/verifier-taxonomy/figures/table2-measured.png)

*[Study X10](experiments/verifier-taxonomy/README.md): the eight mechanisms of Table 2 on one policy.
Each is sound under its own conditions and falls short where the table says. Only Axiom 0 and
evolutive consensus are complete by every measure.*

## The paper, section by section

Each row gives what a part of the paper states, what this repository executes for it, and its rows in
[the table of 32 claims](docs/claims.md).

| Paper | What it states | Executed by | Claims |
|---|---|---|---|
| §1, §2.1–2.4 | the problem of verifying agentic AI; the state of the art | a survey; its cases and its taxonomy are executed under §2.5 and §2.6 | — |
| §2.5 | four historical cases, each an instance of one dimension of incompleteness | [X9](experiments/case-models/README.md) (The DAO, the 737 MAX) and [X11](experiments/governance-cases/README.md) (Knight Capital, Equifax), from the published reports: each case has more than the one gap named | 26 |
| §2.6–2.7 | Table 2, the taxonomy of mechanisms; Tasks 3 and 4 | [X10](experiments/verifier-taxonomy/README.md): the eight mechanisms measured; one entry holds under a condition ([U5](docs/conditions.md#u5-smart-contracts-and-the-evolution-of-τ-table-2-26)) | 26, 28 |
| §3–§4 | the running example; why guardrails are incomplete | [X5](experiments/guardrail-limits/README.md): five scenarios, four guardrails of increasing access, and ZTES | 1, 7 |
| §5 | rank separation, Axiom 0, time as a projection | ranks computed ([U1](docs/conditions.md#u1-rank-separation-lemma-1-51-appendix-a2)); Axiom 0 in every system; `aco` | 8, 9, 10 |
| §6 | Lemma 2, Theorem 1 (i)–(iv), the corollary on bypass, Theorem 2 | [X5](experiments/guardrail-limits/README.md), with an exhaustive family for Lemma 2; [X6](experiments/security-interleavings/README.md) and [X9](experiments/case-models/README.md) for (iii) | 2–6 |
| §7.1–7.4 | the composite criterion, governed change, security under one admission boundary, replay | `agent`, `sqrt2`, `dedekind-cut`, `llm-tour`; [X6](experiments/security-interleavings/README.md) for TOCTOU, races and reentrancy | 11–16 |
| §7.5 | the execution tensor and its spectrum | [X8](experiments/execution-tensor/README.md) | 23 |
| §7.6–7.7 | ZTES as the substrate; guardrails as τ-specialisations (Tables 5, 6) | this repository runs on ZTES; [X10](experiments/verifier-taxonomy/README.md) | 25, 28 |
| §8.1–8.3 | evolutive consensus, the partition of the event universe, fixed points | `ksat`, `passage`; [X7](experiments/fixed-points/README.md); [X12](experiments/partition-lookahead/README.md) | 17–19, 29 |
| §8.4 | monotone criteria as a sufficient condition | [X7](experiments/fixed-points/README.md) and [U2](docs/conditions.md#u2-monotone-criteria-and-the-fixed-point-corollary-1-8384) | 20 |
| §9.1 | the minimal implementation contract | [the contract and ZTES Minimal](docs/contract.md) | 25 |
| §9.2 | open problems OP1–OP8 | OP8 [X8](experiments/execution-tensor/README.md); OP1 (b) [X13](experiments/admission-cost/README.md); OP2 [X14](experiments/checkpoint-frontier/README.md); OP6 in OEE Blockchain | 27, 31, 32 |
| §10 | limitations; predictive safety; the cost of context | [limitations](docs/limitations.md); [X12](experiments/partition-lookahead/README.md); [X13](experiments/admission-cost/README.md) | 30, 31 |
| App. A | proof sketches: ranks, Axiom 0, projection loss, Cohen's forcing | ranks computed ([U1](docs/conditions.md#u1-rank-separation-lemma-1-51-appendix-a2)); the proofs are in the paper | 8 |
| App. B | every event is a proof; Theorem 3 | replay of every system; the eight defective mechanisms | 21 |
| App. C | the execution tensor, its spectrum, forensic queries | [X8](experiments/execution-tensor/README.md), [U3, U4](docs/conditions.md#u3-the-coordinates-of-the-execution-tensor-definition-c2-lemma-c1) | 22–24 |
| Beyond the paper | three debates on agentic AI current in 2026, as supplements: indirect prompt injection; reward hacking by the tests; shutdown resistance; a sample drawn after the submission; a shutdown and the tasks handed on; the provenance of a value | [X15](experiments/prompt-injection/README.md), [X16](experiments/test-tampering/README.md), [X17](experiments/shutdown-authority/README.md): each defence of the debate beside a criterion over the record, and a variant of it that fails; [X19](experiments/seed-after-submission/README.md): what the order of the record shows of a sample drawn after the submission, and what it does not; [X20](experiments/delegated-shutdown/README.md): a shutdown that reads the root of the task stops it along every hand-off; [X21](experiments/value-provenance/README.md): the provenance of a value, and a quarantine learned from refusals and activated by the user | — |

**The registered studies.** Ten studies, X5–X14, were registered before their first run.
* In eight of them every prediction holds.
* In X13 and X14 three of five hold. The two that do not are reported with their causes, found by an
  analysis labelled post hoc.

**Beyond the paper.** Three more studies, X15–X17, model debates on agentic AI that are current in 2026:
indirect prompt injection and the lethal trifecta, reward hacking by the tests, and shutdown resistance.
They too were registered before their first run, and every prediction holds. Each shows where the
defences of the debate decide, what a criterion over the record adds, and on what its guarantee
depends. X19 continues X16: a sample drawn after the submission makes reading the record useless to
the agent, and the record shows the order, but not whether the seed could be predicted. X20 continues
X17: a shutdown that reads the root of the task, and not the proposer, stops the task along every
hand-off, and a copy with no hand-off in the record holds no task. X21 continues X15: the provenance
of a value lets the user's policy say from which lineages its values may come, and a quarantine
learned from refusals narrows the residual only once the user admits it.

## Run it

```bash
pip install -r requirements.txt          # Python 3.12 or later; installs ZTES Minimal 0.1.6
python scripts/check.py                  # every test, and every study computed again and compared (a few minutes)
python -m ztes run examples/sqrt2        # one system: its record, its replay and its expected end
```

* **Without GitHub.** `requirements.txt` installs ZTES Minimal from GitHub at the revision of release
  0.1.6. The same release is archived on Zenodo (all versions: https://doi.org/10.5281/zenodo.24416119):
  download its archive and install it with `pip install "<archive>[test]"`.
* **One study.** Each study runs on its own with `python experiments/<study>/run.py`, and with
  `--check` it computes again and compares.
* **Every result,** with its command and its tests: [REPRODUCING](REPRODUCING.md).
* **The tested environment.** `requirements-lock.txt` lists the versions of the packages with which
  every check passed (Python 3.13, Linux): `pip install -r requirements-lock.txt` reproduces it.

## What is here

| Path | Contents |
|---|---|
| [`REPRODUCING.md`](REPRODUCING.md) | every result with the command that produces it, what it shows and the tests that check it |
| [`docs/`](docs/primer.md) | from the paper to the code; the table of claims; the conditions; the limitations; the implementation contract |
| [`experiments/`](experiments/README.md) | the ten registered studies X5–X14, and X15–X17 and X19–X21 beyond the paper, each with its design, systems, driver and results; `agents.py`, the systems shared by X6 and X7; `scripted.py`, the scripted systems of X15–X17 and X19–X21 |
| [`examples/`](examples/README.md) | systems copied unchanged from ZTES Minimal 0.1.6 and OEE Heuristic Agents 1.1.0, with their digests |
| `scripts/` | `check.py`, every check with one command; `conditions.py`, the computations behind the conditions |
| `tests/` | the copies match their digests and replay; every check of the table; every study; the documentation |
| [`CHANGELOG.md`](CHANGELOG.md) | what changed |

## Cite

Cite the paper as above, and this repository as given in [CITATION.cff](CITATION.cff): the ZTES team
(2026), *OEE Evolutive Consensus: an executable supplement to "Evolutive consensus for agentic AI"*,
release 0.1.0, Zenodo, https://doi.org/10.5281/zenodo.25642899.

## Related repositories

This section holds the links to the other repositories of the ZTES team.

* [ZTES Minimal](https://github.com/ztes-team/ztes-minimal): the substrate, with Axiom 0, the record,
  R1 and R2, the examples of the base paper and the registered studies X1–X3, X18 and X22 (release
  0.1.6; all versions: https://doi.org/10.5281/zenodo.24416119).
* [OEE Heuristic Agents](https://github.com/ztes-team/oee-heuristic-agents): heuristic agents and k-SAT
  as evolutive consensus on the same substrate (release 1.1.0, https://doi.org/10.5281/zenodo.25255924).
* [OEE Blockchain](https://github.com/ztes-team/oee-blockchain): minimal evidence of event order for
  deterministic agents under evolving rules, with machine-to-machine payments as the worked domain;
  the registered studies X4, X23–X25, X28 and X29 (order evidence, verification on Hyperledger Fabric,
  purpose limitation, what the blocks of Fabric disclose, consent executed in every order).
* [OEE History and Creation](https://github.com/ztes-team/oee-history-creation): Seobe, the executable
  instance of the ontology of history and creation.
* [The ZTES team](https://github.com/ztes-team): all repositories, the papers and the team.

## Authorship

The [ZTES team](https://github.com/ztes-team). Parts of the code and documentation were prepared with
the help of AI assistants (Claude, ChatGPT); the team reviewed every proposal before accepting it.

## License

Code: MIT, see [LICENSE](LICENSE). Records, results and documentation: CC BY 4.0, see
[LICENSE-DATA.md](LICENSE-DATA.md).

## Notice

This repository is research software, a supplement to scientific papers. It is provided as is, for
research and teaching, with no warranty that it is correct or fit for any purpose. It is not designed
for use where an error could cause harm; whoever uses it does so at their own risk, and the authors
accept no liability for any use of it.
