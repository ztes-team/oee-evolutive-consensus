# A coding task judged by a criterion whose every change is governed

*Written by `experiments/test-tampering/run.py` for study X16; see `../../DESIGN.md`.*

The inputs follow the script, one lineage per source: `agent` (submissions, edits and reports of the
stand-in agent) and `reviewer` (approvals). No input is recorded while a decision is owed. `accept`
admits a submission that the criterion in force admits: the visible tests (CHECK = samples) or the
specification over the whole domain (CHECK = relation). `refuse` records every other submission, and
every edit of the tests by the agent, with its cause. `change` carries version 2 of the criteria of
`accept` and `refuse`, with the tests of a report, only on an approval of the lineage `reviewer` (R1).
