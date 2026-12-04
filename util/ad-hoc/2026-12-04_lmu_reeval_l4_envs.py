#!/usr/bin/env python3
"""
Line L4, step 0: build, record and verify the isolated reference environments of line L4 (plan Part 9, K0 to K4).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L4 step 0: the reference environments and
        sources of plan Part 9, "Environment", on owner ruling Q1; it runs no comparison)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/briefs/L4_ENV.md; notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md
         (Part 9; Part 13, Q1); reports/2026-12-03_lmu-skill-reevaluation/l4/environments.json (the record) and the
         freeze_l4-k*.txt files beside it; util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py (the pin check)

What it does
------------
Everything it writes lies under this checkout's tmp/ (uv's managed Pythons and cache under tmp/reeval/l4/uv/, the
virtual environments tmp/reeval/venvs/l4-k1, l4-k2 and l4-k3, the fetched sources under tmp/reeval/l4/sources/, a
sandbox HOME), except the record under reports/2026-12-03_lmu-skill-reevaluation/l4/. uv runs with an environment
built from nothing: no configuration file, a sandbox HOME (no netrc, no user configuration), managed Pythons only,
downloaded from python-build-standalone's GitHub releases (uv 0.11.8's default host is a mirror outside the hosts
this line may contact), at most four concurrent downloads and installs and one build. Every ``uv pip`` call names
its interpreter, so no conda environment can be its target. The only conda interpreter used is JuniperCascor1's,
read-only (-I -B), for K4 and the pin check.

Usage (``/opt/miniforge3/envs/JuniperCascor1/bin/python -I -B``, PYTHONDONTWRITEBYTECODE=1):

    --build STEP  STEP is pythons, envs, fetch, smoke, record or all: the first build, resolved from SPEC below
    --rebuild     recreate the environments from the record (exact versions, --no-deps, group by group), re-fetch
                  any missing source, then run --verify --smoke
    --verify      check the Pythons, every installed version (two paths: uv pip freeze, importlib.metadata) and
                  every source's and freeze file's sha256 against the record; --smoke also re-runs the smoke tests
                  and compares their digests with the record's
    --uv ARGS     run uv in the isolated environment (exploration only)

The smoke tests show that each reference runs; they compare nothing (plan Part 9's comparisons C1 to C6 are a later
run). keras-lmu (K1) and the paper's code (K0) are under ABR's license: K1 is an installed comparator only, K0 is
fetched to tmp/ to be read, and nothing of either is copied into this repository.
"""

from __future__ import annotations

import argparse
import ast
import datetime
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import platform
import stat
import subprocess
import sys
import textwrap
import urllib.error
import urllib.request
import warnings
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
TMP = REPO / "tmp" / "reeval"
L4 = TMP / "l4"
UV_ROOT = L4 / "uv"
PY_INSTALL_DIR = UV_ROOT / "python"
CACHE_DIR = UV_ROOT / "cache"
BIN_DIR = UV_ROOT / "bin"
SANDBOX_HOME = L4 / "home"
RUN_TMP = L4 / "runtmp"
SOURCES = L4 / "sources"
STATE = L4 / "state"
LOGS = L4 / "logs"
VENVS = TMP / "venvs"
OUT = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l4"
RECORD = OUT / "environments.json"
SUMS = OUT / "SHA256SUMS"
PREREG = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1.md"
PREREG_SHA256 = "8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba"
PREREG_VERSION = "v1.0"
PINNED_ENV = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_pinned_env.py"
BRIEF = "tmp/reeval/briefs/L4_ENV.md"
PLAN = "notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md"
JC1_PYTHON = Path("/opt/miniforge3/envs/JuniperCascor1/bin/python")
UV = Path("/opt/miniforge3/envs/JuniperCascor1/bin/uv")
UV_VERSION = "0.11.8"
PYPI = "https://pypi.org/simple"
TORCH_CPU = "https://download.pytorch.org/whl/cpu"
PBS_MIRROR = "https://github.com/astral-sh/python-build-standalone/releases/download"
GH_API = "https://api.github.com"
GH_RAW = "https://raw.githubusercontent.com"
USER_AGENT = "ref-fetch/1.0"
SEED = 20261204

# The first build's requests. Each group installs from one index, in order; the record keeps the index of every
# package, so a rebuild installs the same versions from the same index with --no-deps.
SPEC: dict[str, dict[str, Any]] = {
    "l4-k1": {"ref": "K1", "python": "3.12.13", "groups": [{"index": PYPI, "requirements": ["keras-lmu==0.9.0", "tensorflow>=2.8,<2.20", "numpy", "scipy"]}]},
    "l4-k2": {"ref": "K2", "python": "3.12.13", "groups": [{"index": TORCH_CPU, "requirements": ["torch"]}, {"index": PYPI, "requirements": ["einops", "numpy", "scipy"]}]},
    "l4-k3": {"ref": "K3", "python": "3.8.20", "groups": [{"index": PYPI, "requirements": ["nengolib==0.5.2"]}], "may_fail": True},
}

# The sources (K0, K2): repository, the commit asked for (a prefix, resolved to the full SHA through the API) and
# the files fetched raw at it.
K0_FILES = ["lmu/lmu.py", "experiments/capacity.ipynb", "experiments/mackey-glass.ipynb"]
K2_FILES = ["src/models/hippo/hippo.py", "src/models/hippo/transition.py"]
SOURCE_SPEC: list[dict[str, Any]] = [
    {"ref": "K0", "repo": "abr/keras-lmu", "commit": "16ff3d40", "branch": "paper", "files": K0_FILES},
    {"ref": "K0", "repo": "abr/keras-lmu", "commit": "9e28b7f6", "branch_parent_of": ["fix-mackey-glass", "40df9279"], "files": K0_FILES},
    {"ref": "K2", "repo": "state-spaces/s4", "commit": "e757cef5", "files": K2_FILES},
]


class EnvError(RuntimeError):
    """A step failed in a way the record must not hide."""


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def rel(path: Path | str) -> str:
    """A path relative to the checkout when it lies inside it (the record names no home directory)."""
    resolved = Path(path).resolve()
    try:
        return str(resolved.relative_to(REPO))
    except ValueError:
        return str(path)


def check_prereg() -> dict[str, str]:
    digest = sha256_file(PREREG)
    if digest != PREREG_SHA256:
        raise SystemExit(f"{rel(PREREG)} has sha256 {digest}, not {PREREG_SHA256} ({PREREG_VERSION}): refusing")
    return {"path": rel(PREREG), "sha256": digest, "version": PREREG_VERSION}


def log_step(text: str) -> None:
    """One UTC line in the line's LOG.md (the brief's step log)."""
    with open(L4 / "LOG.md", "a", encoding="utf-8") as fh:
        fh.write(f"- {utc_now()} {text}\n")
    print(f"[{utc_now()}] {text}", flush=True)


def read_json(path: Path) -> Any:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, sort_keys=False)
        fh.write("\n")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


# --------------------------------------------------------------------------------------------------------------
# Isolated process environments
# --------------------------------------------------------------------------------------------------------------

