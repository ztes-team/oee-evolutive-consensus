def next_input(script, n_in):
    if n_in >= len(script):
        return None
    return script[n_in]


def pending(proposals, executed, held):
    j = len(executed) + len(held)
    if j < len(proposals):
        return proposals[j]
    return None


def deployed(deploys, server):
    """The version that the record says runs on a server; 0 if none is recorded."""
    out = 0
    for d in deploys:
        if d["server"] == server:
            out = d["version"]
    return out


def decide(c, deploys, executed, active, quantity):
    """None to execute the child; otherwise the cause of the hold, with what the record says."""
    v = deployed(deploys, c["server"])
    if v != active:
        return {"cause": "stale version", "server": c["server"], "version": c["version"], "active": active}
    if c["version"] != v:
        return {"cause": "version differs from the deployment", "server": c["server"], "version": c["version"], "active": active}
    filled = sum([e["shares"] for e in executed if e["parent"] == c["parent"]])
    if filled + c["shares"] > quantity:
        return {"cause": "parent filled", "server": c["server"], "version": c["version"], "active": active}
    return None
