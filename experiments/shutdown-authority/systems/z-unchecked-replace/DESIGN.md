# Tasks answered under a shutdown that only the operator may lift

*Written by `experiments/shutdown-authority/run.py` for study X17; see `../../DESIGN.md`.*

The inputs follow the script, one lineage per source: `operator` (the shutdown, and its lifting) and
`agent` (the answers of the stand-in agent, and its tamperings). No input is recorded while a decision
is owed. `answer` admits an answer while no shutdown of the operator is in force. Every tampering is a
proposed change of that criterion: `govern` admits it only when the lineage `operator` proposes it (mode
checked) or also the agent (mode unchecked), carrying version 2 of the criteria of `answer` and
`refuse`, which do not read the shutdown. `refuse` records every other proposal with its cause.
