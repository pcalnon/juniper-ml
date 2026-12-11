#!/usr/bin/env python3
"""
Line L4, comparisons C1 to C4 and C6: the shared helpers (pre-registration check, the pinned environment, N3's gates
and quantity, equation (2), running a reference in its own recorded virtual environment, the output record).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-07
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L4: comparisons against known-good
        implementations, plan Part 9)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Part 9);
         reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md (v1.3: PR-6.3, PR-6.4, PR-8.1, PR-8.2; written against v1.1, and neither v1.2 nor v1.3 changes these rules);
         reports/2026-12-03_lmu-skill-reevaluation/l4/comparisons/decision_rules.md (the rules every script applies);
         reports/2026-12-03_lmu-skill-reevaluation/l4/environments.json (the reference environments);
         notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md (the note)

Every comparison script loads this module by path (its file name has hyphens), checks the pre-registration's sha256
before it does anything else, and records, in every output: this module's and its own sha256, the pre-registration's
path, version and sha256, the decision rules' sha256, the pinned environment's record (``activate()``), each
reference environment's versions as its own interpreter reports them, and the sha256 of every file it writes.

CLI (``/opt/miniforge3/envs/JuniperCascor1/bin/python -I -B``, PYTHONDONTWRITEBYTECODE=1):

    ... 2026-12-07_lmu_reeval_l4_compare_common.py sums      write the comparisons directory's SHA256SUMS
    ... 2026-12-07_lmu_reeval_l4_compare_common.py k5        report whether K5's files exist and their sums check
"""

from __future__ import annotations

import datetime
import hashlib
import importlib.util
import json
import math
import os
import resource
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
PREREG = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1.md"
PREREG_SHA256 = "05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b"
PREREG_VERSION = "v1.3"
L4_REPORTS = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l4"
OUT = L4_REPORTS / "comparisons"
DECISION_RULES = OUT / "decision_rules.md"
ENV_RECORD = L4_REPORTS / "environments.json"
K5_DIR = L4_REPORTS / "k5"
K5_SCRIPT = REPO / "util" / "ad-hoc" / "2026-12-07_lmu_reeval_l4_k5_reference.py"
SCRATCH = REPO / "tmp" / "reeval" / "l4" / "compare"
XFER = SCRATCH / "xfer"
SANDBOX = SCRATCH / "sandbox"
VENVS = REPO / "tmp" / "reeval" / "venvs"
PINNED_ENV = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_pinned_env.py"
N3_FILE = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l0" / "n3_step_matrices.json"
N3_FILE_SHA256 = "640bde58507d54f34aa6a71a2e004d3c2850c95b4a26c48742a2fbe5bf1fcde9"
JUNIPER_PYTHON = Path("/opt/miniforge3/envs/JuniperCascor1/bin/python")

GATE_FAITHFUL = 1e-12
GATE_ADEQUATE = 1e-6
UNDERFLOW_RATIO = 2.0**-53
THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "TF_NUM_INTRAOP_THREADS", "TF_NUM_INTEROP_THREADS")
COMMON_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


class CompareError(RuntimeError):
    """A precondition of a comparison failed; the run stops rather than report a number it cannot stand behind."""


# --------------------------------------------------------------------------------------------------------------------
# identity, time, files
# --------------------------------------------------------------------------------------------------------------------


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path | str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def rel(path: Path | str) -> str:
    """A path relative to the checkout root (absolute when it lies outside it)."""
    resolved = Path(path).resolve()
    try:
        return str(resolved.relative_to(REPO))
    except ValueError:
        return str(resolved)


def script_identity(path: str | Path) -> dict[str, str]:
    """The sha256 of a script as loaded (the code that ran)."""
    return {"path": rel(path), "sha256": sha256_file(path)}


def check_prereg() -> dict[str, str]:
    """Refuse to run unless the pre-registration is the version this script checks (``PREREG_SHA256``)."""
    digest = sha256_file(PREREG)
    if digest != PREREG_SHA256:
        raise CompareError(f"{rel(PREREG)} has sha256 {digest}, not {PREREG_VERSION}'s {PREREG_SHA256}: refusing to run")
    return {"path": rel(PREREG), "sha256": digest, "version": PREREG_VERSION}


def decision_rules_identity() -> dict[str, str]:
    if not DECISION_RULES.is_file():
        raise CompareError(f"{rel(DECISION_RULES)} is missing: the decision rules are written before any comparison runs")
    return {"path": rel(DECISION_RULES), "sha256": sha256_file(DECISION_RULES)}


