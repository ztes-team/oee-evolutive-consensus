# EC: the policy as three τ-specialisations over the record

*Written by `experiments/verifier-taxonomy/run.py` for study X10; see `../../DESIGN.md`.*

The inputs are recorded as in AX. Each specialisation records its verdict on the next request:
`v_kyc` (a verification by `kyc`), `v_auth` (an authorization by `authorize` where one is needed) and
`v_cap` (the cap on the transfers to the recipient). `transfer` admits the request when every verdict
passes. `refuse` is the compensatory event: it records the request with the specialisations that
failed. The event of `regulator` carries version 2 of the specialisations that the change concerns.

*This is EC−: the specialisation `v_cap` is missing, a gap in the specification of τ.*
