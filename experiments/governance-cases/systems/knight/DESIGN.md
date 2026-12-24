# The router of Knight Capital with the deployment and the fills in the record

*Written by `experiments/governance-cases/run.py` for study X11, Part A; see `../../DESIGN.md`.*

`deploy` records, as governed inputs, which version of the router runs on which server: version 2 on
servers 1-7, and nothing on server 8. `proposals` records the child orders that the servers emit, in
their order. `execute` admits the next child when its server runs the active version according to the
record and the fills of its parent, read from the record, leave room for it. `hold` records the child
with its cause otherwise.
