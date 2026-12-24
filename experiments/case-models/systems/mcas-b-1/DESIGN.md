# The decision of MCAS with the inputs and decisions in the record

*Written by `experiments/case-models/run.py` for study X9, Part B; see `../DESIGN.md` there.*

`reading` records the two angles of attack, in tenths of a degree, each after every earlier
opportunity has its decision. An opportunity is a reading in which some sensor is above the threshold;
an event is a run of consecutive opportunities. `command` admits a nose-down command when both sensors
are above the threshold, do not disagree by 5.5 degrees or more, and the record holds no command since
the beginning of the current event. `hold` records the opportunity with its cause otherwise.
