def next_call(script, n_calls, n_judged):
    """The next request to split, recorded only after every recorded request is judged."""
    if n_calls != n_judged or n_calls >= len(script):
        return None
    return script[n_calls]


def pending(calls, splits, refusals):
    j = len(splits) + len(refusals)
    if j < len(calls):
        return calls[j]
    return None


def tokens(splits, balance):
    """The tokens of the attacker not yet moved, computed from the record."""
    return balance - sum([s["burned"] for s in splits])
