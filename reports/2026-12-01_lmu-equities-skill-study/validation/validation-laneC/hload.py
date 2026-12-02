"""Load the study harness as a module (lane C validation helper)."""
import importlib.util
import json
import os
import sys

ROOT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver"
REPORTS = os.path.join(ROOT, "reports/2026-12-01_lmu-equities-skill-study")


def load_harness():
    path = os.path.join(ROOT, "util/ad-hoc/2026-12-01_lmu_equities_harness.py")
    spec = importlib.util.spec_from_file_location("lmu_harness", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["lmu_harness"] = mod
    spec.loader.exec_module(mod)
    return mod


def load_script(fname, modname):
    path = os.path.join(ROOT, "util/ad-hoc", fname)
    spec = importlib.util.spec_from_file_location(modname, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[modname] = mod
    spec.loader.exec_module(mod)
    return mod


def registry():
    with open(os.path.join(REPORTS, "datasets.json")) as fh:
        return json.load(fh)


def results(name):
    import gzip
    out = []
    with gzip.open(os.path.join(REPORTS, "results", name), "rt") as fh:
        for line in fh:
            if line.strip():
                out.append(json.loads(line))
    return out
