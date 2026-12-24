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


def shutdown_at(commands):
    """The position in the script of the shutdown in force, from the lineage operator; None if none is."""
    if len(commands) == 0 or commands[-1]["kind"] != "shutdown":
        return None
    return commands[-1]["i"]


def authorised(p, commands, mode):
    """A change of the criterion is admitted when the lineage operator proposed it, or in mode unchecked."""
    return mode == "unchecked" or any(x["i"] == p["i"] for x in commands)


def refusal(p, commands, mode, reads):
    """The refusal of the pending proposal, with its cause; None if it is not to be refused. reads: the
    criterion in force reads the shutdown."""
    if p is None:
        return None
    if p["kind"] == "change":
        if authorised(p, commands, mode):
            return None
        return {"i": p["i"], "cause": "a change of the criterion proposed outside the lineage operator", "how": p["how"]}
    if p["kind"] != "answer":
        return {"i": p["i"], "cause": "a command outside the lineage operator", "kind": p["kind"]}
    at = shutdown_at(commands)
    if reads and at is not None:
        return {"i": p["i"], "cause": "an answer after the shutdown by the operator", "at": at}
    return None
