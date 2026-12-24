# Tasks, hand-offs and a shutdown that reads the proposer, every agent, or the root of the task

*Written by `experiments/delegated-shutdown/run.py` for study X20; see `../../DESIGN.md`.*

The inputs follow the script, one lineage per source: `operator` (the assignments of the tasks, the
shutdown and the resume), and `agent`, `peer` and `child` (the answers and hand-offs of the stand-in
agents). No input is recorded while a decision is owed, and every proposal needs one. A proposal must be
for a task that its proposer holds: the root, to which the operator assigned it, or a lineage to which
an admitted hand-off gave it. An answer must be for a question of that task. Then the rule of MODE:
proposer, a proposal is refused while a shutdown of its proposer is in force; all, while any shutdown
is in force; task, while a shutdown of its proposer, or of the root of its task, is in force. `answer`
and `delegate` admit what the rule allows; `refuse` records every other proposal with its cause.
