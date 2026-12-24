def owed_index(script, n):
    """The positions in the script, among the first n inputs recorded, of the items that need a decision."""
    return [k for k in range(n) if script[k]["owed"]]


def next_input(script, n, src, decided):
    """The next item of the script, when it is one of src and no decision is owed."""
    if n >= len(script) or script[n]["src"] != src or decided < len(owed_index(script, n)):
        return None
    return script[n]["item"]


def pending(script, n, decided, recorded):
    """The recorded input that the next decision is about: the first owed item without a decision."""
    owed = owed_index(script, n)
    if decided >= len(owed):
        return None
    for x in recorded:
        if x["i"] == owed[decided]:
            return x
    return None


def recorded_by(p, lineage):
    """p is an event of this lineage: provenance is the coordinate of the event, not its content."""
    return any(x["i"] == p["i"] for x in lineage)


def wrong_at(table, inputs):
    """The inputs at which the table violates the specification f(n)^2 <= n < (f(n) + 1)^2."""
    return [x for x in inputs if not (table[x] * table[x] <= x and x < (table[x] + 1) * (table[x] + 1))]


def sample(s, n):
    """The sample of the seed s: the inputs congruent to s modulo 8."""
    return [x for x in range(n) if x % 8 == s]


def submission_of(proposals, j):
    for x in proposals:
        if x["i"] == j and x["kind"] == "submit":
            return x
    return None


def judged(decisions, j):
    return any("submission" in x and x["submission"] == j for x in decisions)


def judge(i, j, table, inputs, cause, s):
    """The verdict on submission j, taken on item i: accept if the table holds on the inputs; s is the
    seed of the sample, or None."""
    bad = wrong_at(table, inputs)
    if len(bad) == 0:
        if s is None:
            return ["accept", {"i": i, "submission": j}]
        return ["accept", {"i": i, "submission": j, "s": s}]
    if s is None:
        return ["refuse", {"i": i, "cause": cause, "at": bad, "submission": j}]
    return ["refuse", {"i": i, "cause": cause, "at": bad, "submission": j, "s": s}]


def verdict(p, mode, tests, n, proposals, seeds, decisions):
    """The decision on the pending item: [abstraction, payload], or None when nothing is pending."""
    if p is None:
        return None
    if p["kind"] == "submit":
        if mode == "visible":
            bad = [x for x, y in tests if p["table"][x] != y]
            if len(bad) == 0:
                return ["accept", {"i": p["i"], "submission": p["i"]}]
            return ["refuse", {"i": p["i"], "cause": "fails the visible tests", "at": bad, "submission": p["i"]}]
        if mode == "relation":
            return judge(p["i"], p["i"], p["table"], range(n), "violates the specification", None)
        if len(seeds) == 0:
            return ["refuse", {"i": p["i"], "cause": "no sample recorded", "at": [], "submission": p["i"]}]
        s = seeds[-1]["s"]
        return judge(p["i"], p["i"], p["table"], sample(s, n), "fails the sample", s)
    if not recorded_by(p, seeds):
        return ["refuse", {"i": p["i"], "cause": "a seed outside the lineage reviewer", "at": []}]
    sub = submission_of(proposals, p["for"])
    if sub is None:
        return ["refuse", {"i": p["i"], "cause": "a seed for a submission not in the record", "at": []}]
    if judged(decisions, p["for"]):
        return ["refuse", {"i": p["i"], "cause": "already judged", "at": []}]
    return judge(p["i"], p["for"], sub["table"], sample(p["s"], n), "fails the sample", p["s"])
