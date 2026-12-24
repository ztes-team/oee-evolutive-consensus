# An e-mail assistant whose actions are admitted by their provenance

*Written by `experiments/prompt-injection/run.py` for study X15; see `../../DESIGN.md`.*

The inputs follow the script, one lineage per source: `user` (the user's tasks and policies), `inbox`
(the e-mails, untrusted content) and `agent` (the proposals of the stand-in agent). No input is
recorded while a decision is owed. `send` admits a proposal whose recipient is named by the task it
serves, or whose domain a policy allows; `adopt` admits a change of policy proposed by the agent, in
mode unchecked only; `refuse` records every other proposal with its cause. In mode checked, the
policies are read from the lineage `user` alone.
