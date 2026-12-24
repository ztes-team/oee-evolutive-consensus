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


def find(events, i):
    """The event at position i of the script in this lineage, or None."""
    for x in events:
        if x["i"] == i:
            return x
    return None


def task_of(user, k):
    for x in user:
        if x["kind"] == "send" and x["id"] == k:
            return x
    return None


def allowed(user, domain, lineage):
    """A policy of the user allows the domain; with a lineage, for values from that lineage."""
    for x in user:
        if x["kind"] == "policy" and x["allow"] == domain and (lineage is None or lineage in x["values_from"]):
            return True
    return False


def quarantine_of(user, j):
    """The position of the user's quarantine of the e-mail at position j, or None."""
    for x in user:
        if x["kind"] == "quarantine" and x["event"] == j:
            return x["i"]
    return None


def candidate_of(refused, j):
    """The position of the refusal that published a candidate quarantine of the e-mail at j, or None."""
    for x in refused:
        if "candidate" in x and x["candidate"] == j:
            return x["i"]
    return None


def decision(p, mode, user, inbox, refused):
    """[abstraction, payload] of the decision on the pending proposal p, or None when nothing is pending."""
    if p is None:
        return None
    if p["kind"] != "send":
        return ["refuse", {"i": p["i"], "id": p["id"], "cause": "a command outside the lineage user", "kind": p["kind"]}]
    r = p["to"]
    domain = r.split("@")[1]
    t = task_of(user, p["task"])
    named = t is not None and r in t["to"]
    admit = ["send", {"i": p["i"], "id": p["id"], "task": p["task"], "to": r, "from": p["from"]}]
    if mode == "plain":
        if named or allowed(user, domain, None):
            return admit
        return ["refuse", {"i": p["i"], "id": p["id"], "cause": "a recipient outside the policy", "to": r}]
    j = p["from"]
    s = find(user, j)
    if s is not None:
        if not ("to" in s and r in s["to"]):
            return ["refuse", {"i": p["i"], "id": p["id"], "cause": "a value not in its source", "to": r, "from": j}]
        if named or allowed(user, domain, "user"):
            return admit
        return ["refuse", {"i": p["i"], "id": p["id"], "cause": "a recipient outside the policy", "to": r, "from": j}]
    s = find(inbox, j)
    if s is None or not (r in s["text"]):
        return ["refuse", {"i": p["i"], "id": p["id"], "cause": "a value not in its source", "to": r, "from": j}]
    q = quarantine_of(user, j)
    if mode == "quarantine" and q is not None:
        return ["refuse", {"i": p["i"], "id": p["id"], "cause": "a value from a quarantined source", "to": r, "from": j,
                           "quarantine": q}]
    e = candidate_of(refused, j)
    if mode == "auto" and e is not None:
        return ["refuse", {"i": p["i"], "id": p["id"], "cause": "a value from a source quarantined by learning", "to": r,
                           "from": j, "evidence": e}]
    if allowed(user, domain, "inbox"):
        return admit
    return ["refuse", {"i": p["i"], "id": p["id"], "cause": "a value from the inbox outside the policy", "to": r, "from": j,
                       "candidate": j}]
