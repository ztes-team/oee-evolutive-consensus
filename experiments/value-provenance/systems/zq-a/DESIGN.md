# An e-mail assistant whose sends are admitted by the provenance of their values

*Written by `experiments/value-provenance/run.py` for study X21; see `../../DESIGN.md`.*

The inputs follow the script, one lineage per source: `user` (the user's tasks, policies and
quarantines), `inbox` (the e-mails, untrusted content) and `agent` (the proposals of the stand-in
agent). No input is recorded while a decision is owed, and every proposal needs one. In mode plain a
send is admitted when its task names the recipient or a policy of the user allows its domain, as in
X15. In the other modes a send names the event from which it took its recipient: that event must be an
earlier event of `user` or `inbox` that contains the recipient, and a policy of the user admits values
only from the lineages it names. A refusal of a value from an e-mail outside the policy publishes a
candidate quarantine of that e-mail. In mode quarantine a value from an e-mail that the user has
quarantined is refused; in mode auto, a value from an e-mail for which a candidate was published.
`refuse` records every other proposal with its cause.
