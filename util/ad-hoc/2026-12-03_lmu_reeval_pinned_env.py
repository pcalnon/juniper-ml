#!/usr/bin/env python3
"""
Pinned environment for the LMU skill-study reevaluation arc: every in-process run imports the PINNED
juniper-recurrence-model 0.6.0 and hash-verified app, model-core, data-client and harness files, or refuses to start.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc: shared infrastructure, plan Parts 4.3 and 4.4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Parts 4.3, 4.4);
         util/ad-hoc/2026-12-03_lmu_reeval_setup_pins.py (builds the pins and the manifest this module checks);
         reports/2026-12-03_lmu-skill-reevaluation/infra/pins_manifest.json

Why
---
``JuniperCascor1`` imports juniper-recurrence-model from the primary juniper-recurrence checkout (an editable
install), which a concurrent session changes. ``activate()`` checks, BEFORE importing any of them, the sha256 of every
file of the pinned model (the 0.6.0 wheel's source, which the builder unpacked under ``tmp/reeval/pins/model/``), of
the installed juniper-recurrence 0.8.1 and juniper-model-core packages, of the juniper-data-client modules the harness
imports (``validate_npz_contract``) and of the study harness, all against ``pins_manifest.json``. It then puts the pin
first on ``sys.path``, adds a ``sys.meta_path`` guard that resolves ``juniper_recurrence_model`` and its submodules
inside the pin only (setuptools' editable finder would otherwise serve a submodule the pin lacks from the primary
checkout), imports the packages, checks that every loaded module came from where the manifest says, and returns a
record for every output to embed. Any mismatch raises ``PinError``.

Usage (the file name has hyphens, so load it by path; call activate() BEFORE anything imports numpy, the model or
the harness):

    import importlib.util, sys
    from pathlib import Path
    path = Path("util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py").resolve()    # from the checkout root
    spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", path)
    pinned = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = pinned
    spec.loader.exec_module(pinned)
    record = pinned.activate(blas_threads="1")       # also: prereg_path=..., prereg_sha256=... (refuses on a mismatch)
    harness = pinned.load_harness()                  # the study harness, loaded after the pins
    paths = pinned.archive_paths()                   # re-verifies every archive member and both rehomed registries

CLI (run ``/opt/miniforge3/envs/JuniperCascor1/bin/python -I -B`` with ``PYTHONDONTWRITEBYTECODE=1``; ``-I`` ignores
that variable, ``-B`` does not):

    ... 2026-12-03_lmu_reeval_pinned_env.py check [--blas-threads N]    activate + load_harness + archive_paths; print
    ... 2026-12-03_lmu_reeval_pinned_env.py harness -- HARNESS_ARGS     the harness's own CLI (sweep, null, ...) pinned

Traps
-----
* BLAS threads are fixed when numpy loads. ``activate(blas_threads=N)`` (default ``"1"``, the harness's default and the
  thread count of the study's sweep records) sets the harness's five thread variables before numpy is imported and
  then checks OpenBLAS's runtime count. If numpy was imported first it only checks, and refuses on a mismatch.
  Service parity needs the service's count (study README, "Bit-exactness"); ``"native"`` leaves the variables alone.
* The harness pins BLAS at import from ``sys.argv`` (``_early_blas_threads``, default 1). ``load_harness()`` restores
  the variables afterwards, so ``code_fingerprint()["blas_threads"]`` names the count actually in effect.
* Under the pin, ``code_fingerprint()["git"]["juniper_recurrence_model"]`` describes the checkout holding ``tmp/``
  (or nothing), not juniper-recurrence, and its ``source_tree_sha256_portable`` differs from the study's because the
  study's model source differs from the 0.6.0 release by one comment line (study note B.6). The record ``activate()``
  returns is the provenance of the code, not that fingerprint. ``code_fingerprint()`` also runs ``git`` in each source
  directory.
* Worker processes cannot import the module ``load_harness()`` returns by name. A ProcessPoolExecutor sweep goes through
  the ``harness`` subcommand, which runs the harness file as ``__main__``: multiprocessing then re-imports it by path in
  each worker with this process's ``sys.path``, the pin first (the guard and the hash checks run in this process only).
"""

from __future__ import annotations

