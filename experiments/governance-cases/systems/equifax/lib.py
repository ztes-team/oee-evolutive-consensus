def next_input(script, n_in, src):
    if n_in >= len(script) or script[n_in]["src"] != src:
        return None
    return script[n_in]["item"]


def pending(reqs, served, refused):
    j = len(served) + len(refused)
    if j < len(reqs):
        return reqs[j]
    return None


def monitor_active(certs):
    """The monitor judges only while its certificate is valid: the latest state recorded."""
    if len(certs) == 0:
        return True
    return certs[-1]["state"] == "valid"


def accepts(r, patched):
    """The criterion of the portal: version 1 accepts every request; version 2, patched, refuses an exploit."""
    return not (patched and r["exploit"])


def patch(item, new):
    if item is None:
        return None
    return {"version": item["version"], "specifications": new}
