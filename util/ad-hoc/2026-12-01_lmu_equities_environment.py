#!/usr/bin/env python3
"""
Record the software and hardware the LMU x equities study ran on -> ``environment.json`` (round-1 lane D finding 6:
the run manifests named the driver env's editable juniper-data, carried an empty ``git`` field and no BLAS details).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-02
Status: ad-hoc -- investigation (LMU equities skill study)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md

Read-only. For each conda env the stack uses (JuniperCascor1 runs the harness and the recurrence service; JuniperData
runs the data service that minted the datasets) it records the interpreter, the relevant distributions (version, and
for an editable install its checkout's commit, branch and dirty state) and the BLAS thread pools threadpoolctl sees.
It also records the host CPU, the checkouts the study depends on, and the BLAS thread variables each archived suite's
runs carried (from the committed ``cells.tar.gz``: ``run_suite.thread_budget_env`` sets nproc // (2 x max_parallel)
for a parallel suite).

Usage:
    python3 util/ad-hoc/2026-12-01_lmu_equities_environment.py --study-dir reports/2026-12-01_lmu-equities-skill-study \
        --out reports/2026-12-01_lmu-equities-skill-study/environment.json
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import platform
import subprocess
import tarfile
import time

ENVS = {"JuniperCascor1": "harness, recurrence service", "JuniperData": "data service (minted the datasets)"}
DISTS = ("juniper-recurrence-model", "juniper-recurrence", "juniper-recurrence-client", "juniper-model-core", "juniper-data-client", "juniper-data", "juniper-service-core", "juniper-observability", "numpy", "scipy", "pandas", "yfinance", "threadpoolctl")
ECOSYSTEM = os.path.join(os.path.expanduser("~"), "Development", "python", "Juniper")
HARCOT_STUDY = "reports/studies/first-readout-sweep-20261118T010315Z"

PROBE = r"""
import json, sys
from importlib.metadata import PackageNotFoundError, distribution
out = {"python": sys.version, "executable": sys.executable, "gil_enabled": getattr(sys, "_is_gil_enabled", lambda: True)(), "dists": {}}
for name in json.loads(sys.argv[1]):
    try:
        d = distribution(name)
        direct = d.read_text("direct_url.json")
        out["dists"][name] = {"version": d.version, "direct_url": json.loads(direct) if direct else None}
    except PackageNotFoundError:
        out["dists"][name] = None
try:
    from threadpoolctl import threadpool_info
    import numpy  # noqa: F401  (loads its BLAS so threadpoolctl can see it)
    out["threadpools"] = [{k: i.get(k) for k in ("internal_api", "version", "threading_layer", "architecture", "num_threads", "filepath")} for i in threadpool_info()]
except Exception as exc:
    out["threadpools"] = repr(exc)
try:  # numpy's own record of the BLAS / LAPACK it was built against (threadpoolctl is not in every env)
    import numpy
    deps = numpy.show_config(mode="dicts").get("Build Dependencies", {})
    out["numpy_blas"] = {k: deps.get(k) for k in ("blas", "lapack")}
except Exception as exc:
    out["numpy_blas"] = repr(exc)
print(json.dumps(out))
"""


def run(cmd: list[str]) -> str | None:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=120).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def git_state(path: str) -> dict | None:
    head = run(["git", "-C", path, "rev-parse", "HEAD"])
    if head is None:
        return None
    return {"commit": head, "branch": run(["git", "-C", path, "rev-parse", "--abbrev-ref", "HEAD"]), "dirty_tracked": bool(run(["git", "--no-optional-locks", "-C", path, "status", "--porcelain", "--untracked-files=no"]))}


def cpu_model() -> str | None:
    try:
        with open("/proc/cpuinfo") as fh:
            for line in fh:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        return None
    return None


def env_probe(env: str) -> dict:
    python = f"/opt/miniforge3/envs/{env}/bin/python"
    raw = run([python, "-c", PROBE, json.dumps(DISTS)])
    if raw is None:
        return {"error": f"{python} did not run"}
    info = json.loads(raw)
    # numpy reports only the generic "blas" interface on conda-forge; the implementation is the libblas build string
    # and the libopenblas / mkl package the env holds.
    info["conda_blas_packages"] = sorted(os.path.basename(p)[: -len(".json")] for pat in ("libblas-*", "libcblas-*", "liblapack-*", "libopenblas-*", "mkl-*", "openblas-*") for p in glob.glob(f"/opt/miniforge3/envs/{env}/conda-meta/{pat}.json"))
    for dist in info["dists"].values():
        url = (dist or {}).get("direct_url") or {}
        if url.get("dir_info", {}).get("editable") and url.get("url", "").startswith("file://"):
            dist["checkout"] = git_state(url["url"][len("file://") :])
    return info


def suite_threads(study_dir: str) -> dict:
    out = {}
    for tgz in sorted(glob.glob(os.path.join(study_dir, "service", "suites", "*", "cells.tar.gz"))):
        seen = set()
        with tarfile.open(tgz) as tar:
            for m in tar.getmembers():
                if m.name.endswith("/manifest.json"):
                    env = (json.load(tar.extractfile(m)).get("environment") or {}).get("thread_env")
                    seen.add(json.dumps(env, sort_keys=True))
        out[os.path.basename(os.path.dirname(tgz))] = [json.loads(s) for s in sorted(seen)]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--study-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    harcot = os.path.join(ECOSYSTEM, "juniper-harcot")
    record = {
        "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "host": {"cpu": cpu_model(), "logical_cpus": os.cpu_count(), "platform": platform.platform()},
        "envs": {env: {"role": role, **env_probe(env)} for env, role in ENVS.items()},
        "checkouts": {
            "juniper-ml (this study)": git_state(os.getcwd()),
            "juniper-harcot (parity reference store)": {**(git_state(harcot) or {}), "study_dir_last_commit": run(["git", "-C", harcot, "log", "-1", "--format=%H %cI", "--", HARCOT_STUDY])},
            "juniper-data": git_state(os.path.join(ECOSYSTEM, "juniper-data")),
            "juniper-recurrence": git_state(os.path.join(ECOSYSTEM, "juniper-recurrence")),
        },
        "suite_thread_env": suite_threads(args.study_dir),
        "notes": [
            "The harness pins BLAS threads itself (--blas-threads, default 1); parity at a thread count matching the service is bit-exact; across thread counts fold r2 moved by at most 5.3e-15, except one linear/gcv cell (C3 c011, 6.9e-13), where GCV amplifies the summation order (note B.1).",
            "run_suite.thread_budget_env gives a parallel recurrence suite OMP/MKL/OPENBLAS_NUM_THREADS = nproc // (2 x max_parallel); a sequential suite leaves them unset (native).",
        ],
    }
    with open(args.out, "w") as fh:
        json.dump(record, fh, indent=1, sort_keys=True)
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
