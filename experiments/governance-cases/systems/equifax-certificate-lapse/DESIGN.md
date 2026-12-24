# The portal ACIS with the monitor's certificate as an abstraction of its own

*Written by `experiments/governance-cases/run.py` for study X11, as an example added after the run
(Change 2); see `../../DESIGN.md`.*

`patch` and `requests` are inputs, as in the system `equifax`. `certificate` records the life of the
monitor's certificate under a criterion of its own: the first issue, and then its expiry when no validity remains, since no renewal is provided for. A certificate is
valid for 8 monitored requests: validity is counted in positions of the record, not in time.
`monitor` records a verdict on the next request under the certificate in force. `serve` and `refuse`
decide a request only after its verdict, under the criterion of the portal in force.
