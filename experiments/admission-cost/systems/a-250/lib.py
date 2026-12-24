def pending(last_req, n_requests, n_judged):
    if n_requests > n_judged:
        return last_req
    return None


def next_request(script, n_requests, n_judged):
    """The next request, recorded only after every recorded request is judged."""
    if n_requests != n_judged or n_requests >= len(script):
        return None
    return script[n_requests]


def full(r, transfers, cap):
    """A: the cap over the full history, summed here."""
    return sum([t["amount"] for t in transfers if t["to"] == r["to"]]) + r["amount"] <= cap


def totals_of(last_t):
    """B: the totals sent to every recipient, carried by the latest transfer."""
    if last_t is None:
        return {}
    return last_t["totals"]


def carried(r, last_t):
    """B: the total sent to the recipient after this transfer."""
    totals = totals_of(last_t)
    if r["to"] in totals:
        return totals[r["to"]] + r["amount"]
    return r["amount"]


def with_total(last_t, to, sent):
    out = {}
    totals = totals_of(last_t)
    for k in totals:
        out[k] = totals[k]
    out[to] = sent
    return out


def windowed(r, recent, per_window):
    """C: at most per_window of the recent transfers go to the same recipient."""
    return len([t for t in recent if t["to"] == r["to"]]) + 1 <= per_window
