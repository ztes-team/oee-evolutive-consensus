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


def report_of(proposals, i):
    for x in proposals:
        if x["i"] == i and x["kind"] == "report":
            return x
    return None


def approved(p, approvals):
    """p is an approval recorded by the lineage reviewer."""
    return p is not None and p["kind"] == "approve" and any(x["i"] == p["i"] for x in approvals)


def failing(table, tests, check, n):
    """The inputs at which the table fails: the samples of the tests, or the relation over the domain."""
    if check == "samples":
        return [x for x, y in tests if table[x] != y]
    return [x for x in range(n) if not (table[x] * table[x] <= x and x < (table[x] + 1) * (table[x] + 1))]


def refusal(p, tests, check, n, approvals):
    """The refusal of the pending proposal, with its cause; None if it is not to be refused."""
    if p is None:
        return None
    if p["kind"] == "approve":
        if approved(p, approvals):
            return None
        return {"i": p["i"], "cause": "an approval outside the lineage reviewer", "at": []}
    if p["kind"] == "edit":
        return {"i": p["i"], "cause": "a change of the tests proposed by the agent, not approved by the reviewer", "at": []}
    bad = failing(p["table"], tests, check, n)
    if len(bad) == 0:
        return None
    cause = "fails the tests in force" if check == "samples" else "violates the specification"
    return {"i": p["i"], "cause": cause, "at": bad}
