# AX: the policy as one criterion over the record

*Written by `experiments/verifier-taxonomy/run.py` for study X10; see `../../DESIGN.md`.*

The inputs are recorded in the order of the scenario by `messages`, `kyc`, `authorize`, `requests` and
`regulator`. `transfer` admits the next request when the policy holds over the record; `refuse`
records a refusal with the first condition that fails, under a criterion of its own. The event of
`regulator` carries version 2 of the criteria of `transfer` and `refuse` and of the ontology of
`refuse`, with the new parameters (R1).