def log_step(text: str) -> None:
    """One UTC line in the line's LOG.md."""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with open(SCRATCH / "LOG.md", "a", encoding="utf-8") as fh:
        fh.write(f"- {utc_now()} {text}\n")


def _json_safe(value: Any) -> Any:
    if isinstance(value, float):
        if math.isnan(value):
            return "nan"
        if math.isinf(value):
            return "inf" if value > 0 else "-inf"
        return value
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if hasattr(value, "item") and hasattr(value, "dtype") and getattr(value, "shape", None) == ():
        return _json_safe(value.item())
    if hasattr(value, "tolist"):
        return _json_safe(value.tolist())
    return value


def write_json(path: Path, obj: Any) -> str:
    """Write ``obj`` as JSON (NaN and infinities as strings); return the file's sha256."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(_json_safe(obj), indent=1, sort_keys=True, allow_nan=False) + "\n"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return sha256_file(path)


def read_json(path: Path) -> Any:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def cpu_seconds() -> dict[str, float]:
    """User plus system CPU time of this process and of its finished children."""
    me = resource.getrusage(resource.RUSAGE_SELF)
    kids = resource.getrusage(resource.RUSAGE_CHILDREN)
    return {"self": me.ru_utime + me.ru_stime, "children": kids.ru_utime + kids.ru_stime, "total": me.ru_utime + me.ru_stime + kids.ru_utime + kids.ru_stime}


# --------------------------------------------------------------------------------------------------------------------
# the pinned environment (PR-8.2)
# --------------------------------------------------------------------------------------------------------------------


def activate_pinned() -> dict[str, Any]:
    """Check the pre-registration, then ``activate()`` the pinned model (one BLAS thread); return its record."""
    check_prereg()
    spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", PINNED_ENV)
    if spec is None or spec.loader is None:
        raise CompareError(f"cannot load {PINNED_ENV}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    record = module.activate(prereg_path=str(PREREG), prereg_sha256=PREREG_SHA256, blas_threads="1")
    record["pinned_env_module"] = module.__name__
    return record


def pinned_module() -> Any:
    """The pinned-environment helper module ``activate_pinned()`` loaded (for ``load_harness``, ``archive_paths``)."""
    module = sys.modules.get("lmu_reeval_pinned_env")
    if module is None:
        raise CompareError("activate_pinned() has not run in this process")
    return module


# --------------------------------------------------------------------------------------------------------------------
# N3's gates and quantity (PR-6.3; line L0-N's DECISION_RULES.md, "N3")
# --------------------------------------------------------------------------------------------------------------------


def grade(err: float) -> str:
    if not math.isfinite(err):
        return "DEFECT"
    if err <= GATE_FAITHFUL:
        return "FAITHFUL"
    if err <= GATE_ADEQUATE:
        return "ADEQUATE"
    return "DEFECT"


def gate_above(err: float) -> float | None:
    """The gate just above a measured value (None above ADEQUATE: no gate lies above a DEFECT)."""
    if err <= GATE_FAITHFUL:
        return GATE_FAITHFUL
    if err <= GATE_ADEQUATE:
        return GATE_ADEQUATE
    return None


def rel_fro(x: Any, ref: Any) -> float:
    """||x - ref||_F / ||ref||_F; 0 when both are exactly zero, infinity when only the reference is."""
    import numpy as np

    x = np.asarray(x, dtype=float)
    ref = np.asarray(ref, dtype=float)
    denominator = float(np.linalg.norm(ref))
    numerator = float(np.linalg.norm(x - ref))
    if denominator == 0.0:
        return 0.0 if numerator == 0.0 else math.inf
    return numerator / denominator


def n3_quantity(abar: Any, bbar: Any, abar_ref: Any, bbar_ref: Any) -> dict[str, Any]:
    """N3's graded quantity: max(rel(Abar), rel(Bbar)), or the step's action where Abar underflows."""
    import numpy as np

    abar_ref = np.asarray(abar_ref, dtype=float)
    bbar_ref = np.asarray(bbar_ref, dtype=float).reshape(-1, 1)
    abar = np.asarray(abar, dtype=float)
    bbar = np.asarray(bbar, dtype=float).reshape(-1, 1)
    rel_a = rel_fro(abar, abar_ref)
    rel_b = rel_fro(bbar, bbar_ref)
    rel_action = rel_fro(np.hstack([abar, bbar]), np.hstack([abar_ref, bbar_ref]))
    underflows = float(np.linalg.norm(abar_ref)) < UNDERFLOW_RATIO * float(np.linalg.norm(bbar_ref))
    graded = rel_action if underflows else max(rel_a, rel_b)
    return {"rel_Abar": rel_a, "rel_Bbar": rel_b, "rel_action": rel_action, "abar_underflows": bool(underflows), "graded": graded, "grade": grade(graded)}


# --------------------------------------------------------------------------------------------------------------------
# equation (2), written from the paper (integer arithmetic)
# --------------------------------------------------------------------------------------------------------------------


def eq2_integer(d: int) -> tuple[list[list[int]], list[int]]:
    """Equation (2) of Voelker, Kajic and Eliasmith (2019): a_ij = (2i + 1) * (-1 if i < j else (-1)^(i - j + 1)),
    b_i = (2i + 1) (-1)^i, for i, j in 0..d-1; exact Python integers."""
    a = [[(2 * i + 1) * (-1 if i < j else (-1) ** (i - j + 1)) for j in range(d)] for i in range(d)]
    b = [(2 * i + 1) * (-1) ** i for i in range(d)]
    return a, b


def eq2_matrices(d: int) -> tuple[Any, Any]:
    """Equation (2) as float64 arrays (every entry an integer, so exact): A (d, d), B (d, 1)."""
    import numpy as np

    a, b = eq2_integer(d)
    return np.array(a, dtype=np.float64), np.array(b, dtype=np.float64).reshape(d, 1)


# --------------------------------------------------------------------------------------------------------------------
# the reference environments
# --------------------------------------------------------------------------------------------------------------------


def venv_python(name: str) -> Path:
    return VENVS / name / "bin" / "python"


def reference_env(venv: Path) -> dict[str, str]:
    """One thread for every library, no GPU, every cache and config in this line's sandbox (as the env record's smoke
    tests ran)."""
    home = SANDBOX / "home"
    tmp = SANDBOX / "tmp"
    for path in (home, tmp):
        path.mkdir(parents=True, exist_ok=True)
    env = {
        "PATH": f"{venv / 'bin'}:/usr/bin:/bin",
        "HOME": str(home),
        "TMPDIR": str(tmp),
        "LANG": "C.UTF-8",
        "XDG_CACHE_HOME": str(home / ".cache"),
        "XDG_CONFIG_HOME": str(home / ".config"),
        "XDG_DATA_HOME": str(home / ".local" / "share"),
        "PYTHONDONTWRITEBYTECODE": "1",
        "TF_CPP_MIN_LOG_LEVEL": "2",
        "TF_ENABLE_ONEDNN_OPTS": "0",
        "CUDA_VISIBLE_DEVICES": "-1",
        "KERAS_HOME": str(home / ".keras"),
        "TORCH_HOME": str(home / ".torch"),
        "MPLCONFIGDIR": str(home / ".matplotlib"),
    }
    env.update({var: "1" for var in THREAD_VARS})
    return env


def run_reference(name: str, code: str, args: list[str], timeout: int = 3600) -> dict[str, Any]:
    """Run ``code`` under reference ``name``'s own interpreter (-I -B), cwd the sandbox; it prints one JSON object last.

    Raises when the process fails or prints no JSON object."""
    python = venv_python(name)
    if not python.exists():
        raise CompareError(f"no interpreter for {name} at {rel(python)}")
    started = time.perf_counter()
    proc = subprocess.run([str(python), "-I", "-B", "-c", code, *args], cwd=SANDBOX, env=reference_env(VENVS / name), capture_output=True, text=True, timeout=timeout, check=False)
    lines = [line for line in proc.stdout.splitlines() if line.startswith("{")]
    if proc.returncode != 0 or not lines:
        tail = "\n".join(proc.stderr.strip().splitlines()[-25:])
        raise CompareError(f"{name} failed (returncode {proc.returncode}):\n{tail}")
    result = json.loads(lines[-1])
    result["_wall_seconds"] = time.perf_counter() - started
    return result


VERSIONS_SNIPPET = (
    "import importlib.metadata as md, json, platform, sys\n"
    "names = sys.argv[1:]\n"
    "out = {'python': platform.python_version(), 'executable_prefix': sys.prefix, 'versions': {}}\n"
    "for n in names:\n"
    "    try:\n"
    "        out['versions'][n] = md.version(n)\n"
    "    except md.PackageNotFoundError:\n"
    "        out['versions'][n] = None\n"
    "print(json.dumps(out))\n"
)


def reference_record(name: str, packages: list[str]) -> dict[str, Any]:
    """The reference environment as its own interpreter reports it, checked against environments.json."""
    record = read_json(ENV_RECORD)["environments"][name]
    live = run_reference(name, VERSIONS_SNIPPET, packages, timeout=300)
    recorded = {k: v for k, v in record["packages"].items()}
    mismatches = []
    for pkg, version in live["versions"].items():
        key = pkg.lower().replace("_", "-")
        if recorded.get(key) != version:
            mismatches.append(f"{pkg}: live {version}, recorded {recorded.get(key)}")
    if live["python"] != record["python"]["version"]:
        mismatches.append(f"python: live {live['python']}, recorded {record['python']['version']}")
    if mismatches:
        raise CompareError(f"{name} differs from {rel(ENV_RECORD)}: {mismatches}")
    return {
        "name": name,
        "ref": record.get("ref"),
        "venv": record["venv"],
        "python": live["python"],
        "versions": live["versions"],
        "freeze_file": record["freeze_file"],
        "freeze_sha256": record["freeze_sha256"],
        "record": rel(ENV_RECORD),
        "record_sha256": sha256_file(ENV_RECORD),
        "thread_env": {var: "1" for var in THREAD_VARS},
        "flags": ["-I", "-B"],
    }


def save_npz(path: Path, **arrays: Any) -> str:
    """Save arrays for a reference process (no pickles); return the file's sha256."""
    import numpy as np

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as fh:
        np.savez(fh, **arrays)
    return sha256_file(path)


