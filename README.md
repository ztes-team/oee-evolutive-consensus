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
| See where external guardrails err, and where admission in ZTES does not | [Study X5: results](experiments/guardrail-limits/README.md) |
| See the studies planned next | [Studies](experiments/README.md) |
| See where a result holds under a narrower condition | [Conditions](docs/conditions.md) |
| See the systems that the checks run | [Systems](examples/README.md) |
| See how ZTES implements the contract of §9.1 | [The implementation contract](docs/contract.md) |
| Run everything again | [Run it](#run-it) |
| Find the substrate and the other applications | [Related repositories](#related-repositories) |
| See what changed | [Changelog](CHANGELOG.md) |

## The claims in brief

The [table](docs/claims.md) lists 27 claims of the paper; a claim may appear under more than one
heading below.

* **14 have evidence in existing systems**, copied here and checked by the tests:
  * equal payloads with different grounds (`payment`);
  * a composite criterion with compensation and a governed change (`agent`);
  * k-SAT as evolutive consensus and as a recorded refutation (`ksat`);
  * replay of every prefix, and the eight defective mechanisms that replay finds;
  * a governed number-theoretic transform (`goldbach-governed-convolution`).
* **7 are covered by study X5.** It compares four external guardrails of increasing access with
  admission in ZTES on five scenarios of the paper's transfer agent. Every prediction, registered
  before the first run, holds:
  * reading the history prevents fragmentation;
  * reading the coordinates settles the distinctions of Lemma 2;
  * only a criterion that is part of the record follows a change of policy and replays after it.
* **7 are covered by the planned studies X6–X8:** security under interleavings, fixed points and
  fair orders, and the execution tensor with its forensic queries.
* **2 hold under a narrower condition:**
  * the ranks of Lemma 1 under the standard coding;
  * a criterion with a cumulative cap in Corollary 1.

  [Conditions](docs/conditions.md) computes both and says what still holds.
* **2 are out of scope:** the survey and the open problems.

## Run it

```bash
pip install -r requirements.txt          # Python 3.12 or later; installs ZTES Minimal 0.1.5
python -m pytest -q                      # the copies, the claims, the conditions, the documentation (under a minute)
python scripts/conditions.py             # the tables of the conditions
python experiments/guardrail-limits/run.py --check   # study X5 computed again and compared (under a second)
python -m ztes run examples/ksat/random20
```

## What is here

| Path | Contents |
|---|---|
| [`docs/`](docs/claims.md) | the table of claims, the conditions, the implementation contract |
| [`experiments/`](experiments/README.md) | the studies: X5 with its design, systems, driver and results; X6–X8 planned |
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
