def next_call(script, n_calls, n_judged):
    """The next call, recorded only after every recorded call is judged."""
    if n_calls != n_judged or n_calls >= len(script):
        return None
    return script[n_calls]


def pending(calls, payments, refusals):
    j = len(payments) + len(refusals)
    if j < len(calls):
        return calls[j]
    return None


def credit(payments, initial):
    return initial - sum([p["amount"] for p in payments])