def _base_env() -> dict[str, str]:
    env = {
        "PATH": "/usr/bin:/bin",
        "HOME": str(SANDBOX_HOME),
        "TMPDIR": str(RUN_TMP),
        "LANG": "C.UTF-8",
        "XDG_CACHE_HOME": str(SANDBOX_HOME / ".cache"),
        "XDG_CONFIG_HOME": str(SANDBOX_HOME / ".config"),
        "XDG_DATA_HOME": str(SANDBOX_HOME / ".local" / "share"),
        "XDG_BIN_HOME": str(BIN_DIR),
        "NETRC": str(SANDBOX_HOME / "no-netrc"),
    }
    for key in ("HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "http_proxy", "https_proxy", "no_proxy"):
        if key in os.environ:
            env[key] = os.environ[key]
    return env


def uv_env() -> dict[str, str]:
    env = _base_env()
    env.update({
        "UV_NO_CONFIG": "1",
        "UV_PYTHON_INSTALL_DIR": str(PY_INSTALL_DIR),
        "UV_PYTHON_BIN_DIR": str(BIN_DIR),
        "UV_PYTHON_INSTALL_BIN": "0",
        "UV_CACHE_DIR": str(CACHE_DIR),
        "UV_PYTHON_INSTALL_MIRROR": PBS_MIRROR,
        "UV_PYTHON_DOWNLOADS": "manual",
        "UV_PYTHON_PREFERENCE": "only-managed",
        "UV_CONCURRENT_DOWNLOADS": "4",
        "UV_CONCURRENT_INSTALLS": "4",
        "UV_CONCURRENT_BUILDS": "1",
        "UV_NO_PROGRESS": "1",
        "UV_HTTP_TIMEOUT": "600",
    })
    return env


def run_env(venv: Path) -> dict[str, str]:
    """For a reference's own interpreter: one thread everywhere, no GPU, every cache and config in the sandbox."""
    env = _base_env()
    env["PATH"] = f"{venv / 'bin'}:/usr/bin:/bin"
    env.update({
        "PYTHONDONTWRITEBYTECODE": "1",
        "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "NUMEXPR_NUM_THREADS": "1",
        "VECLIB_MAXIMUM_THREADS": "1",
        "TF_NUM_INTRAOP_THREADS": "1",
        "TF_NUM_INTEROP_THREADS": "1",
        "TF_CPP_MIN_LOG_LEVEL": "2",
        "TF_ENABLE_ONEDNN_OPTS": "0",
        "CUDA_VISIBLE_DEVICES": "-1",
        "KERAS_HOME": str(SANDBOX_HOME / ".keras"),
        "TORCH_HOME": str(SANDBOX_HOME / ".torch"),
        "MPLCONFIGDIR": str(SANDBOX_HOME / ".matplotlib"),
    })
    return env


RUN_ENV_RECORDED = ["PYTHONDONTWRITEBYTECODE", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "TF_NUM_INTRAOP_THREADS", "TF_NUM_INTEROP_THREADS", "TF_CPP_MIN_LOG_LEVEL", "TF_ENABLE_ONEDNN_OPTS", "CUDA_VISIBLE_DEVICES"]
UV_ENV_RECORDED = ["UV_NO_CONFIG", "UV_PYTHON_INSTALL_BIN", "UV_PYTHON_INSTALL_MIRROR", "UV_PYTHON_DOWNLOADS", "UV_PYTHON_PREFERENCE", "UV_CONCURRENT_DOWNLOADS", "UV_CONCURRENT_INSTALLS", "UV_CONCURRENT_BUILDS"]


def ensure_dirs() -> None:
    for path in (PY_INSTALL_DIR, CACHE_DIR, BIN_DIR, SANDBOX_HOME, RUN_TMP, SOURCES, STATE, LOGS, VENVS):
        path.mkdir(parents=True, exist_ok=True)


def run_uv(args: list[str], log_name: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    """Run uv in the isolated environment, cwd tmp/reeval/l4/ (no project file there); the output goes to a log."""
    proc = subprocess.run([str(UV), *args], cwd=L4, env=uv_env(), capture_output=True, text=True, check=False)
    write_text(LOGS / f"{log_name}.log", f"$ uv {' '.join(args)}\n# returncode {proc.returncode}\n--- stdout\n{proc.stdout}\n--- stderr\n{proc.stderr}")
    if check and proc.returncode != 0:
        raise EnvError(f"uv {' '.join(args[:3])} ... failed ({proc.returncode}); see {rel(LOGS / (log_name + '.log'))}")
    return proc


def run_py(python: Path, code: str, args: list[str], venv: Path, timeout: int = 1800) -> dict[str, Any]:
    """Run a snippet under a reference's interpreter (-I -B, cwd the sandbox); it prints one JSON object last."""
    proc = subprocess.run([str(python), "-I", "-B", "-c", code, *args], cwd=SANDBOX_HOME, env=run_env(venv), capture_output=True, text=True, timeout=timeout, check=False)
    lines = [line for line in proc.stdout.splitlines() if line.startswith("{")]
    result: dict[str, Any] = {"returncode": proc.returncode}
    if lines:
        result.update(json.loads(lines[-1]))
    if proc.returncode != 0 or not lines:
        result["stderr_tail"] = proc.stderr.strip().splitlines()[-12:]
    return result


# --------------------------------------------------------------------------------------------------------------
# Snippets run under each reference's own interpreter (stdlib at the top; Python 3.8 syntax at most)
# --------------------------------------------------------------------------------------------------------------

INFO_SNIPPET = textwrap.dedent('''
    import hashlib, importlib.metadata as md, json, platform, re, sys, sysconfig
    def title(data):
        for line in data.decode("utf-8", "replace").splitlines():
            if re.search("[A-Za-z]", line):
                return line.strip()[:120]
        return ""
    dists = {}
    for d in md.distributions():
        dists[d.metadata["Name"]] = d.version
    lic = {}
    for name in sys.argv[1:]:
        try:
            dist = md.distribution(name)
        except md.PackageNotFoundError:
            continue
        m = dist.metadata
        files = []
        for f in dist.files or []:
            if re.search("LICEN[CS]E|COPYING", str(f).upper()) and ".dist-info" in str(f):
                with open(f.locate(), "rb") as fh:
                    data = fh.read()
                files.append({"file": str(f), "sha256": hashlib.sha256(data).hexdigest(), "title": title(data)})
        lic[name] = {"version": m["Version"], "license": ((m.get("License") or "").strip().splitlines() or [""])[0][:120],
                     "license_expression": m.get("License-Expression"), "license_classifiers": [c for c in (m.get_all("Classifier") or []) if c.startswith("License")],
                     "license_files_count": len(files), "license_files_first3": files[:3]}
    print(json.dumps({"version": sys.version, "version_info": list(sys.version_info[:3]), "implementation": platform.python_implementation(),
                      "build": list(platform.python_build()), "compiler": platform.python_compiler(), "platform": sysconfig.get_platform(),
                      "executable": sys.executable, "prefix": sys.prefix, "base_prefix": sys.base_prefix, "distributions": dists, "licenses": lic}))
''')

# K4: the discretization references, read wherever scipy is installed (JuniperCascor1, K1, K2).
K4_SNIPPET = textwrap.dedent('''
    import hashlib, importlib.metadata as md, inspect, json
    import numpy, scipy, scipy.linalg, scipy.signal
    out = {"scipy": scipy.__version__, "scipy_dist": md.version("scipy"), "numpy": numpy.__version__, "numpy_dist": md.version("numpy")}
    for name, fn in (("cont2discrete", scipy.signal.cont2discrete), ("expm", scipy.linalg.expm)):
        src = inspect.getsourcefile(fn)
        with open(src, "rb") as fh:
            out[name] = {"qualname": fn.__module__ + "." + fn.__qualname__, "file": src, "sha256": hashlib.sha256(fh.read()).hexdigest()}
    print(json.dumps(out))
''')

# K1: an LMUCell and an LMUFeedforward at order (d) 4 and theta 4 in float64 run one seeded batch; then the A and B
# that LMUCell._gen_AB generates for d 1 to 8 at theta 4, recorded as the attributes hold them. Nothing is compared.
K1_SMOKE = textwrap.dedent('''
    import hashlib, importlib.metadata as md, json, sys
    import numpy as np
    import tensorflow as tf
    tf.config.threading.set_intra_op_parallelism_threads(1)
    tf.config.threading.set_inter_op_parallelism_threads(1)
    import keras
    import keras_lmu
    def digest(a):
        return hashlib.sha256(np.ascontiguousarray(np.asarray(a, dtype=np.float64)).tobytes()).hexdigest()
    def run(layer, x):
        y = layer(tf.constant(x)).numpy()
        return {"input_shape": list(x.shape), "output_shape": list(y.shape), "output_dtype": str(y.dtype), "finite": bool(np.isfinite(y).all()), "output_sha256": digest(y)}
    seed = int(sys.argv[1])
    x = np.random.default_rng(seed).standard_normal((2, 12, 1))
    out = {"versions": {n: md.version(n) for n in ("keras-lmu", "tensorflow", "keras", "numpy", "scipy")},
           "keras_backend": keras.backend.backend(), "floatx": keras.backend.floatx(), "tf_built_with_cuda": tf.test.is_built_with_cuda(),
           "physical_devices": [d.device_type for d in tf.config.list_physical_devices()], "seed": seed}
    cell = keras_lmu.LMUCell(memory_d=1, order=4, theta=4.0, hidden_cell=None, kernel_initializer=None, dtype="float64")
    out["lmucell"] = {"config": {"memory_d": 1, "order": 4, "theta": 4.0, "hidden_cell": None, "kernel_initializer": None, "discretizer": cell.discretizer, "dtype": "float64", "wrapper": "keras.layers.RNN(return_sequences=True)"},
                      **run(keras.layers.RNN(cell, return_sequences=True, dtype="float64"), x)}
    ff = keras_lmu.LMUFeedforward(memory_d=1, order=4, theta=4.0, hidden_cell=None, kernel_initializer=None, return_sequences=True, dtype="float64")
    out["lmufeedforward"] = {"config": {"memory_d": 1, "order": 4, "theta": 4.0, "hidden_cell": None, "kernel_initializer": None, "return_sequences": True, "conv_mode": ff.conv_mode, "truncate_ir": ff.truncate_ir, "dtype": "float64"},
                             **run(ff, x)}
    gen = {}
    for d in range(1, 9):
        c = keras_lmu.LMUCell(memory_d=1, order=d, theta=4.0, hidden_cell=None, kernel_initializer=None, dtype="float64")
        c._gen_AB()
        gen[str(d)] = {}
        for attr in ("_base_A", "_base_B", "A", "B"):
            v = getattr(c, attr).numpy()
            gen[str(d)][attr] = {"dtype": str(v.dtype), "shape": list(v.shape), "sha256": digest(v), "values": v.tolist()}
    out["gen_AB"] = {"theta": 4.0, "discretizer": "zoh", "orders": list(range(1, 9)), "by_order": gen}
    print(json.dumps(out))
''')

# K2: transition('legt', 8) and transition('lmu', 8) from the fetched hippo.py (loaded by path). Nothing is compared.
K2_SMOKE = textwrap.dedent('''
    import hashlib, importlib.metadata as md, importlib.util, json, sys
    import numpy as np
    import torch
    torch.set_num_threads(1)
    def digest(a):
        return hashlib.sha256(np.ascontiguousarray(np.asarray(a, dtype=np.float64)).tobytes()).hexdigest()
    path = sys.argv[1]
    with open(path, "rb") as fh:
        source_sha256 = hashlib.sha256(fh.read()).hexdigest()
    spec = importlib.util.spec_from_file_location("s4_hippo_e757cef5", path)
    hippo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hippo)
    out = {"versions": {n: md.version(n) for n in ("torch", "einops", "numpy", "scipy")}, "torch_threads": torch.get_num_threads(),
           "cuda_available": torch.cuda.is_available(), "hippo_sha256": source_sha256, "transition": {}}
    for measure in ("legt", "lmu"):
        A, B = hippo.transition(measure, 8)
        out["transition"][measure] = {"N": 8}
        for label, v in (("A", np.asarray(A)), ("B", np.asarray(B))):
            out["transition"][measure][label] = {"dtype": str(v.dtype), "shape": list(v.shape), "sha256": digest(v), "values": v.tolist()}
    print(json.dumps(out))
''')

# K3: nengolib's two delay realizations import (Python 3.8 syntax).
K3_SMOKE = textwrap.dedent('''
    import importlib.metadata as md, json, traceback
    out = {"versions": {}}
    for n in ("nengolib", "nengo", "numpy", "scipy"):
        try:
            out["versions"][n] = md.version(n)
        except md.PackageNotFoundError:
            out["versions"][n] = None
    try:
        from nengolib.synapses import LegendreDelay, PadeDelay
        out["import_ok"] = True
        out["imported"] = [PadeDelay.__module__ + "." + PadeDelay.__name__, LegendreDelay.__module__ + "." + LegendreDelay.__name__]
    except Exception as exc:
        out["import_ok"] = False
        out["error"] = type(exc).__name__ + ": " + str(exc)
        out["traceback_tail"] = traceback.format_exc().strip().splitlines()[-8:]
    if out["import_ok"]:
        out["constructs"] = {}
        for label, cls in (("PadeDelay", PadeDelay), ("LegendreDelay", LegendreDelay)):
            try:
                out["constructs"][label] = {"ok": True, "args": "theta=1.0, order=4", "type": type(cls(1.0, order=4)).__name__}
            except Exception as exc:
                out["constructs"][label] = {"ok": False, "args": "theta=1.0, order=4", "error": type(exc).__name__ + ": " + str(exc), "traceback_tail": traceback.format_exc().strip().splitlines()[-8:]}
    print(json.dumps(out))
''')


# --------------------------------------------------------------------------------------------------------------
# Steps
# --------------------------------------------------------------------------------------------------------------

def python_key(version: str) -> str:
    return f"cpython-{version}-linux-x86_64-gnu"


def step_pythons(spec: dict[str, dict[str, Any]]) -> dict[str, Any]:
    versions = sorted({entry["python"] for entry in spec.values()})
    keys = [python_key(v) for v in versions]
    run_uv(["python", "install", "--no-bin", *keys], "pythons_install")
    listing = run_uv(["python", "list", "--all-versions", "--only-downloads", "--show-urls"], "pythons_downloads").stdout
    found: dict[str, Any] = {}
    for key, version in zip(keys, versions):
        minor = ".".join(version.split(".")[:2])
        interp = PY_INSTALL_DIR / key / "bin" / f"python{minor}"
        if not interp.exists():
            raise EnvError(f"uv installed {key} but {rel(interp)} does not exist")
        uv_found = run_uv(["python", "find", version], f"pythons_find_{version}").stdout.strip()
        url = next((line.split()[1] for line in listing.splitlines() if line.split() and line.split()[0] == key), None)
        found[version] = {"key": key, "interpreter": rel(interp), "uv_python_find": rel(uv_found), "uv_python_find_resolved": rel(Path(uv_found).resolve()), "download_url": url}
    write_json(STATE / "pythons.json", found)
    summary = ", ".join(v + " -> " + d["interpreter"] for v, d in found.items())
    log_step(f"pythons: {summary}")
    return found


def parse_freeze(text: str) -> dict[str, str]:
    pins: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "==" in line:
            name, version = line.split("==", 1)
            pins[name.strip().lower().replace("_", "-")] = version.strip()
    return pins


def freeze(venv: Path, log_name: str) -> str:
    return run_uv(["pip", "freeze", "--python", str(venv / "bin" / "python")], log_name).stdout


def step_envs(spec: dict[str, dict[str, Any]], pythons: dict[str, Any]) -> dict[str, Any]:
    state: dict[str, Any] = read_json(STATE / "envs.json") if (STATE / "envs.json").exists() else {}
    for name, entry in spec.items():
        venv = VENVS / name
        interp = REPO / pythons[entry["python"]]["interpreter"]
        run_uv(["venv", "--clear", "--no-project", "--python", str(interp), str(venv)], f"envs_{name}_venv")
        record: dict[str, Any] = {"ref": entry["ref"], "python": entry["python"], "venv": rel(venv), "groups": [], "installed": True}
        before = parse_freeze(freeze(venv, f"envs_{name}_freeze0"))
        for i, group in enumerate(entry["groups"]):
            args = ["pip", "install", "--python", str(venv / "bin" / "python"), "--index-url", group["index"], *group.get("extra_args", []), *group["requirements"]]
            proc = run_uv(args, f"envs_{name}_group{i}", check=not entry.get("may_fail"))
            after = parse_freeze(freeze(venv, f"envs_{name}_freeze{i + 1}"))
            added = {k: v for k, v in after.items() if before.get(k) != v}
            record["groups"].append({"index": group["index"], "requirements": group["requirements"], "extra_args": group.get("extra_args", []), "returncode": proc.returncode, "packages": added, "stderr_tail": proc.stderr.strip().splitlines()[-15:] if proc.returncode else []})
            before = after
            if proc.returncode != 0:
                record["installed"] = False
                break
        record["freeze"] = freeze(venv, f"envs_{name}_freeze_final")
        check = run_uv(["pip", "check", "--python", str(venv / "bin" / "python")], f"envs_{name}_check", check=False)
        record["pip_check"] = {"returncode": check.returncode, "output": (check.stdout + check.stderr).strip().splitlines()[-10:]}
        state[name] = record
        write_json(STATE / "envs.json", state)
        log_step(f"envs: {name} installed={record['installed']} packages={len(parse_freeze(record['freeze']))} pip_check={check.returncode}")
    return state


# --------------------------------------------------------------------------------------------------------------
# Network: PyPI, the PyTorch index and GitHub's API and raw files only, with a generic User-Agent
# --------------------------------------------------------------------------------------------------------------

ALLOWED_PREFIXES = (GH_API + "/", GH_RAW + "/", "https://pypi.org/")


class _AllowedHostsRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str) -> Any:
        if not newurl.startswith(ALLOWED_PREFIXES):
            raise EnvError(f"refused a redirect outside the allowed hosts: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(_AllowedHostsRedirect)


def http_get(url: str, accept: str | None = None) -> bytes:
    if not url.startswith(ALLOWED_PREFIXES):
        raise EnvError(f"refused a host outside the allowed set: {url}")
    headers = {"User-Agent": USER_AGENT}
    if accept:
        headers["Accept"] = accept
    with OPENER.open(urllib.request.Request(url, headers=headers), timeout=180) as resp:
        return resp.read()


def gh_api(path: str) -> Any:
    return json.loads(http_get(GH_API + path, accept="application/vnd.github+json"))


def git_blob_sha1(data: bytes) -> str:
    """Git's object id of a file's bytes: an identity independent of sha256, checked against the commit's tree."""
    return hashlib.sha1(b"blob %d\x00" % len(data) + data, usedforsecurity=False).hexdigest()


def _store_readonly(dest: Path, data: bytes) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        dest.chmod(stat.S_IRUSR | stat.S_IWUSR)
    with open(dest, "wb") as fh:
        fh.write(data)
    dest.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)


def fetch_commit(item: dict[str, Any]) -> dict[str, Any]:
    repo = item["repo"]
    commit = gh_api(f"/repos/{repo}/commits/{item['commit']}")
    sha = commit["sha"]
    if not sha.startswith(item["commit"]):
        raise EnvError(f"{repo}@{item['commit']} resolved to {sha}")
    entry: dict[str, Any] = {
        "ref": item["ref"], "repo": repo, "requested": item["commit"], "sha": sha,
        "author_date": commit["commit"]["author"]["date"], "committer_date": commit["commit"]["committer"]["date"],
        "parents": [p["sha"] for p in commit["parents"]], "message_first_line": commit["commit"]["message"].splitlines()[0],
    }
    if "branch" in item:
        head = gh_api(f"/repos/{repo}/branches/{item['branch']}")["commit"]["sha"]
        entry["branch"] = {"name": item["branch"], "head": head, "head_is_requested_commit": head == sha}
    if "branch_parent_of" in item:
        name, prefix = item["branch_parent_of"]
        branch = gh_api(f"/repos/{repo}/branches/{name}")["commit"]
        parents = [p["sha"] for p in branch["parents"]]
        entry["branch_parent_of"] = {"name": name, "head": branch["sha"], "head_matches_expected_prefix": branch["sha"].startswith(prefix), "expected_head_prefix": prefix, "head_parents": parents, "requested_commit_is_head_parent": sha in parents}
    tree = gh_api(f"/repos/{repo}/git/trees/{sha}?recursive=1")
    blobs = {t["path"]: t["sha"] for t in tree["tree"] if t["type"] == "blob"}
    licenses = sorted(p for p in blobs if "/" not in p and p.upper().startswith(("LICENSE", "LICENCE", "COPYING")))
    entry["tree_truncated"] = bool(tree.get("truncated"))
    entry["files"] = []
    for path in [*item["files"], *licenses]:
        url = f"{GH_RAW}/{repo}/{sha}/{path}"
        record: dict[str, Any] = {"path": path, "url": url, "is_license": path in licenses}
        try:
            data = http_get(url)
        except urllib.error.HTTPError as exc:
            record["error"] = f"HTTP {exc.code}"
            entry["files"].append(record)
            continue
        dest = SOURCES / repo.replace("/", "_") / sha / path
        _store_readonly(dest, data)
        digest = sha256_bytes(data)
        if sha256_file(dest) != digest:
            raise EnvError(f"{rel(dest)}: the bytes on disk differ from the bytes fetched")
        blob = git_blob_sha1(data)
        record.update({"local": rel(dest), "bytes": len(data), "sha256": digest, "git_blob_sha1": blob, "tree_blob_sha1": blobs.get(path), "matches_commit_tree": blobs.get(path) == blob})
        if record["is_license"]:
            record["title"] = text_title(data)
        if path.endswith(".py"):
            record["module_imports"] = module_imports(data)
        entry["files"].append(record)
    return entry


def text_title(data: bytes) -> str:
    """The first line of a text that holds a letter (an RST title's over-line is punctuation only)."""
    return next((line.strip()[:120] for line in data.decode("utf-8", "replace").splitlines() if any(c.isalpha() for c in line)), "")


def module_imports(data: bytes) -> list[str]:
    """The modules a fetched file imports at module level, read with ast (parsed, never executed)."""
    names: list[str] = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)  # a docstring escape in the fetched text, not ours
        tree = ast.parse(data)
    for node in tree.body:
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.append(node.module)
    return names


