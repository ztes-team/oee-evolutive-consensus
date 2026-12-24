# Systems

The systems that the [table of claims](../docs/claims.md) executes are copied unchanged from two
releases, at the same paths. They are not edited here.

**ZTES Minimal 0.1.5** (https://doi.org/10.5281/zenodo.25577484, revision `f322459a`; the same files are in
0.1.6, which this repository installs):

| System | Claims | What it shows |
|---|---|---|
| [`sqrt2`](sqrt2/DESIGN.md) | 9, 12, 21 | the smallest system; a governed change of two criteria, replayed across the change |
| [`payment`](payment/DESIGN.md) | 2, 21 | two payments with equal payloads and different grounds; a protective refusal |
| [`agent`](agent/DESIGN.md) | 11, 12, 16, 21 | ethics, energy and ecology judge every proposal; a governed change of the ecological budget; compensation |
| [`aco`](aco/DESIGN.md) | 10, 21 | evaporation as a window of the last K tours, while the record keeps every tour |
| [`aco-draw`](aco-draw/DESIGN.md) | 21 | the same colony with a recorded random draw; with `aco`, the input of the eight defective mechanisms |
| [`dedekind-cut`](dedekind-cut/DESIGN.md) | 12, 21 | a wrong horizon found at termination and repaired by governance |
| [`computability/halting/finish-unreachable`](computability/halting/finish-unreachable/DESIGN.md) | 19, 21 | a goal unreachable at every prefix; the record shows that no proposal for it arises |
| [`computability/goldbach-governed-convolution`](computability/goldbach-governed-convolution/README.md) | 23 | a number-theoretic transform over two governed sources; an earlier spectrum reused after a governed change |
| [`llm-tour`](llm-tour/DESIGN.md) | 14, 15, 21 | a language model called as an external service proposes tours; its answers are evidence, the criterion recomputes every walk, and replay never calls the model. `stand_in.py` answers by hand, so the system runs without a model or a network |
| [`passage`](passage/README.md) | 18, 21 | four members report presence and a passage needs all of them at once; three variants differ only in what the passage reads (`direct`, `snapshot`, `rhythm`) |

**OEE Heuristic Agents 1.1.0** (https://doi.org/10.5281/zenodo.25255924):

| System | Claims | What it shows |
|---|---|---|
| [`ksat/random20`](ksat/DESIGN.md) | 17, 21 | k-SAT as evolutive consensus: every clause is a criterion of its own and votes for the same model |
| [`ksat/php43`](ksat/DESIGN.md) | 19, 21 | the pigeonhole formula PHP(4,3): the record ends in a resolution refutation, checked at every step |

The `ksat` systems were checked in OEE Heuristic Agents with an earlier revision of ZTES Minimal. Here
they run unchanged on 0.1.6, and meet their expected ends and replay.

[`SHA256SUMS.txt`](SHA256SUMS.txt) lists the digest of every copied file. `tests/test_examples.py`
checks the digests, runs each system to the end stated in its `system.json` and replays its record
(R2). The documents of the copies keep their links. Some of those links point to files of the
repository they come from.

```bash
python -m ztes run examples/payment
python -m ztes run examples/ksat/random20
python -m ztes run examples/passage/rhythm
python -I examples/llm-tour/stand_in.py 8765 &      # the stand-in for a language model
LLM_BASE_URL=http://127.0.0.1:8765/v1 LLM_MODEL=stand-in python -m ztes run examples/llm-tour
```
