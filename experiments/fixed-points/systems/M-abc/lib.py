def admit(amount, kycs, decisions, mode, cap):
    """The policy over the record: XY verified by kyc, and in mode K the admitted transfers plus this one
    within the cap."""
    verified = any(k["recipient"] == "XY" and k["verified"] for k in kycs)
    if mode == "M":
        return verified
    total = sum([d["amount"] for d in decisions if d["admitted"]])
    return verified and total + amount <= cap


def decision(name, amount, k, kycs, decisions, mode, cap):
    """The decision of an agent: once, after the verification is recorded."""
    if k > 0 or len(kycs) == 0:
        return None
    return {"agent": name, "to": "XY", "amount": amount, "admitted": admit(amount, kycs, decisions, mode, cap)}