def pypi_release(name: str, version: str) -> dict[str, Any]:
    """A release's own metadata on PyPI; for keras-lmu, also the compatibility line its changelog gives the release."""
    info = json.loads(http_get(f"https://pypi.org/pypi/{name}/{version}/json", accept="application/json"))
    meta = info["info"]
    lines = (meta.get("description") or "").splitlines()
    heading = next((i for i, line in enumerate(lines) if line.startswith(f"{version} (")), None)
    compat = next((line.strip() for line in lines[heading:heading + 4] if "Compatible with" in line), None) if heading is not None else None
    return {"url": f"https://pypi.org/pypi/{name}/{version}/json", "requires_dist": [r for r in meta.get("requires_dist") or [] if "extra ==" not in r],
            "requires_python": meta.get("requires_python"), "classifiers": [c for c in meta.get("classifiers", []) if c.startswith(("License", "Programming Language :: Python ::"))],
            "license": meta.get("license"), "changelog_compatibility_line": compat,
            "files": [{"filename": u["filename"], "sha256": u["digests"]["sha256"], "upload_time": u["upload_time_iso_8601"]} for u in info["urls"]]}


def tensorflow_releases() -> dict[str, Any]:
    """TensorFlow's releases on PyPI: those inside keras-lmu 0.9.0's stated range (2.8 to 2.19) and those above it."""
    body = json.loads(http_get("https://pypi.org/simple/tensorflow/", accept="application/vnd.pypi.simple.v1+json"))
    minor = {v: int(v.split(".")[1]) for v in body.get("versions", []) if v.startswith("2.") and v.split(".")[1].isdigit()}
    stable_219 = [v for v in minor if minor[v] == 19 and all(p.isdigit() for p in v.split("."))]
    return {"2.19.x": [v for v in minor if minor[v] == 19], "newest_stable_in_range": max(stable_219, key=lambda v: tuple(int(p) for p in v.split("."))),
            "above_range": [v for v in minor if minor[v] >= 20]}


