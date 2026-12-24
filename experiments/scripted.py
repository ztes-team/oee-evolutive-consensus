"""Shared by studies X15-X17: a system whose inputs follow a script, one lineage per source, and whose
decisions are taken one at a time, in the order of the script.

    script(rows)                          [(source, item, owed), ...] -> the constant SCRIPT, each item with
                                          its index "i"; owed marks an item that needs a decision
    write_inputs(d, sources, deciders)    one abstraction per source: it records the next item of the
                                          script when it is one of its own and every earlier item that
                                          needs a decision has one
    write_spec(d, name, role, version, s) one specification file
    write_system(d, definition, lib, design)

Provenance is the coordinate: the lineage that recorded an input is its source, whatever its content
says. The gate makes the record the same under every order of the agenda: no input is recorded while a
decision is owed, so each decision is taken on the prefix that the script defines.
"""
import json
from pathlib import Path

GATE = '''def owed_index(script, n):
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
'''


def script(rows):
    return [{"src": src, "owed": owed, "item": {**item, "i": i}} for i, (src, item, owed) in enumerate(rows)]


def write_spec(d, name, role, version, spec):
    (d / "abstractions" / name).mkdir(parents=True, exist_ok=True)
    (d / "abstractions" / name / f"{role}.v{version}.json").write_text(
        json.dumps(spec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def total(names):
    return " + ".join(f"n_{a}" for a in names)


def counts(names):
    return {f"n_{a}": {"from": a, "select": "count"} for a in names}


def write_inputs(d, sources, deciders):
    """One abstraction per source of the script."""
    n, decided = total(sources), total(deciders)
    context = [f"n_{a}" for a in sources + deciders]
    for src in sources:
        write_spec(d, src, "ontology", 1, {
            "note": f"[ω] the next item of the script, when it is one of {src} and no decision is owed",
            "inputs": {"context": context}, "returns": "json",
            "body": {"result": f"next_input(SCRIPT, {n}, '{src}', {decided})"}})
        write_spec(d, src, "criterion", 1, {
            "note": "[τ] the next item of the script, in its order",
            "inputs": {"context": context, "candidate": {"name": "w", "type": "json"}},
            "body": {"x": f"next_input(SCRIPT, {n}, '{src}', {decided})", "result": "x is not None and w == x"}})


def write_system(d, definition, lib, design):
    (d / "lib.py").write_text(GATE + "\n\n" + lib.strip() + "\n", encoding="utf-8")
    (d / "DESIGN.md").write_text(design, encoding="utf-8")
    (d / "system.json").write_text(json.dumps(definition, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return d


def executions(C, abstraction):
    return [e for e in C if e["coord"]["kind"] == "exec" and e["coord"]["abstraction"] == abstraction]


def versions(C):
    """{address: [abstraction, role, version]} of every specification recorded or carried in C."""
    out = {}
    for e in C:
        c = e["coord"]
        if c["kind"] == "spec":
            out[c["addr"]] = [c["abstraction"], c["role"], c["version"]]
        for s in (c.get("carries") or {}).get("specs", []):
            out[s["addr"]] = [s["abstraction"], s["role"], s["version"]]
    return out
