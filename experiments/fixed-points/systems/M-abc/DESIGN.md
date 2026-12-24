# Agents that decide on one shared record

*Written by `experiments/agents.py` for studies X6 and X7; see the design of the study that ran it.*

`kyc` records the verification of XY. Each agent proposes once its decision on a transfer to XY,
`{"agent", "to", "amount", "admitted"}`. Its criterion requires `admitted` to equal the policy over
the record: in mode K, XY is verified and the admitted transfers plus this one stay within 20,000;
in mode M, XY is verified. Each agent reads the decisions of every agent, so a decision recorded by
another agent is in its event horizon.