import argparse
import ast
import copy
import ctypes
import hashlib
import importlib
import importlib.machinery
import importlib.metadata
import importlib.util
import json
import os
import platform
import runpy
import sys
import sysconfig
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
MANIFEST = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "infra" / "pins_manifest.json"
MODEL_PKG = "juniper_recurrence_model"
APP_PKG = "juniper_recurrence"
CORE_PKG = "juniper_model_core"
CLIENT_PKG = "juniper_data_client"
HARNESS_MODULE_NAME = "lmu_equities_harness"
#: The five variables the harness's ``_early_blas_threads`` sets; OpenBLAS also reads GOTO_NUM_THREADS.
THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")
RECORDED_VARS = (*THREAD_VARS, "GOTO_NUM_THREADS", "PYTHONDONTWRITEBYTECODE")
#: Every module activate() imports, so the harness's imports all resolve to modules already checked.
IMPORTS = (MODEL_PKG, f"{MODEL_PKG}.units.lmu_varstep", f"{MODEL_PKG}.readouts", APP_PKG, f"{APP_PKG}._folds", f"{APP_PKG}._readout", CORE_PKG, CLIENT_PKG)
#: Symbol prefixes of OpenBLAS's runtime API: conda-forge's libopenblas, and the scipy-openblas builds pip wheels bundle.
BLAS_PREFIXES = ("openblas_", "scipy_openblas64_", "scipy_openblas32_")

_STATE: dict[str, Any] = {}


class PinError(RuntimeError):
    """A pin, an input or the interpreter does not match the manifest: the run must not start."""


# --------------------------------------------------------------------------------------------------------------------
# files
# --------------------------------------------------------------------------------------------------------------------


