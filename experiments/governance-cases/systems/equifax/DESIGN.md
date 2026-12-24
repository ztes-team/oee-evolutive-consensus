# The portal ACIS with the patch and the monitor in the record

*Written by `experiments/governance-cases/run.py` for study X11, Part B; see `../../DESIGN.md`.*

The inputs are recorded in the order of the script: `cert` (the state of the monitor's certificate),
`patch` (the governed change: it carries version 2 of the criteria of `serve` and `refuse`, with the
patch) and `requests`. `serve` admits the next request when the monitor is active according to the
record and the criterion in force accepts it. `refuse` records a request that the criterion in force
does not accept, with its cause. While the certificate has expired, neither is admitted: the request
waits (Not Yet).
