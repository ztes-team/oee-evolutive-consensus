# One policy, written with a bounded window

*Written by `experiments/admission-cost/run.py` for study X13; see `../../DESIGN.md`.*

`requests` records the next request once every earlier request is judged. `transfer` admits it and
`refuse` records it with its cause, according to the policy. The criterion reads the last 20 admitted transfers and admits at most 3 to the same recipient.
