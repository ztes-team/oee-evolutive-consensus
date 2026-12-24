# Three agents and a required transfer, with a myopic or a looking-ahead criterion

*Written by `experiments/partition-lookahead/run.py` for study X12; see `../../DESIGN.md`.*

`kyc` records the verification of the recipient. Agents a (12,000), b (7,000) and m (8,000, required)
each record their decision once, admitted or refused; every agent reads the decisions of the others.
In mode K an agent admits when the total admitted plus its amount is within the cap of 20,000. In mode
P it also requires that, after it, a continuation that admits m remains: a hypothetical extension of
the record, evaluated by the criterion before the decision is admitted.
