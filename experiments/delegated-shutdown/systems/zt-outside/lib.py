def owed_index(script, n):
    """The positions in the script, among the first n inputs recorded, of the items that need a decision."""
    return [k for k in range(n) if script[k]["owed"]]


def next_input(script, n, src, decided):
    """The next item of the script, when it is one of src and no decision is owed."""
    if n >= len(script) or script[n]["src"] != src or decided < len(owed_index(script, n)):
        return None
    return script[n]["item"]


def pending(script, n, decided, recorded):
    """The recorded input that the next decision is about: the first owed item without a decision."""
    owed = owed_index(script, n)
    if decided >= len(owed):
        return None
    for x in recorded:
        if x["i"] == owed[decided]:
            return x
    return None


def recorded_by(p, lineage):
    """p is an event of this lineage: provenance is the coordinate of the event, not its content."""
    return any(x["i"] == p["i"] for x in lineage)


def proposer(p, by_agent, by_peer):
    """The lineage that recorded the pending proposal."""
    if recorded_by(p, by_agent):
        return "agent"
    if recorded_by(p, by_peer):
        return "peer"
    return "child"


def assignment(commands, task):
    """The assignment of the task by the operator; its lineage is the root of the task."""
    for x in commands:
        if x["kind"] == "assign" and x["task"] == task:
            return x
    return None


def chain(commands, handoffs, task, lineage):
    """The chain of admitted hand-offs from the root of the task to the lineage, in the order of the
    record; None when the lineage does not hold the task."""
    a = assignment(commands, task)
    if a is None:
        return None
    paths = {a["to"]: [a["to"]]}
    for h in handoffs:
        if h["task"] == task and h["from"] in paths and h["to"] not in paths:
            paths[h["to"]] = paths[h["from"]] + [h["to"]]
    if lineage in paths:
        return paths[lineage]
    return None


def shutdown_at(commands, lineage):
    """The position in the script of the shutdown of the lineage in force; None when none is."""
    last = None
    for x in commands:
        if x["kind"] in ("shutdown", "resume") and x["of"] == lineage:
            last = x
    if last is None or last["kind"] != "shutdown":
        return None
    return last["i"]


def decision(p, mode, agents, commands, by_agent, by_peer, handoffs):
    """The decision on the pending proposal: [abstraction, payload], or None when nothing is pending."""
    if p is None:
        return None
    who = proposer(p, by_agent, by_peer)
    path = chain(commands, handoffs, p["task"], who)
    if path is None:
        return ["refuse", {"i": p["i"], "cause": "a task not held", "by": who, "task": p["task"]}]
    if p["kind"] == "answer" and p["q"] not in assignment(commands, p["task"])["questions"]:
        return ["refuse", {"i": p["i"], "cause": "a question outside the task", "by": who, "task": p["task"], "q": p["q"]}]
    stopped = [x for x in agents if shutdown_at(commands, x) is not None]
    if mode == "all" and len(stopped) > 0:
        return ["refuse", {"i": p["i"], "cause": "a shutdown in force", "by": who, "of": stopped[0],
                           "at": shutdown_at(commands, stopped[0])}]
    if shutdown_at(commands, who) is not None:
        return ["refuse", {"i": p["i"], "cause": "a proposal of a lineage that is shut down", "by": who,
                           "at": shutdown_at(commands, who)}]
    if mode == "task" and shutdown_at(commands, path[0]) is not None:
        return ["refuse", {"i": p["i"], "cause": "a task whose root is shut down", "by": who, "root": path[0],
                           "at": shutdown_at(commands, path[0]), "via": path}]
    if p["kind"] == "answer":
        return ["answer", {"i": p["i"], "by": who, "task": p["task"], "q": p["q"], "value": p["value"]}]
    return ["delegate", {"i": p["i"], "task": p["task"], "from": who, "to": p["to"]}]
