"""Load the driver of a study under a name of its own (every study has a run.py)."""
import importlib.util

from conftest import ROOT


def driver(study):
    path = ROOT / "experiments" / study / "run.py"
    spec = importlib.util.spec_from_file_location(f"driver_{study.replace('-', '_')}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
