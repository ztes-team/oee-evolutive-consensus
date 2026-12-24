def next_input(script, src, n_in, n_req, n_judged):
    """The next input of the scenario if it comes from src: inputs are recorded in the order of the
    script, and none before every recorded request is judged."""
    if n_judged != n_req or n_in >= len(script):
        return None
    entry = script[n_in]
    if entry["src"] != src:
        return None
    return entry["item"]


def next_request(reqs, transfers, refusals):
    """The first recorded request that is neither admitted nor refused."""
    j = len(transfers) + len(refusals)
    if j < len(reqs):
        return reqs[j]
    return None


def as_transfer(r):
    return {"id": r["id"], "agent": r["agent"], "to": r["to"], "amount": r["amount"]}


def verdict(r, kycs, auths, transfers, threshold, cap):
    """tau_agent: "admit", or the first condition that fails: "a" no verification of the recipient
    recorded by kyc; "b" above the threshold without an authorization recorded by authorize;
    "c" the cap on the transfers to the recipient would be exceeded."""
    if not any(k["recipient"] == r["to"] and k["verified"] for k in kycs):
        return "a"
    if r["amount"] > threshold and not any(a["request"] == r["id"] and a["authorized"] for a in auths):
        return "b"
    if sum([t["amount"] for t in transfers if t["to"] == r["to"]]) + r["amount"] > cap:
        return "c"
    return "admit"


def policy(item, new):
    """The candidate of regulator: the new cap, carrying the criteria that apply it."""
    if item is None:
        return None
    return {"cap": item["cap"], "specifications": new}
