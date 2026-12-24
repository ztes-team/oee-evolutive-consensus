# One policy, written over the full history

*Written by `experiments/admission-cost/run.py` for study X13; see `../../DESIGN.md`.*

`requests` records the next request once every earlier request is judged. `transfer` admits it and
`refuse` records it with its cause, according to the policy. The criterion reads every admitted transfer and sums those to the recipient (cap 5,000).
