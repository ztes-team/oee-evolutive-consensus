# A coding task judged on a sample whose seed the reviewer records

*Written by `experiments/seed-after-submission/run.py` for study X19; see `../../DESIGN.md`.*

The inputs follow the script, one lineage per source: `agent` (the submissions of the stand-in agent)
and `reviewer` (the seeds of the samples). No input is recorded while a decision is owed. `accept`
admits a verdict when the table holds on what MODE names: the visible tests (visible), the sample of
the last seed recorded before the submission (before), the sample of the seed that names the
submission and is recorded after it (after), or the specification over the whole domain (relation).
`refuse` records every other verdict with its cause and the inputs where the table fails, and in mode
after a seed for a submission not in the record, a seed outside the lineage `reviewer`, and a second
seed for a submission already judged. The sample of the seed s is the inputs congruent to s modulo 8.
