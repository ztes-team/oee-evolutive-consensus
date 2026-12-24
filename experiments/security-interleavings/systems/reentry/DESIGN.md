# Withdrawals with the payment in the record

*Written by `experiments/security-interleavings/run.py` for study X6, Part B; see `../DESIGN.md` there.*

`calls` records the calls of `withdraw`, each after the previous one has been judged. `pay` admits a
payment when the credit computed from the record (the initial credit minus the payments) covers the
amount. `refuse` records a refusal with the cause `credit` when it does not. A call that the
callback makes is the next candidate, judged on the record that already holds the payment.