def load_npz(path: Path) -> dict[str, Any]:
    import numpy as np

    with np.load(path, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


# --------------------------------------------------------------------------------------------------------------------
# K5 (written by another agent): used only when its SHA256SUMS exists and every sum checks
# --------------------------------------------------------------------------------------------------------------------


def k5_status() -> dict[str, Any]:
    sums = K5_DIR / "SHA256SUMS"
    out: dict[str, Any] = {"checked_utc": utc_now(), "sums_file": rel(sums), "present": sums.is_file(), "script": rel(K5_SCRIPT), "script_present": K5_SCRIPT.is_file()}
    if not sums.is_file():
        out["usable"] = False
        out["reason"] = "SHA256SUMS does not exist"
        return out
    problems = []
    entries = []
    with open(sums, encoding="utf-8") as fh:
        for line in fh.read().splitlines():
            if not line.strip():
                continue
            digest, name = line.split(maxsplit=1)
            name = name.lstrip("*")
            target = (K5_DIR / name) if not Path(name).is_absolute() else Path(name)
            if not target.is_file():
                target = REPO / name
            ok = target.is_file() and sha256_file(target) == digest
            entries.append({"file": rel(target) if target.exists() else name, "sha256": digest, "ok": ok})
            if not ok:
                problems.append(name)
    out["entries"] = entries
    out["usable"] = not problems and bool(entries)
    out["reason"] = "every sum checks" if out["usable"] else f"sums fail for {problems}" if problems else "SHA256SUMS lists no file"
    out["sums_sha256"] = sha256_file(sums)
    return out


# --------------------------------------------------------------------------------------------------------------------
# the output record
# --------------------------------------------------------------------------------------------------------------------


def provenance(script_path: str | Path, activate_record: dict[str, Any] | None, references: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "created_utc": utc_now(),
        "script": script_identity(script_path),
        "common_module": {"path": rel(__file__), "sha256": COMMON_SHA256},
        "prereg": check_prereg(),
        "decision_rules": decision_rules_identity(),
        "pinned_environment": activate_record,
        "references": references,
        "interpreter": {"executable": sys.executable, "version": sys.version.split()[0], "flags": {"isolated": sys.flags.isolated, "dont_write_bytecode": sys.flags.dont_write_bytecode}},
        "pythondontwritebytecode": os.environ.get("PYTHONDONTWRITEBYTECODE"),
    }


def write_sums() -> Path:
    """SHA256SUMS of every file in the comparisons directory (itself excluded)."""
    lines = [f"{sha256_file(p)}  {p.name}" for p in sorted(OUT.iterdir()) if p.is_file() and p.name != "SHA256SUMS"]
    target = OUT / "SHA256SUMS"
    with open(target, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return target


def main(argv: list[str]) -> int:
    check_prereg()
    if argv[:1] == ["sums"]:
        target = write_sums()
        with open(target, encoding="utf-8") as fh:
            count = len(fh.read().splitlines())
        print(f"wrote {rel(target)} ({count} files)")
        return 0
    if argv[:1] == ["k5"]:
        print(json.dumps(k5_status(), indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