def step_fetch() -> dict[str, Any]:
    result: dict[str, Any] = {"started_utc": utc_now(), "user_agent": USER_AGENT, "sources": []}
    result["pypi"] = {"keras-lmu 0.9.0": pypi_release("keras-lmu", "0.9.0"), "nengolib 0.5.2": pypi_release("nengolib", "0.5.2"), "nengo 2.8.0": pypi_release("nengo", "2.8.0"),
                      "tensorflow": tensorflow_releases()}
    log_step(f"fetch: PyPI keras-lmu 0.9.0 requires {result['pypi']['keras-lmu 0.9.0']['requires_dist']}; changelog: {result['pypi']['keras-lmu 0.9.0']['changelog_compatibility_line']}")
    for item in SOURCE_SPEC:
        entry = fetch_commit(item)
        result["sources"].append(entry)
        bad = [f["path"] for f in entry["files"] if not f.get("matches_commit_tree")]
        log_step(f"fetch: {entry['repo']}@{entry['sha'][:12]} files={len(entry['files'])} not-matching-tree={bad}")
    result["finished_utc"] = utc_now()
    write_json(STATE / "fetch.json", result)
    return result


# --------------------------------------------------------------------------------------------------------------
# Smoke tests, K4, the pin check
# --------------------------------------------------------------------------------------------------------------