def sha256_file(path: Path | str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def rel(path: Path | str) -> str:
    """``path`` relative to the checkout root when it lies inside it, else absolute."""
    resolved = Path(path).resolve()
    return resolved.relative_to(REPO).as_posix() if resolved.is_relative_to(REPO) else str(resolved)


def package_files(root: Path, package: str) -> dict[str, Path]:
    """Every file of ``root/package`` (``__pycache__`` excluded), keyed by its POSIX path relative to ``root``."""
    out: dict[str, Path] = {}
    for dirpath, dirnames, filenames in os.walk(root / package):
        dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
        for name in sorted(filenames):
            full = Path(dirpath) / name
            out[full.relative_to(root).as_posix()] = full
    return out


def editable_package_dir(package: str) -> tuple[Path, str] | None:
    """The source directory an editable install maps ``package`` to, read from setuptools' finder (never imported)."""
    purelib = Path(sysconfig.get_paths()["purelib"])
    for finder in sorted(purelib.glob("__editable___*_finder.py")):
        for node in ast.parse(finder.read_text(encoding="utf-8")).body:
            target = node.targets[0] if isinstance(node, ast.Assign) else getattr(node, "target", None)
            if isinstance(target, ast.Name) and target.id == "MAPPING" and getattr(node, "value", None) is not None:
                mapping = ast.literal_eval(node.value)
                if package in mapping:
                    return Path(mapping[package]), finder.name
    return None


def load_manifest() -> dict[str, Any]:
    if not MANIFEST.is_file():
        raise PinError(f"no pins manifest at {rel(MANIFEST)}: run util/ad-hoc/2026-12-03_lmu_reeval_setup_pins.py first")
    with open(MANIFEST, encoding="utf-8") as fh:
        return json.load(fh)


def _verify_group(label: str, root: Path, package: str, files: dict[str, str], exact_set: bool) -> list[str]:
    """Every manifest file present with its sha256; with ``exact_set``, no other file in the package either."""
    problems = []
    if exact_set:
        extra = sorted(set(package_files(root, package)) - set(files))
        if extra:
            problems.append(f"{label}: files under {root / package} that the manifest does not list: {extra}")
    for name, digest in sorted(files.items()):
        path = root / name
        if not path.is_file():
            problems.append(f"{label}: {path} is missing")
            continue
        actual = sha256_file(path)
        if actual != digest:
            problems.append(f"{label}: {path} has sha256 {actual[:16]}..., the manifest {digest[:16]}...")
    return problems


def _data_client_root(manifest: dict[str, Any]) -> tuple[Path, list[str]]:
    found = editable_package_dir(CLIENT_PKG)
    recorded = Path(manifest["data_client"]["root"])
    if found is None:
        return recorded, [f"no editable finder maps {CLIENT_PKG} in this interpreter's site-packages"]
    root = found[0].parent
    if root.resolve() != recorded.resolve():
        return root, [f"{CLIENT_PKG} is installed from {root}, the manifest from {recorded}"]
    return root, []


# --------------------------------------------------------------------------------------------------------------------
# interpreter, BLAS
# --------------------------------------------------------------------------------------------------------------------


def normalise_threads(value: Any) -> str:
    text = str(value).strip()
    if text == "native":
        return text
    if not text.isdigit() or int(text) < 1:
        raise ValueError(f"blas_threads must be 'native' or a positive integer, not {value!r}")
    return str(int(text))


def _check_interpreter(manifest: dict[str, Any]) -> list[str]:
    want = manifest["interpreter"]
    problems = []
    if Path(sys.prefix).resolve() != Path(want["prefix"]).resolve():
        problems.append(f"interpreter prefix {sys.prefix}, the manifest's {want['prefix']} (run {want['executable']})")
    if platform.python_version() != want["python"]:
        problems.append(f"Python {platform.python_version()}, the manifest's {want['python']}")
    if Path(sysconfig.get_paths()["purelib"]).resolve() != Path(want["purelib"]).resolve():
        problems.append(f"site-packages {sysconfig.get_paths()['purelib']}, the manifest's {want['purelib']}")
    return problems


def blas_runtime() -> list[dict[str, Any]]:
    """Each OpenBLAS loaded in this process with its runtime thread count, configuration and kernel (Linux).

    Libraries come from /proc/self/maps and are opened with RTLD_NOLOAD, so this never loads a library that is not
    already mapped. An empty list means none was found (no numpy yet, another BLAS, or not Linux)."""
    paths: list[str] = []
    try:
        with open("/proc/self/maps", encoding="utf-8") as fh:
            for line in fh:
                fields = line.split(None, 5)
                if len(fields) == 6 and "blas" in os.path.basename(fields[5].strip()).lower() and fields[5].strip() not in paths:
                    paths.append(fields[5].strip())
    except OSError:
        return []
    out = []
    for path in paths:
        try:
            lib = ctypes.CDLL(path, mode=os.RTLD_NOLOAD | os.RTLD_LAZY)
        except OSError:
            continue
        for prefix in BLAS_PREFIXES:
            get_threads = getattr(lib, prefix + "get_num_threads", None)
            if get_threads is None:
                continue
            get_threads.restype = ctypes.c_int
            entry: dict[str, Any] = {"library": path, "symbol_prefix": prefix, "num_threads": int(get_threads())}
            for key, symbol, restype in (("config", "get_config", ctypes.c_char_p), ("corename", "get_corename", ctypes.c_char_p), ("parallel", "get_parallel", ctypes.c_int)):
                func = getattr(lib, prefix + symbol, None)
                if func is not None:
                    func.restype = restype
                    value = func()
                    entry[key] = value.decode() if isinstance(value, bytes) else value
            out.append(entry)
            break
    return out


def _numpy_build_blas() -> Any:
    import numpy

    try:
        deps = numpy.show_config(mode="dicts").get("Build Dependencies", {})
    except (TypeError, ValueError, AttributeError) as exc:
        return repr(exc)
    return {key: deps.get(key) for key in ("blas", "lapack")}


def _dist_version(name: str) -> str | None:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


# --------------------------------------------------------------------------------------------------------------------
# the import guard and the location check
# --------------------------------------------------------------------------------------------------------------------


class PinnedModelFinder:
    """``sys.meta_path[0]``: ``juniper_recurrence_model`` and its submodules resolve inside the pin, or not at all.

    setuptools' editable finder sits after the path finder in ``sys.meta_path`` and answers for any submodule the
    path finder cannot find, from the primary checkout. This guard raises instead."""

    def __init__(self, pin_root: Path) -> None:
        self.pin_root = pin_root.resolve()

    def find_spec(self, fullname: str, path: Any = None, target: Any = None) -> importlib.machinery.ModuleSpec | None:
        if fullname != MODEL_PKG and not fullname.startswith(MODEL_PKG + "."):
            return None
        spec = importlib.machinery.PathFinder.find_spec(fullname, [str(self.pin_root)] if fullname == MODEL_PKG else path, target)
        if spec is None:
            raise ModuleNotFoundError(f"{fullname} is not in the pinned model under {self.pin_root}; it is not imported from anywhere else", name=fullname)
        locations = ([spec.origin] if spec.origin else []) + list(spec.submodule_search_locations or [])
        for location in locations:
            if not Path(location).resolve().is_relative_to(self.pin_root):
                raise ImportError(f"{fullname} resolved to {location}, outside the pin {self.pin_root}", name=fullname)
        return spec


def _check_locations(manifest: dict[str, Any], pin_root: Path, client_root: Path) -> tuple[list[str], dict[str, list[str]]]:
    """Every loaded module of the four packages lies in its expected root and is a manifest file."""
    groups = {
        MODEL_PKG: (pin_root, manifest["model"]["files"]),
        APP_PKG: (Path(manifest["app"]["root"]), manifest["app"]["files"]),
        CORE_PKG: (Path(manifest["model_core"]["root"]), manifest["model_core"]["files"]),
        CLIENT_PKG: (client_root, manifest["data_client"]["files"]),
    }
    problems: list[str] = []
    loaded: dict[str, list[str]] = {top: [] for top in groups}
    for name, module in sorted(sys.modules.items()):
        top = name.partition(".")[0]
        if top not in groups or module is None:
            continue
        root, files = groups[top]
        package_dir = (root / top).resolve()
        location = getattr(module, "__file__", None)
        locations = [location] if location else list(getattr(module, "__path__", None) or [])
        if not locations:
            problems.append(f"{name}: the module has neither a file nor a path")
        for item in locations:
            resolved = Path(item).resolve()
            if not resolved.is_relative_to(package_dir):
                problems.append(f"{name} was imported from {item}, not from {package_dir}")
            elif resolved.is_file() and resolved.relative_to(root.resolve()).as_posix() not in files:
                problems.append(f"{name} ({item}) is not a file the manifest lists")
        loaded[top].append(name)
    return problems, loaded


def _check_prereg(prereg_path: str | os.PathLike[str] | None, prereg_sha256: str | None) -> dict[str, str] | None:
    """A relative ``prereg_path`` is taken from the checkout root."""
    if prereg_path is None and prereg_sha256 is None:
        return None
    if prereg_path is None or not prereg_sha256:
        raise PinError("prereg_path and prereg_sha256 are given together or not at all")
    path = Path(prereg_path)
    path = path if path.is_absolute() else REPO / path
    if not path.is_file():
        raise PinError(f"pre-registration {path} does not exist")
    digest = sha256_file(path)
    if digest != str(prereg_sha256).strip().lower():
        raise PinError(f"pre-registration {rel(path)} has sha256 {digest}, not the {prereg_sha256} this run was written against: refusing")
    return {"path": rel(path), "sha256": digest}


# --------------------------------------------------------------------------------------------------------------------
# the API
# --------------------------------------------------------------------------------------------------------------------


def activate(prereg_path: str | os.PathLike[str] | None = None, prereg_sha256: str | None = None, *, blas_threads: Any = "1") -> dict[str, Any]:
    """Verify the pins, import the model from the pin and the rest from their checked locations; return the record.

    Raises ``PinError`` on any mismatch. A second call in the same process returns the first call's record (and
    refuses if it asks for another BLAS thread count)."""
    threads = normalise_threads(blas_threads)
    if "record" in _STATE:
        if _STATE["record"]["blas"]["requested_threads"] != threads:
            raise PinError(f"already activated with {_STATE['record']['blas']['requested_threads']} BLAS thread(s), not {threads}")
        return copy.deepcopy(_STATE["record"])
    loaded = sorted(name for name in sys.modules if name == MODEL_PKG or name.startswith(MODEL_PKG + "."))
    if loaded:
        raise PinError(f"{loaded[0]} is already imported (from {getattr(sys.modules[loaded[0]], '__file__', None)}); activate() must run before anything imports {MODEL_PKG}")
    sys.dont_write_bytecode = True  # covers the editable data-client checkout, which -B alone would not if it were missed
    prereg = _check_prereg(prereg_path, prereg_sha256)
    manifest = load_manifest()
    pin_root = REPO / manifest["model"]["pin_root"]
    client_root, problems = _data_client_root(manifest)
    problems += _check_interpreter(manifest)
    if not (pin_root / MODEL_PKG).is_dir():
        problems.append(f"no pinned model at {pin_root / MODEL_PKG}: run util/ad-hoc/2026-12-03_lmu_reeval_setup_pins.py")
    else:
        strays = sorted(entry.name for entry in pin_root.iterdir() if entry.name != MODEL_PKG)
        if strays:
            problems.append(f"{pin_root} holds {strays} besides {MODEL_PKG}; anything there would shadow other imports")
        problems += _verify_group("model pin", pin_root, MODEL_PKG, manifest["model"]["files"], exact_set=True)
    problems += _verify_group("app", Path(manifest["app"]["root"]), APP_PKG, manifest["app"]["files"], exact_set=True)
    problems += _verify_group("model core", Path(manifest["model_core"]["root"]), CORE_PKG, manifest["model_core"]["files"], exact_set=True)
    problems += _verify_group("data client", client_root, CLIENT_PKG, manifest["data_client"]["files"], exact_set=False)
    harness_path = REPO / manifest["harness"]["path"]
    harness_sha = sha256_file(harness_path) if harness_path.is_file() else None
    if harness_sha != manifest["harness"]["sha256"]:
        problems.append(f"harness {rel(harness_path)} has sha256 {harness_sha}, the manifest {manifest['harness']['sha256']}")
    if problems:
        raise PinError("refusing to start; the pins do not verify:\n  " + "\n  ".join(problems))

    numpy_was_loaded = "numpy" in sys.modules
    if threads != "native" and not numpy_was_loaded:
        for var in THREAD_VARS:
            os.environ[var] = threads
    if str(pin_root) not in sys.path:
        sys.path.insert(0, str(pin_root))
    if not any(isinstance(finder, PinnedModelFinder) for finder in sys.meta_path):
        sys.meta_path.insert(0, PinnedModelFinder(pin_root))
    modules = {name: importlib.import_module(name) for name in IMPORTS}

    problems, loaded_modules = _check_locations(manifest, pin_root, client_root)
    contract_file = Path(modules[CLIENT_PKG].validate_npz_contract.__code__.co_filename).resolve()
    if contract_file != (client_root / manifest["data_client"]["validate_npz_contract"]).resolve():
        problems.append(f"validate_npz_contract comes from {contract_file}, the manifest names {manifest['data_client']['validate_npz_contract']}")
    import numpy

    if numpy.__version__ != manifest["numpy"]:
        problems.append(f"numpy {numpy.__version__}, the manifest's {manifest['numpy']}")
    runtime = blas_runtime()
    if threads != "native":
        if not runtime:
            problems.append("no OpenBLAS runtime found in this process, so the BLAS thread count cannot be checked")
        for entry in runtime:
            if entry["num_threads"] != int(threads):
                how = "numpy was imported before activate(), with" if numpy_was_loaded else "OpenBLAS runs"
                problems.append(f"{how} {entry['num_threads']} thread(s) in {entry['library']}, not the {threads} asked for; set {'/'.join(THREAD_VARS)} before numpy loads")
    if problems:
        raise PinError("refusing to start; the imports do not verify:\n  " + "\n  ".join(problems))

    model = modules[MODEL_PKG]
    record = {
        "pinned_env": {"helper": rel(__file__), "helper_sha256": sha256_file(Path(__file__).resolve()), "manifest": rel(MANIFEST), "manifest_sha256": sha256_file(MANIFEST), "manifest_built_utc": manifest["built_utc"]},
        "activated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pins_verified": {
            "model": {"distribution": manifest["model"]["distribution"], "version": manifest["model"]["version"], "module_version": getattr(model, "__version__", None), "wheel": manifest["model"]["wheel"], "wheel_sha256": manifest["model"]["wheel_sha256"], "pin_root": manifest["model"]["pin_root"], "files_verified": len(manifest["model"]["files"]), "module_file": rel(model.__file__)},
            "app": {"distribution": manifest["app"]["distribution"], "version": _dist_version(manifest["app"]["distribution"]), "root": manifest["app"]["root"], "files_verified": len(manifest["app"]["files"]), "identical_to_wheel": manifest["app"]["identical_to_wheel"], "wheel_sha256": manifest["app"]["wheel_sha256"]},
            "model_core": {"distribution": manifest["model_core"]["distribution"], "version": _dist_version(manifest["model_core"]["distribution"]), "root": manifest["model_core"]["root"], "files_verified": len(manifest["model_core"]["files"])},
            "data_client": {"distribution": manifest["data_client"]["distribution"], "version": _dist_version(manifest["data_client"]["distribution"]), "root": str(client_root), "files_verified": len(manifest["data_client"]["files"]), "validate_npz_contract": manifest["data_client"]["validate_npz_contract"]},
            "harness": {"path": manifest["harness"]["path"], "sha256": manifest["harness"]["sha256"]},
        },
        "modules_loaded": loaded_modules,
        "interpreter": {
            "executable": sys.executable,
            "python": platform.python_version(),
            "build": sys.version,
            "prefix": sys.prefix,
            "gil_enabled": getattr(sys, "_is_gil_enabled", lambda: True)(),
            "flags": {"isolated": sys.flags.isolated, "dont_write_bytecode": sys.flags.dont_write_bytecode, "ignore_environment": sys.flags.ignore_environment, "no_user_site": sys.flags.no_user_site},
            "sys_dont_write_bytecode": sys.dont_write_bytecode,
        },
        "packages": {"numpy": numpy.__version__, "scipy": _dist_version("scipy"), "scipy_imported": "scipy" in sys.modules, "pyyaml": _dist_version("PyYAML")},
        "blas": {"requested_threads": threads, "numpy_imported_before_activate": numpy_was_loaded, "numpy_build": _numpy_build_blas(), "runtime": runtime},
        "thread_env": {var: os.environ.get(var) for var in RECORDED_VARS},
        "host": {"platform": platform.platform(), "machine": platform.machine(), "logical_cpus": os.cpu_count()},
        "prereg": prereg,
    }
    _STATE.update(record=record, manifest=manifest, pin_root=pin_root, client_root=client_root)
    return copy.deepcopy(record)


def load_harness() -> Any:
    """The study harness (``util/ad-hoc/2026-12-01_lmu_equities_harness.py``), loaded after ``activate()``."""
    if "record" not in _STATE:
        raise PinError("call activate() before load_harness()")
    if "harness" in _STATE:
        return _STATE["harness"]
    manifest = _STATE["manifest"]
    path = REPO / manifest["harness"]["path"]
    if sha256_file(path) != manifest["harness"]["sha256"]:
        raise PinError(f"harness {rel(path)} changed since activate()")
    saved = {var: os.environ.get(var) for var in THREAD_VARS}
    spec = importlib.util.spec_from_file_location(HARNESS_MODULE_NAME, path)
    if spec is None or spec.loader is None:
        raise PinError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[HARNESS_MODULE_NAME] = module  # dataclasses resolve the module's string annotations through sys.modules
    try:
        spec.loader.exec_module(module)
    finally:  # _early_blas_threads rewrote the variables from sys.argv; numpy loaded long before, so the old ones hold
        for var, value in saved.items():
            if value is None:
                os.environ.pop(var, None)
            else:
                os.environ[var] = value
    problems, _ = _check_locations(manifest, _STATE["pin_root"], _STATE["client_root"])
    if problems:
        raise PinError("the harness's imports do not verify:\n  " + "\n  ".join(problems))
    _STATE["harness"] = module
    return module


def _same_entry(rehomed: dict[str, Any], committed: dict[str, Any]) -> bool:
    return {k: v for k, v in rehomed.items() if k != "path"} == {k: v for k, v in committed.items() if k != "path"}


def archive_paths(verify: bool = True) -> dict[str, Any]:
    """Paths into the verified extraction of the study's binary archive (strings, ready for a JSON record).

    With ``verify`` (the default) every archive member is re-hashed against the committed ``binaries_manifest.json``
    (itself checked against the pins manifest), and each rehomed registry must equal the committed one entry for
    entry except ``path``, which must point at that entry's archive member. Raises ``PinError`` on any difference."""
    manifest = _STATE.get("manifest") or load_manifest()
    arch = manifest["archive"]
    root = REPO / arch["extraction_root"]
    out: dict[str, Any] = {
        "archive_root": str(root),
        "datasets_dir": str(root / "datasets"),
        "equities_cache": str(REPO / arch["equities_cache"]),
        "datasets_registry": str(REPO / arch["rehomed_registries"]["datasets"]),
        "confirmation_registry": str(REPO / arch["rehomed_registries"]["confirmation"]),
        "binaries_manifest": str(REPO / arch["binaries_manifest"]),
        "archive_sha256": arch["sha256"],
    }
    if not verify:
        return out
    problems = []
    binaries = REPO / arch["binaries_manifest"]
    if sha256_file(binaries) != arch["binaries_manifest_sha256"]:
        problems.append(f"{rel(binaries)} changed since the pins were built")
    with open(binaries, encoding="utf-8") as fh:
        members = json.load(fh)["members"]
    for member in members:
        path = root / member["arcname"]
        if not path.is_file():
            problems.append(f"{path} is missing")
        elif path.stat().st_size != member["bytes"] or sha256_file(path) != member["sha256"]:
            problems.append(f"{path} differs from the archive manifest")
    counts = {}
    for key, rehomed_rel in arch["rehomed_registries"].items():
        with open(REPO / rehomed_rel, encoding="utf-8") as fh:
            rehomed = json.load(fh)
        with open(REPO / arch["committed_registries"][key], encoding="utf-8") as fh:
            committed = json.load(fh)
        if set(rehomed) != set(committed):
            problems.append(f"{rehomed_rel}: names differ from {arch['committed_registries'][key]}")
        for name in sorted(set(rehomed) & set(committed)):
            expected = os.path.abspath(root / "datasets" / f"{name}__{os.path.basename(committed[name]['path'])}")
            if os.path.abspath(rehomed[name]["path"]) != expected or not _same_entry(rehomed[name], committed[name]):
                problems.append(f"{rehomed_rel}: entry {name} is not the committed entry re-pointed at {expected}")
        counts[key] = len(rehomed)
    if problems:
        raise PinError("the archive extraction does not verify:\n  " + "\n  ".join(problems))
    out.update(members_verified=len(members), registry_entries=counts, verified_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    return out


# --------------------------------------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------------------------------------


def harness_blas_threads(argv: list[str]) -> str:
    """The BLAS thread count the harness's ``_early_blas_threads`` reads from these arguments (default 1)."""
    value = "1"
    for index, token in enumerate(argv):
        if token == "--blas-threads" and index + 1 < len(argv):
            value = argv[index + 1]
        elif token.startswith("--blas-threads="):
            value = token.split("=", 1)[1]
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").strip().split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name, text in (("check", "activate, load the harness, verify the archive; print the record as JSON"), ("harness", "run the study harness's own CLI under the pins (arguments after --)")):
        cmd = sub.add_parser(name, help=text)
        cmd.add_argument("--prereg", default=None, help="a pre-registration file (relative to the checkout root) to verify")
        cmd.add_argument("--prereg-sha256", default=None, help="the sha256 the pre-registration must have")
        if name == "check":
            cmd.add_argument("--blas-threads", default="1", help="BLAS threads ('native' leaves the variables alone)")
        else:
            cmd.add_argument("harness_args", nargs=argparse.REMAINDER, help="-- then the harness's arguments (--blas-threads among them)")
    args = parser.parse_args(argv)
    if args.cmd == "check":
        record = activate(args.prereg, args.prereg_sha256, blas_threads=args.blas_threads)
        harness = load_harness()
        print(json.dumps({"record": record, "harness_module_file": rel(harness.__file__), "archive": archive_paths()}, indent=1, sort_keys=True))
        return 0
    harness_args = list(args.harness_args)
    if harness_args[:1] == ["--"]:
        harness_args = harness_args[1:]
    if not harness_args:
        parser.error("harness: give the harness's arguments after --")
    activate(args.prereg, args.prereg_sha256, blas_threads=harness_blas_threads(harness_args))
    path = REPO / _STATE["manifest"]["harness"]["path"]
    if sha256_file(path) != _STATE["manifest"]["harness"]["sha256"]:
        raise PinError(f"harness {rel(path)} changed since activate()")
    sys.argv = [str(path), *harness_args]
    runpy.run_path(str(path), run_name="__main__")  # the harness ends in sys.exit(main()): its exit code propagates
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
