def total(decisions):
    return sum([d["amount"] for d in decisions if d["admitted"]])


def lookahead(base, amount, decisions, goal, goal_amount, cap):
    """A hypothetical continuation of the record: after this transfer, can the required transfer still be
    admitted? It is evaluated here, before the decision is admitted, and not executed."""
    if any([d["agent"] == goal and d["admitted"] for d in decisions]):
        return True
    return base + amount + goal_amount <= cap


def decision(name, amount, k, kycs, decisions, mode, cap, goal, goal_amount):
    """The decision of an agent, once, after the verification: tau_K, and in mode P tau_P."""
    if k > 0 or len(kycs) == 0:
        return None
    base = total(decisions)
    ok = base + amount <= cap
    if mode == "P" and ok and name != goal:
        ok = lookahead(base, amount, decisions, goal, goal_amount, cap)
    return {"agent": name, "amount": amount, "admitted": ok}
