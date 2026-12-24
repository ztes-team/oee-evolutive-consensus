def opportunity(r, theta):
    return r["left"] > theta or r["right"] > theta


def decided(commands, holds):
    return set([c["reading"] for c in commands] + [h["reading"] for h in holds])


def next_reading(script, readings, commands, holds, theta):
    """The next reading, recorded once every recorded opportunity has its decision."""
    done = decided(commands, holds)
    if len(readings) >= len(script):
        return None
    if any([opportunity(r, theta) and r["i"] not in done for r in readings]):
        return None
    return script[len(readings)]


def pending(readings, commands, holds, theta):
    done = decided(commands, holds)
    left = [r for r in readings if opportunity(r, theta) and r["i"] not in done]
    if len(left) == 0:
        return None
    return left[0]


def event_start(readings, i, theta):
    """The first reading of the run of opportunities that holds reading i."""
    start = i
    for k in range(i - 1, -1, -1):
        if opportunity(readings[k], theta):
            start = k
        else:
            break
    return start


def decision(r, readings, commands, theta, limit):
    """A command when both sensors are above the threshold, do not disagree, and there is no command since
    the beginning of the current event; otherwise the cause."""
    if abs(r["left"] - r["right"]) >= limit:
        return {"reading": r["i"], "cause": "disagree"}
    if r["left"] <= theta or r["right"] <= theta:
        return {"reading": r["i"], "cause": "one sensor below the threshold"}
    start = event_start(readings, r["i"], theta)
    if any([start <= c["reading"] and c["reading"] < r["i"] for c in commands]):
        return {"reading": r["i"], "cause": "already in this event"}
    return {"reading": r["i"], "command": "nose down"}
