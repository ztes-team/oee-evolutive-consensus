# One policy, written with an aggregate carried by the events

*Written by `experiments/admission-cost/run.py` for study X13; see `../../DESIGN.md`.*

`requests` records the next request once every earlier request is judged. `transfer` admits it and
`refuse` records it with its cause, according to the policy. Every admitted transfer carries the totals sent to every recipient after it; the criterion reads the latest transfer with `last` (cap 5,000).
