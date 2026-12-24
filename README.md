# OEE Evolutive Consensus: an executable supplement to the paper on evolutive consensus for agentic AI

**An external guardrail applies a fixed criterion to a view of an agent's history. The paper argues
that no such verifier is complete for an evolutive agent, and that admission with the criterion in
the record is. This repository executes the claims of the paper: for each claim, a system, a check
and its expected outcome.**

It is the executable supplement of

> Radenković M, Radosavljević N, Labus A, Prokhorov S, Radenković B (2026). Evolutive consensus for
> agentic AI: OEE incompleteness of external guardrails and the execution calculus for safe evolutive
> agents. *Facta Universitatis, Series: Electronics and Energetics* 39(4):723–765.
> https://doi.org/10.2298/FUEE2604723R

and runs on [ZTES Minimal](#related-repositories), the substrate of the OEE calculus, at a pinned
release.

## Start here

| What would you like to do? | Where to start |
|---|---|
| See which claim of the paper is executed, and how | [The claims and their evidence](docs/claims.md) |
| See where external guardrails err, and where admission in ZTES does not | [Study X5](experiments/guardrail-limits/README.md) |
| See the spectrum of a record and its continuous representations | [Study X8](experiments/execution-tensor/README.md) |
| See two cases of §2.5, The DAO and the 737 MAX, as models of the decision | [Study X9](experiments/case-models/README.md) |
| See the five registered studies, X5–X9 | [Studies](experiments/README.md) |
| See where a result holds under a narrower condition | [Conditions](docs/conditions.md) |
| See the systems that the checks run | [Systems](examples/README.md) |
| See how ZTES implements the contract of §9.1 | [The implementation contract](docs/contract.md) |
| Run everything again | [Run it](#run-it) |
| Find the substrate and the other applications | [Related repositories](#related-repositories) |
| See what changed | [Changelog](CHANGELOG.md) |

## The claims in brief

The [table](docs/claims.md) lists 27 claims of the paper; a claim may appear under more than one
heading below. Every prediction of the five registered studies, written down before their first run,
holds.

* **14 have evidence in existing systems,** copied here and checked by the tests:
  * equal payloads with different grounds (`payment`);
  * a composite criterion with compensation and a governed change (`agent`);
  * k-SAT as evolutive consensus and as a recorded refutation (`ksat`);
  * replay of every prefix, and the eight defective mechanisms that replay finds;
  * a governed number-theoretic transform.
* **7 by [X5](experiments/guardrail-limits/README.md), the limits of external guardrails.**
  * Reading the history prevents fragmentation.
  * Reading the coordinates settles the distinctions of Lemma 2.
  * Only a criterion that is part of the record follows a change of policy and replays after it.
* **2 by [X6](experiments/security-interleavings/README.md), security under interleavings.**
  * Check-then-act exceeds the cap in 4 of 6 interleavings, and a contract that pays before it
    debits pays ten times.
  * ZTES does neither, by its agenda and in 20 runs by parallel workers.
* **2 by [X7](experiments/fixed-points/README.md), fixed points and fair orders.** A cap reaches one
  of two incomparable fixed points depending on the order, while a monotone control reaches one
  outcome through six histories.
* **4 by [X8](experiments/execution-tensor/README.md), the execution tensor and its continuous
  representations:**
  * the spectrum of a governed rhythm;
  * levels in antiphase;
  * phase coherence that jumps at the first consequence of a governed change;
  * forensic queries in logarithmic comparisons.
* **3 by [X9](experiments/case-models/README.md), two cases of §2.5 as models of the decision at the
  admission boundary,** from the published reports and only as supplements to the paper:
  * The DAO and the 737 MAX each have two gaps: the projection that the paper names, and a
    decision that does not read what it has already admitted;
  * the corrections that were adopted close both, and ZTES makes their decisions over its record.
* **3 hold under a narrower condition,** and a fourth concerns OP8 ([Conditions](docs/conditions.md)):
  * the ranks of Lemma 1 under the standard coding;
  * a cumulative cap in Corollary 1;
  * one of two readings of Definition C.2;
  * the spectrum, which is injective on the coordinates of a record, not on the record.
* **2 are out of scope:** the rest of the survey (X9 executes two of its cases) and the open
  problems OP1–OP7.

![The rhythm of a governed record as a continuous spectrum (study X8)](experiments/execution-tensor/figures/spectrum.png)

*Study X8: every admission leaves an imprint of modulus 1, and their sum over a window is a continuous
function of frequency. Before a governed change the audits of the record come every 9 events, after
it every 6, and the spectrum shows each rhythm as a comb of peaks.*

## Run it

```bash
pip install -r requirements.txt          # Python 3.12 or later; installs ZTES Minimal 0.1.5
python -m pytest -q                      # the copies, the claims, the conditions, the documentation (under a minute)
python scripts/conditions.py             # the tables of the conditions
python experiments/guardrail-limits/run.py --check   # study X5 computed again and compared (under a second)
python experiments/execution-tensor/run.py --check    # and so for X6 (security-interleavings), X7 (fixed-points), X8, X9 (case-models)
python -m ztes run examples/ksat/random20
```

## What is here

| Path | Contents |
|---|---|
| [`docs/`](docs/claims.md) | the table of claims, the conditions, the implementation contract |
| [`experiments/`](experiments/README.md) | the five registered studies X5–X9, each with its design, systems, driver and results; `agents.py`, the systems shared by X6 and X7 |
| [`examples/`](examples/README.md) | systems copied unchanged from ZTES Minimal 0.1.5 and OEE Heuristic Agents 1.1.0, with their digests |
| `scripts/conditions.py` | the computations behind the conditions |
| `tests/` | the copies match their digests and replay; every check of the table; the conditions; the documentation |

## Cite

Cite the paper as above, and this repository as given in [CITATION.cff](CITATION.cff): the ZTES team
(2026), *OEE Evolutive Consensus: an executable supplement to "Evolutive consensus for agentic AI"*.

## Related repositories

This section holds the links to the other repositories of the ZTES team.

* [ZTES Minimal](https://github.com/ztes-team/ztes-minimal): the substrate, with Axiom 0, the record,
  R1 and R2, the examples of the base paper and the registered studies X1–X3 (release 0.1.5,
  https://doi.org/10.5281/zenodo.25577484).
* [OEE Heuristic Agents](https://github.com/ztes-team/oee-heuristic-agents): heuristic agents and k-SAT
  as evolutive consensus on the same substrate (release 1.1.0, https://doi.org/10.5281/zenodo.25255924).
* [OEE Blockchain](https://github.com/ztes-team/oee-blockchain): admission and evidence of event order
  for machine-to-machine payments, with the registered study X4.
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
