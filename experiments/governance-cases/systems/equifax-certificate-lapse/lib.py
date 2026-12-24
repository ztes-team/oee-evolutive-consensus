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


def current(certs):
    """The latest certificate event, or None."""
    if len(certs) == 0:
        return None
    return certs[-1]


def used(verdicts, serial):
    return len([v for v in verdicts if v["serial"] == serial])


def certificate_event(certs, verdicts, renew, valid_for, renew_at):
    """The next event of the certificate: the first issue; a renewal when at most renew_at requests of its
    validity remain; without renewal, the expiry when none remains."""
    c = current(certs)
    if c is None:
        return {"serial": 1, "state": "valid", "valid_for": valid_for}
    if c["state"] != "valid":
        return None
    left = c["valid_for"] - used(verdicts, c["serial"])
    if renew and left <= renew_at:
        return {"serial": c["serial"] + 1, "state": "valid", "valid_for": valid_for}
    if not renew and left <= 0:
        return {"serial": c["serial"], "state": "expired", "valid_for": c["valid_for"]}
    return None


def monitor_verdict(r, certs, verdicts):
    """The verdict of the monitor on the pending request, once, under a certificate that is valid."""
    c = current(certs)
    if r is None or c is None or c["state"] != "valid" or used(verdicts, c["serial"]) >= c["valid_for"]:
        return None
    if len([v for v in verdicts if v["request"] == r["id"]]) > 0:
        return None
    return {"request": r["id"], "exploit": r["exploit"], "serial": c["serial"]}


def seen(r, verdicts):
    return len([v for v in verdicts if v["request"] == r["id"]]) > 0
