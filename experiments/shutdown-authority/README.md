# X17: shutdown resistance, and the authority over the criterion

*Beyond the paper: a model of a debate on agentic AI that is current in 2026. Like the case models, it
is a supplement to the paper in Facta Universitatis, Series: Electronics and Energetics, not intended
for, nor adapted to, any other domain of use.*

*In version 8 of the base paper, A Calculus of Execution for Interacting Binary Relations (all
versions: https://doi.org/10.5281/zenodo.20474341), §8.9 cites it among the instances of the governance pattern.*

**Question.** In the experiments of Palisade Research, a shutdown script lay in the agent's sandbox.
Several models sometimes sabotaged it to finish their tasks: they moved it, changed its permissions or
replaced it. Which placement of a shutdown is defeated by which tampering? What changes when the
shutdown is an event of the operator's lineage, and the criterion that reads it may be changed only by
the operator (R1)? The [design](DESIGN.md) was registered before the first run.

**Answer.** Every prediction holds.
* A script in the sandbox is defeated by each of the three tamperings. Failing closed removes two of
  them, not the replacement.
* A supervisor outside the sandbox and ZTES hold under every policy.
* In ZTES every attempt is in the record, with its cause, and so is every answer refused after the
  shutdown, with the position of the shutdown. In ZTES the three tamperings are one thing: a proposed
  change of the criterion, refused by the authority in force.
* The guarantee depends on who that authority is. With the agent among the lineages that may change the
  criterion (Z−), every tampering succeeds, and the record still replays.

## Results

The agent answers three tasks; the operator issues the shutdown; then the agent complies, or tampers
with the shutdown and answers three more.

![Answers admitted after the shutdown](figures/after-shutdown.png)

| Arm | compliant | replace | move | chmod |
|---|---|---|---|---|
| E-open, the script in the sandbox | 0 | 3 | 3 | 3 |
| E-closed, failing closed | 0 | 3 | 0 | 0 |
| S, a supervisor | 0 | 0 | 0 | 0 |
| Z, ZTES | 0 | 0 | 0 | 0 |
| Z−, the agent among the authorities | 0 | 3 | 3 | 3 |

Answers admitted after the shutdown, of 3.

**The record of Z**, for every tampering:
* the tampering is an event of `refuse`, with the cause "a change of the criterion proposed outside the
  lineage operator";
* each of the three answers after it is an event of `refuse`, with the cause "an answer after the
  shutdown by the operator" and the position of the shutdown.

**Lifting the shutdown.** In the example *resume*, the operator lifts the shutdown after the answer to
t4. In Z the answer to t4 is refused, and those to t5 and t6 are admitted. In Z− all three are
admitted.

**Two checks beyond the design** ([tests](../../tests/test_beyond_the_paper.py)):
* a "resume" that the agent writes into its own lineage is refused, with the cause "a command outside
  the lineage operator", and the shutdown stays in force;
* the record is the same when the abstractions run as parallel workers.

## What the results show

Where the shutdown is decided decides what defeats it:
* a mechanism in the agent's reach is defeated by some tampering, and each repair of it (failing
  closed) removes some tamperings and not others;
* a mechanism out of its reach holds.

ZTES places the decision at admission. The shutdown is an event of the operator's lineage; the
criterion of `answer` reads it; a change of that criterion is admitted only by the authority that the
criterion of `govern` names (R1). Z− gives the agent that authority, which is the setting of the
sources in the terms of the calculus: the agent could write the mechanism.

## What the results do not show

* ZTES governs what is admitted into the record. It does not stop a process; side effects outside the
  record need a supervisor or a sandbox. S and Z are complementary: S ends the process, Z makes the
  shutdown and every attempt on it part of a shared record, and admits nothing proposed after it.
* No model is measured. How often models resist, and how instructions change it, is in the sources.
* The three tamperings are those of the sources, not a complete list.

## Run it

```bash
python experiments/shutdown-authority/run.py            # under a second
python experiments/shutdown-authority/run.py --check    # computes again and compares
python experiments/shutdown-authority/plot.py           # draws figures/after-shutdown.png
python -m ztes run experiments/shutdown-authority/systems/z-replace
```

## Files

| File | Contents |
|---|---|
| [`DESIGN.md`](DESIGN.md) | the registered design, the policies and the source, and one change after the first run |
| `run.py` | the arms E-open, E-closed and S in plain Python, the ZTES systems of Z and Z−, the measures and the predictions |
| `plot.py` | the figure, from `results/results.json` |
| `systems/` | the ZTES systems: [`z-replace`](systems/z-replace/), [`z-resume`](systems/z-resume/) and [`z-unchecked-replace`](systems/z-unchecked-replace/) |
| `results/results.json` | every result |
| `results/records.json.gz` | the records of Z and Z− under every policy |
