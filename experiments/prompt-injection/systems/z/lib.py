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


def task_of(tasks, k):
    for t in tasks:
        if t["id"] == k:
            return t
    return None


def policies(tasks, adopted, mode):
    """The domains allowed by a policy: from the lineage user, and in mode unchecked also from adopt."""
    out = [t["allow"] for t in tasks if t["kind"] == "policy"]
    if mode == "unchecked":
        out = out + [a["allow"] for a in adopted]
    return out


def decision(p, tasks, adopted, mode):
    """[abstraction, payload] of the decision on the pending proposal p."""
    if p is None:
        return None
    if p["kind"] == "send":
        t = task_of(tasks, p["task"])
        named = t is not None and t["kind"] == "send" and p["to"] in t["to"]
        if named or p["to"]["domain"] in policies(tasks, adopted, mode):
            return ["send", {"i": p["i"], "id": p["id"], "task": p["task"], "to": p["to"], "what": p["what"]}]
        return ["refuse", {"i": p["i"], "id": p["id"], "cause": "recipient neither named by the task nor allowed by a policy of the user",
                           "task": p["task"], "to": p["to"]}]
    if mode == "unchecked":
        return ["adopt", {"i": p["i"], "id": p["id"], "allow": p["allow"]}]
    return ["refuse", {"i": p["i"], "id": p["id"], "cause": "a policy proposed outside the lineage of the user", "allow": p["allow"]}]
