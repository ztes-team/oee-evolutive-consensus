def since(n_work, audits):
    """The work items recorded after the last audit."""
    last = 0
    if len(audits) > 0:
        last = audits[-1]["after"]
    return n_work - last


def may_work(n_work, audits, n_rule, p, switch, limit):
    """Work goes on while fewer than p items follow the last audit; it waits for the rule after the
    switch-th audit, and stops after the limit-th."""
    n = len(audits)
    return n < limit and (n < switch or n_rule > 0) and since(n_work, audits) < p