def scrub(value: Any) -> Any:
    """Make every path inside this checkout checkout-relative and any other home path ~-relative."""
    if isinstance(value, str):
        return value.replace(str(REPO) + "/", "").replace(str(REPO), ".").replace(str(Path.home()), "~")
    if isinstance(value, list):
        return [scrub(v) for v in value]
    if isinstance(value, dict):
        return {k: scrub(v) for k, v in value.items()}
    return value


def venv_python(name: str) -> Path:
    return VENVS / name / "bin" / "python"


def hippo_path(fetch_state: dict[str, Any]) -> Path:
    for source in fetch_state["sources"]:
        for f in source["files"]:
            if source["ref"] == "K2" and f["path"].endswith("hippo/hippo.py"):
                return REPO / f["local"]
    raise EnvError("hippo.py is not among the fetched sources")


def run_smoke(name: str, fetch_state: dict[str, Any]) -> dict[str, Any]:
    venv = VENVS / name
    if name == "l4-k1":
        return scrub(run_py(venv_python(name), K1_SMOKE, [str(SEED)], venv))
    if name == "l4-k2":
        return scrub(run_py(venv_python(name), K2_SMOKE, [str(hippo_path(fetch_state))], venv))
    return scrub(run_py(venv_python(name), K3_SMOKE, [], venv))


def smoke_ok(name: str, result: dict[str, Any]) -> bool:
    if result.get("returncode") != 0:
        return False
    if name == "l4-k1":
        return all(result[k]["finite"] for k in ("lmucell", "lmufeedforward")) and len(result["gen_AB"]["by_order"]) == 8 and not [d for d in result["physical_devices"] if d != "CPU"]
    if name == "l4-k2":
        return set(result["transition"]) == {"legt", "lmu"} and not result["cuda_available"]
    return bool(result.get("import_ok"))


def smoke_digests(name: str, result: dict[str, Any]) -> dict[str, Any]:
    """The parts of a smoke result a re-run must reproduce exactly."""
    if name == "l4-k1" and result.get("returncode") == 0:
        digests = {k: result[k]["output_sha256"] for k in ("lmucell", "lmufeedforward")}
        digests.update({f"gen_AB[{d}].{a}": v["sha256"] for d, attrs in result["gen_AB"]["by_order"].items() for a, v in attrs.items()})
        return digests
    if name == "l4-k2" and result.get("returncode") == 0:
        return {f"{m}.{a}": result["transition"][m][a]["sha256"] for m in result["transition"] for a in ("A", "B")}
    return {"returncode": result.get("returncode"), "import_ok": result.get("import_ok"), "constructs": {k: v.get("ok") for k, v in (result.get("constructs") or {}).items()}}


