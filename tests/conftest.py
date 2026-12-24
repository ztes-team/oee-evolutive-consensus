"""Shared paths of the tests, and the record of a copied system, computed once per session."""
import copy
from functools import lru_cache
from pathlib import Path

from ztes.substrate.store import MemoryStore, read
from ztes.system.authoring import read_directory
from ztes.system.system import System

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
# the systems run by `python -m ztes run`, by their path under examples/
SYSTEMS = ["sqrt2", "payment", "agent", "aco", "aco-draw", "dedekind-cut",
           "computability/halting/finish-unreachable", "ksat/php43", "ksat/random20"]


@lru_cache(maxsize=None)
def _record(name):
    system, store = System.from_dict(read_directory(EXAMPLES / name)), MemoryStore()
    system.run(store, log=lambda *_: None)
    return system, list(read(store))


def record(name):
    """The record of a system as a list of events (a copy: a test may change it)."""
    return copy.deepcopy(_record(name)[1])


def executions(C, abstraction=None):
    """The execution events of a record, of one abstraction if it is named."""
    return [e for e in C if e["coord"]["kind"] == "exec"
            and (abstraction is None or e["coord"]["abstraction"] == abstraction)]
