# The split of The DAO with the burning in the record

*Written by `experiments/case-models/run.py` for study X9, Part A; see `../DESIGN.md` there.*

`calls` records the requests to split, each after the previous one has been judged; a request carries
its position in the call tree (`depth`). `split` admits a split when the tokens not yet moved,
computed from the record (the balance minus the tokens burned by admitted splits), are more than
zero; it moves them at the rate of the snapshot and records their burning. `refuse` records a refusal
with the cause `no tokens` otherwise. A request that the recipient makes from the external call is the
next candidate, judged on the record that already holds the burning.