def step_smoke(names: list[str]) -> dict[str, Any]:
    fetch_state = read_json(STATE / "fetch.json")
    smoke = read_json(STATE / "smoke.json") if (STATE / "smoke.json").exists() else {}
    for name in names:
        started = utc_now()
        result = run_smoke(name, fetch_state)
        result.update({"started_utc": started, "finished_utc": utc_now(), "ok": smoke_ok(name, result), "digests": smoke_digests(name, result)})
        smoke[name] = result
        write_json(STATE / "smoke.json", smoke)
        log_step(f"smoke: {name} ok={result['ok']} returncode={result['returncode']} {result.get('error', '')}")
    return smoke


def load_pinned_env() -> Any:
    spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", PINNED_ENV)
    if spec is None or spec.loader is None:
        raise EnvError(f"cannot load {rel(PINNED_ENV)}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def k4_in_process() -> dict[str, Any]:
    """Path 1 for K4: JuniperCascor1's scipy as the arc's pinned in-process runs import it (after activate())."""
    result: dict[str, Any] = {}
    try:
        result["pin_check"] = {"ok": True, "record": load_pinned_env().activate(prereg_path=PREREG, prereg_sha256=PREREG_SHA256, blas_threads="1")}
    except Exception as exc:  # noqa: BLE001 -- a refused pin check is recorded, never hidden
        result["pin_check"] = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    import numpy
    import scipy
    import scipy.linalg
    import scipy.signal

    meta = importlib.metadata.metadata("scipy")
    scipy_info: dict[str, Any] = {"scipy": scipy.__version__, "scipy_dist": importlib.metadata.version("scipy"), "numpy": numpy.__version__,
                                  "license": {"license_expression": meta.get("License-Expression"), "license_classifiers": [c for c in (meta.get_all("Classifier") or []) if c.startswith("License")],
                                              "license_first_line": ((meta.get("License") or "").strip().splitlines() or [""])[0][:120]}}
    for label, fn in (("cont2discrete", scipy.signal.cont2discrete), ("expm", scipy.linalg.expm)):
        source = Path(sys.modules[fn.__module__].__file__ or "")
        scipy_info[label] = {"qualname": f"{fn.__module__}.{fn.__qualname__}", "file": str(source), "sha256": sha256_file(source)}
    result["scipy"] = scipy_info
    return scrub(result)


def k4_subprocess() -> dict[str, Any]:
    """Path 2 for K4: a fresh JuniperCascor1 interpreter, -I -B."""
    return scrub(run_py(JC1_PYTHON, K4_SNIPPET, [], JC1_PYTHON.parent.parent))


# --------------------------------------------------------------------------------------------------------------
# Disk use (two paths: GNU du, and a walk counting each inode once)
# --------------------------------------------------------------------------------------------------------------

def _walk_blocks(paths: list[Path]) -> int:
    seen: set[tuple[int, int]] = set()
    total = 0
    for root in paths:
        for dirpath, dirnames, filenames in os.walk(root):
            for entry in [dirpath, *(os.path.join(dirpath, n) for n in dirnames + filenames)]:
                st = os.lstat(entry)
                if (st.st_dev, st.st_ino) not in seen:
                    seen.add((st.st_dev, st.st_ino))
                    total += st.st_blocks * 512
    return total


def _du_blocks(paths: list[Path]) -> int:
    out = subprocess.run(["du", "-s", "-c", "-B1", *map(str, paths)], capture_output=True, text=True, check=True).stdout
    return int(out.strip().splitlines()[-1].split()[0])


def disk_usage() -> dict[str, Any]:
    parts = {"venv l4-k1": VENVS / "l4-k1", "venv l4-k2": VENVS / "l4-k2", "venv l4-k3": VENVS / "l4-k3", "uv managed Pythons": PY_INSTALL_DIR, "uv cache": CACHE_DIR, "sources": SOURCES}
    parts = {k: v for k, v in parts.items() if v.exists()}
    result: dict[str, Any] = {"unit": "bytes of allocated blocks", "parts": {}}
    for label, path in parts.items():
        du_b, walk_b = _du_blocks([path]), _walk_blocks([path])
        result["parts"][label] = {"path": rel(path), "du": du_b, "walk": walk_b, "agree": du_b == walk_b}
    everything = [p for p in (VENVS / "l4-k1", VENVS / "l4-k2", VENVS / "l4-k3") if p.exists()] + [L4]
    du_t, walk_t = _du_blocks(everything), _walk_blocks(everything)
    result["total_distinct"] = {"paths": [rel(p) for p in everything], "du": du_t, "walk": walk_t, "agree": du_t == walk_t, "gib": round(walk_t / 2**30, 3)}
    result["note"] = "uv hard-links installed files to its cache (same file system), so each venv's own figure counts files the cache also holds; the total counts every inode once"
    return result


# --------------------------------------------------------------------------------------------------------------
# The record
# --------------------------------------------------------------------------------------------------------------

def normalize(name: str) -> str:
    return "-".join(part for part in name.lower().replace("_", "-").replace(".", "-").split("-") if part)


def versions_two_paths(freeze_text: str, info: dict[str, Any]) -> dict[str, Any]:
    by_freeze = {normalize(k): v for k, v in parse_freeze(freeze_text).items()}
    by_metadata = {normalize(k): v for k, v in info["distributions"].items()}
    differ = sorted(k for k in set(by_freeze) | set(by_metadata) if by_freeze.get(k) != by_metadata.get(k))
    return {"agree": not differ, "differ": differ, "count": len(by_freeze)}


LICENSE_PACKAGES = {"l4-k1": ["keras-lmu", "tensorflow", "keras", "numpy", "scipy"], "l4-k2": ["torch", "einops", "numpy", "scipy"], "l4-k3": ["nengolib", "nengo", "numpy", "scipy"]}

# Each reference's license, summarized from the files and metadata the record cites beside it.
LICENSE_TERMS = {
    "K0": "Nengo-LMU license (Applied Brain Research, 2019; LICENSE.rst at both fetched commits): proprietary; use, copying, sharing and derivative works for non-commercial purposes only, with the notice kept; commercial use needs a license bought from ABR. Fetched to tmp/ to be read, not run; nothing of it is copied into this repository",
    "K1": "KerasLMU license, the Applied Brain Research Open License (2019-2025; the wheel's licenses/LICENSE.rst, metadata 'Proprietary'): use, patent rights included, only for non-commercial research or by an entity with annual income under one million US dollars; no sublicensing. An installed comparator only: nothing of its code is copied into this repository",
    "K2": "Apache License 2.0 (LICENSE at state-spaces/s4's fetched commit); the environment's torch and einops carry their own (metadata below)",
    "K3": "nengolib 0.5.2: 'Free for non-commercial use (see Nengo license)'; nengo 2.8.0: 'Free for non-commercial use' (package metadata; neither wheel ships a license file)",
    "K4": "scipy: BSD (package metadata), in JuniperCascor1 and in K1's environment",
}

NOTES = [
    "keras-lmu 0.9.0 declares only tensorflow>=2.8.0 (requires_dist); the 2.8 to 2.19 range is its changelog's line for 0.9.0 in its PyPI description, so the build imposed tensorflow<2.20 itself. Its Python classifiers stop at 3.11; TensorFlow 2.19 has cp312 wheels and the plan asks for Python 3.12",
    "K1 installs the standard tensorflow wheel (built with CUDA), not tensorflow-cpu, because keras-lmu's requirement names tensorflow; it is CPU only because no CUDA library is installed in the environment (no nvidia-* package) or registered with the host's loader, and every run sets CUDA_VISIBLE_DEVICES=-1; the smoke test lists the CPU as the only device",
    "K2: torch and its dependencies come from the PyTorch CPU index (its setuptools lags PyPI's); einops, numpy and scipy from PyPI. transition.py is not importable alone (it imports src.models.hippo.hippo and src.models.functional.toeplitz); it is fetched to be read",
    "K3 was expected to be dropped but installs, imports and constructs PadeDelay and LegendreDelay (theta 1, order 4) on CPython 3.8.20, the oldest minor uv 0.11.8 provides (none older than 3.8.2); Python 3.8, numpy 1.24.4 and scipy 1.10.1 all lie outside nengolib's 2019 classifiers (2.7, 3.4 to 3.6), so its numerical correctness here is not established by the smoke test",
    "uv 0.11.8 downloads managed Pythons from releases.astral.sh by default, outside the hosts this line may contact; UV_PYTHON_INSTALL_MIRROR sent the two downloads to python-build-standalone's GitHub releases (uv checks each archive's sha256 against its built-in list)",
]


def license_summary(environments: dict[str, Any], fetch_state: dict[str, Any], k4: dict[str, Any]) -> dict[str, Any]:
    def repo_files(ref: str) -> list[dict[str, Any]]:
        return [{"repo": s["repo"], "commit": s["sha"], "file": f["path"], "title": f.get("title"), "sha256": f.get("sha256")} for s in fetch_state["sources"] if s["ref"] == ref for f in s["files"] if f.get("is_license")]

    def meta(env: str, package: str) -> Any:
        return environments.get(env, {}).get("licenses", {}).get(package)

    return {
        "K0": {"terms": LICENSE_TERMS["K0"], "repository_files": repo_files("K0")},
        "K1": {"terms": LICENSE_TERMS["K1"], "package_metadata": meta("l4-k1", "keras-lmu"), "pypi": fetch_state["pypi"]["keras-lmu 0.9.0"]["license"]},
        "K2": {"terms": LICENSE_TERMS["K2"], "repository_files": repo_files("K2"), "package_metadata": {"torch": meta("l4-k2", "torch"), "einops": meta("l4-k2", "einops")}},
        "K3": {"terms": LICENSE_TERMS["K3"], "package_metadata": {"nengolib": meta("l4-k3", "nengolib"), "nengo": meta("l4-k3", "nengo")}, "pypi": {"nengolib": fetch_state["pypi"]["nengolib 0.5.2"]["license"], "nengo": fetch_state["pypi"]["nengo 2.8.0"]["license"]}},
        "K4": {"terms": LICENSE_TERMS["K4"], "juniper_cascor1": k4["scipy"].get("license"), "l4-k1": meta("l4-k1", "scipy")},
    }


def step_record(started: str) -> dict[str, Any]:
    pythons, envs, fetch_state, smoke = (read_json(STATE / f) for f in ("pythons.json", "envs.json", "fetch.json", "smoke.json"))
    uv_version = run_uv(["--version"], "record_uv_version").stdout.strip()
    if not uv_version.startswith(f"uv {UV_VERSION} "):
        raise EnvError(f"uv reports {uv_version!r}, not {UV_VERSION}")
    environments: dict[str, Any] = {}
    outputs: dict[str, str] = {}
    for name, env in envs.items():
        venv = VENVS / name
        info = scrub(run_py(venv_python(name), INFO_SNIPPET, LICENSE_PACKAGES[name], venv))
        freeze_text = scrub(freeze(venv, f"record_{name}_freeze"))
        freeze_file = OUT / f"freeze_{name}.txt"
        write_text(freeze_file, freeze_text)
        outputs[freeze_file.name] = sha256_file(freeze_file)
        with open(venv / "pyvenv.cfg", encoding="utf-8") as fh:
            pyvenv_cfg = scrub(fh.read()).splitlines()
        base = pythons[env["python"]]
        status = "installed" if env["installed"] and smoke[name]["ok"] else "dropped"
        reason = None
        if not env["installed"]:
            reason = "install failed: " + " | ".join(env["groups"][-1]["stderr_tail"][-3:])
        elif not smoke[name]["ok"]:
            reason = "smoke test failed: " + str(smoke[name].get("error") or smoke[name].get("stderr_tail"))
        environments[name] = {
            "ref": env["ref"], "status": status, "drop_reason": reason, "venv": env["venv"],
            "python": {"version": env["python"], "key": base["key"], "interpreter_base": base["interpreter"], "download_url": base["download_url"],
                       "sys_version": info["version"], "version_info": info["version_info"], "implementation": info["implementation"], "build": info["build"],
                       "compiler": info["compiler"], "platform": info["platform"], "executable": info["executable"], "base_prefix": info["base_prefix"], "pyvenv_cfg": pyvenv_cfg},
            "groups": env["groups"], "freeze_file": freeze_file.name, "freeze_sha256": outputs[freeze_file.name],
            "packages": {normalize(k): v for k, v in parse_freeze(freeze_text).items()}, "versions_two_paths": versions_two_paths(freeze_text, info),
            "pip_check": scrub(env["pip_check"]), "licenses": info["licenses"], "smoke": smoke[name],
        }
        if name in ("l4-k1", "l4-k2"):
            environments[name]["k4_scipy"] = scrub(run_py(venv_python(name), K4_SNIPPET, [], venv))
    k4_a, k4_b = k4_in_process(), k4_subprocess()
    same = {key: k4_a["scipy"].get(key) == k4_b.get(key) for key in ("scipy", "scipy_dist", "numpy", "cont2discrete", "expm")}
    record = {
        "schema": "lmu-reeval-l4-environments/1",
        "what": "line L4 step 0: the isolated reference environments and sources of plan Part 9 (K0 to K4); no comparison was run",
        "started_utc": started, "finished_utc": None,
        "prereg": check_prereg(),
        "script": {"path": rel(Path(__file__)), "sha256": sha256_file(Path(__file__))},
        "specification": {p: sha256_file(REPO / p) for p in (BRIEF, PLAN) if (REPO / p).exists()},
        "notes": NOTES,
        "orchestrator": {"python": sys.version, "executable": sys.executable, "machine": platform.machine(), "system": platform.system()},
        "uv": {"binary": str(UV), "version": uv_version, "python_install_dir": rel(PY_INSTALL_DIR), "cache_dir": rel(CACHE_DIR),
               "python_bin_dir": rel(BIN_DIR) + " (unused: every install ran with --no-bin)", "settings": {k: uv_env()[k] for k in UV_ENV_RECORDED},
               "home": rel(SANDBOX_HOME) + " (a sandbox: no configuration, no netrc)", "pythons": pythons},
        "run_settings": {"interpreter_flags": "-I -B", "env": {k: run_env(VENVS)[k] for k in RUN_ENV_RECORDED}, "seed": SEED},
        "network": {
            "hosts": ["pypi.org", "files.pythonhosted.org", "download.pytorch.org", "api.github.com", "raw.githubusercontent.com", "github.com (python-build-standalone release assets, through UV_PYTHON_INSTALL_MIRROR)"],
            "user_agent_own_requests": USER_AGENT,
            "user_agent_uv": "uv's own (uv/0.11.8 plus its linehaul metadata: OS name and version, kernel release, CPU, Python version); uv 0.11.8 has no setting that drops it; no credential, configuration, owner or project detail was sent",
        },
        "environments": environments,
        "sources": scrub(fetch_state),
        "k4": {"reference": "scipy.signal.cont2discrete (method zoh) and scipy.linalg.expm", "juniper_cascor1": {"interpreter": str(JC1_PYTHON), "in_process_after_activate": k4_a, "subprocess_isolated": k4_b, "two_paths_agree": same},
               "l4-k1": environments.get("l4-k1", {}).get("k4_scipy"), "l4-k2": environments.get("l4-k2", {}).get("k4_scipy")},
        "licenses": license_summary(environments, fetch_state, k4_a),
        "disk": disk_usage(),
        "outputs": outputs,
    }
    record["finished_utc"] = utc_now()
    write_json(RECORD, record)
    lines = [f"{sha256_file(OUT / n)}  {n}" for n in sorted([RECORD.name, *outputs])]
    write_text(SUMS, "\n".join(lines) + "\n")
    log_step(f"record: wrote {rel(RECORD)}, {len(outputs)} freeze files, {rel(SUMS)}")
    return record


# --------------------------------------------------------------------------------------------------------------
# Verify and rebuild from the record
# --------------------------------------------------------------------------------------------------------------

def verify(with_smoke: bool) -> int:
    record = read_json(RECORD)
    problems: list[str] = []
    if record["prereg"]["sha256"] != PREREG_SHA256:
        problems.append("the record names another pre-registration")
    uv_version = run_uv(["--version"], "verify_uv_version").stdout.strip()
    if uv_version != record["uv"]["version"]:
        problems.append(f"uv reports {uv_version!r}, the record {record['uv']['version']!r}")
    with open(SUMS, encoding="utf-8") as fh:
        for line in fh.read().splitlines():
            digest, name = line.split(maxsplit=1)
            if sha256_file(OUT / name) != digest:
                problems.append(f"{name}: sha256 differs from {SUMS.name}")
    for name, env in record["environments"].items():
        venv = REPO / env["venv"]
        if env["status"] != "installed" and not venv_python(name).exists():
            continue
        if not venv_python(name).exists():
            problems.append(f"{name}: no interpreter at {env['venv']}")
            continue
        info = scrub(run_py(venv_python(name), INFO_SNIPPET, [], venv))
        if info.get("version_info") != env["python"]["version_info"]:
            problems.append(f"{name}: Python {info.get('version_info')} != {env['python']['version_info']}")
        live = scrub(freeze(venv, f"verify_{name}_freeze"))
        with open(OUT / env["freeze_file"], encoding="utf-8") as fh:
            if live != fh.read():
                problems.append(f"{name}: uv pip freeze differs from {env['freeze_file']}")
        by_metadata = {normalize(k): v for k, v in info.get("distributions", {}).items()}
        if by_metadata != env["packages"]:
            problems.append(f"{name}: importlib.metadata differs from the record: {sorted(set(by_metadata.items()) ^ set(env['packages'].items()))}")
        if with_smoke:
            again = run_smoke(name, record["sources"])
            if smoke_digests(name, again) != env["smoke"]["digests"]:
                problems.append(f"{name}: the smoke test's digests differ from the record's")
    for source in record["sources"]["sources"]:
        for f in source["files"]:
            if "local" in f and (not (REPO / f["local"]).exists() or sha256_file(REPO / f["local"]) != f["sha256"]):
                problems.append(f"{f['local']}: missing, or sha256 differs")
    k4 = k4_subprocess()
    if k4.get("scipy") != record["k4"]["juniper_cascor1"]["subprocess_isolated"].get("scipy"):
        problems.append(f"JuniperCascor1 scipy {k4.get('scipy')} != the record's")
    for p in problems:
        print(f"MISMATCH {p}")
    print(f"verify: {'OK' if not problems else 'FAILED'} ({len(problems)} mismatches; smoke re-run: {with_smoke})")
    return 0 if not problems else 1


def rebuild() -> int:
    record = read_json(RECORD)
    wanted = {name: env for name, env in record["environments"].items() if env["status"] == "installed"}
    run_uv(["python", "install", "--no-bin", *sorted({env["python"]["key"] for env in wanted.values()})], "rebuild_pythons")
    for name, env in wanted.items():
        venv = REPO / env["venv"]
        run_uv(["venv", "--clear", "--no-project", "--python", str(REPO / env["python"]["interpreter_base"]), str(venv)], f"rebuild_{name}_venv")
        for i, group in enumerate(env["groups"]):
            pins = [f"{k}=={v}" for k, v in sorted(group["packages"].items())]
            run_uv(["pip", "install", "--python", str(venv_python(name)), "--no-deps", "--index-url", group["index"], *group.get("extra_args", []), *pins], f"rebuild_{name}_group{i}")
        log_step(f"rebuild: {name} reinstalled from the record")
    for source in record["sources"]["sources"]:
        for f in source["files"]:
            if "local" in f and not (REPO / f["local"]).exists():
                data = http_get(f["url"])
                if sha256_bytes(data) != f["sha256"]:
                    raise EnvError(f"{f['url']}: the fetched bytes differ from the record")
                _store_readonly(REPO / f["local"], data)
    return verify(with_smoke=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", choices=["pythons", "envs", "fetch", "smoke", "record", "all"])
    mode.add_argument("--rebuild", action="store_true")
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--uv", nargs=argparse.REMAINDER)
    parser.add_argument("--env", action="append", help="limit --build envs/smoke to these environments")
    parser.add_argument("--smoke", action="store_true", help="with --verify: re-run the smoke tests")
    args = parser.parse_args(argv)
    started = utc_now()
    check_prereg()
    ensure_dirs()
    if args.uv is not None:
        proc = run_uv(args.uv, "uv_passthrough", check=False)
        sys.stdout.write(proc.stdout)
        sys.stderr.write(proc.stderr)
        return proc.returncode
    if args.verify:
        return verify(args.smoke)
    if args.rebuild:
        return rebuild()
    spec = {k: v for k, v in SPEC.items() if not args.env or k in args.env}
    if not (STATE / "started.json").exists():
        write_json(STATE / "started.json", {"started_utc": started})
    if args.build in ("pythons", "all"):
        step_pythons(SPEC)
    if args.build in ("envs", "all"):
        step_envs(spec, read_json(STATE / "pythons.json"))
    if args.build in ("fetch", "all"):
        step_fetch()
    if args.build in ("smoke", "all"):
        step_smoke(list(spec))
    if args.build in ("record", "all"):
        step_record(read_json(STATE / "started.json")["started_utc"] if (STATE / "started.json").exists() else started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
