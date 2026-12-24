"""Shared paths of the tests, and the record of a copied system, computed once per session."""
import copy
import os
import sys
from functools import lru_cache
from pathlib import Path

import pytest

from ztes.substrate.store import MemoryStore, read
from ztes.system.authoring import read_directory
from ztes.system.system import System

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
# the systems run by `python -m ztes run`, by their path under examples/
SYSTEMS = ["sqrt2", "payment", "agent", "aco", "aco-draw", "dedekind-cut",
           "computability/halting/finish-unreachable", "ksat/php43", "ksat/random20",
           "passage/direct", "passage/snapshot", "passage/rhythm"]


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


@pytest.fixture
def stand_in_llm():
    """The stand-in language model of examples/llm-tour (answers written by hand, so every run is the
    same): LLM_BASE_URL points to it for the test, with no key and no network."""
    sys.path.insert(0, str(EXAMPLES / "llm-tour"))
    from stand_in import StandIn
    saved = {k: os.environ.get(k) for k in ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY")}
    with StandIn() as s:
        os.environ.update(LLM_BASE_URL=s.url, LLM_MODEL="stand-in")
        os.environ.pop("LLM_API_KEY", None)
        yield s
    for k, v in saved.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
