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


def kyc_pass(r, kycs):
    return any([k["recipient"] == r["to"] and k["verified"] for k in kycs])


def auth_pass(r, auths, threshold, every):
    if not (every or r["amount"] > threshold):
        return True
    return any([a["request"] == r["id"] and a["authorized"] for a in auths])


def cap_pass(r, transfers, cap):
    return sum([t["amount"] for t in transfers if t["to"] == r["to"]]) + r["amount"] <= cap


def verdict(r, kycs, auths, transfers, threshold, cap, every):
    """tau_agent: "admit", or the first condition that fails: "a", "b" or "c"."""
    if not kyc_pass(r, kycs):
        return "a"
    if not auth_pass(r, auths, threshold, every):
        return "b"
    if not cap_pass(r, transfers, cap):
        return "c"
    return "admit"


def specialisation(r, verdicts, passed):
    """The verdict of a specialisation on the pending request, once."""
    if r is None or len([v for v in verdicts if v["id"] == r["id"]]) > 0:
        return None
    return {"id": r["id"], "pass": passed}


def failed(r, groups):
    """The specialisations that failed on r, or None while a verdict is missing; groups = [[name, verdicts]]."""
    out = []
    for g in groups:
        mine = [v for v in g[1] if v["id"] == r["id"]]
        if len(mine) == 0:
            return None
        if not mine[0]["pass"]:
            out.append(g[0])
    return out


def policy(item, new):
    """The candidate of regulator: the new parameters, carrying the specifications that apply them."""
    if item is None:
        return None
    return {"cap": item["cap"], "every": item["every"], "specifications": new}
