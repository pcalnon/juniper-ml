"""Probe the three copies of cascor's ``Logger`` / ``CandidateUnit`` for the cascor#814 level defect, side by side.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-24
Status: ad-hoc -- investigation (cascor#814; the Juniper logging requirements note)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: cascor#814, cascor#573, notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md,
         prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-24_cascor-logging-requirements-and-model-copy-level-bug.md

The three copies
----------------
- ``wheel``: what a plain ``import candidate_unit`` loads in ``JuniperCascor1`` -- the PyPI ``juniper-cascor-model`` 0.1.0
  wheel in site-packages (no ``PYTHONPATH``). The editable ``juniper_cascor`` install does NOT win this import.
- ``pkg``:   ``juniper-cascor/juniper-cascor-model/`` on the checkout (``PYTHONPATH`` = that directory).
- ``src``:   ``juniper-cascor/src/`` on the checkout (``PYTHONPATH`` = that directory).

Every child prints the ``__file__`` it imported, so a probe that silently loaded the wrong copy is visible.

Safety
------
Every child sets ``JUNIPER_CASCOR_LOG_DIR`` to a fresh directory inside juniper-ml's own gitignored ``tmp`` directory, so nothing is appended to the
305 MB shared log inside the conda env. The driver records that file's size before and after and fails if it moved.
Timings are unprofiled wall clock (cProfile inflates the discarded path; the handoff's §4).

Usage
-----
    /opt/miniforge3/envs/JuniperCascor1/bin/python util/ad-hoc/2026-12-24_cascor_logger_three_copies_probe.py [--cascor <path>] [--json <out>]

Exit status: 0 probe ran; 2 the shared log grew, or a child failed.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[2]
SHARED_LOG = pathlib.Path(sys.prefix, "lib", f"python{sys.version_info.major}.{sys.version_info.minor}", "logs", "juniper_cascor.log")

CHILD = r'''
import contextlib, io, json, os, statistics, sys, time
out = {}
import numpy as np, torch
import candidate_unit.candidate_unit as cu
from log_config.logger import logger as L
Logger = L.Logger
out["candidate_unit_file"] = cu.__file__
out["logger_file"] = L.__file__
out["logging_file"] = Logger._logging_file
out["adapter_attrs_present"] = all(hasattr(Logger, a) for a in ("_level_logger_config", "_level_logger_name", "_log_level"))
out["attrs_at_import"] = [Logger._level_logger_config, Logger._level_logger_name, Logger._log_level, Logger.is_configured()]
out["is_valid_level('bogus')"] = Logger.is_valid_level(level="bogus")
mode = sys.argv[1]

def emitted(fn):
    sink = io.StringIO()
    with contextlib.redirect_stdout(sink):
        fn()
    return sink.getvalue().splitlines()

if mode == "env":  # JUNIPER_CASCOR_LOG_LEVEL=WARNING set by the driver before import
    lines = emitted(lambda: (Logger.info("probe-info"), Logger.warning("probe-warning")))
    out["env_WARNING_info_emitted"] = any("probe-info" in l for l in lines)
    out["env_WARNING_warning_emitted"] = any("probe-warning" in l for l in lines)
    print(json.dumps(out)); sys.exit(0)

if mode == "ro":  # JUNIPER_CASCOR_LOG_DIR names a directory the driver made read-only (a read-only root, or site-packages)
    try:
        lines = emitted(lambda: Logger.info("probe-ro"))
        out["ro_logdir_info"] = "returned, console line printed" if any("probe-ro" in l for l in lines) else "returned, nothing printed"
    except OSError as exc:
        out["ro_logdir_info"] = f"RAISED {type(exc).__name__}: {exc.strerror}"
    print(json.dumps(out)); sys.exit(0)

# 1. Class setter at runtime: Logger.set_level("ERROR") then info().
Logger.set_level("ERROR")
out["set_level_ERROR_info_emitted"] = any("probe-info" in l for l in emitted(lambda: Logger.info("probe-info")))
out["set_level_ERROR_isEnabledFor_INFO"] = Logger.isEnabledFor(level=Logger.getLevelNumber("INFO"))
Logger.set_level("INFO")

# 2. Per-object level: a bare unit built at WARNING, 5 epochs (the juniper-cambium session's bare_unit.py shape).
rng = np.random.default_rng(0)
x = torch.as_tensor(rng.standard_normal((200, 4)).astype(np.float32)); e = torch.as_tensor(rng.standard_normal((200, 1)).astype(np.float32))
np.random.seed(5); before = np.random.get_state()[1][:4].tolist(); os.environ.pop("PYTHONHASHSEED", None)
def bare(level, epochs=5, ctor_disp=10**9):
    u = cu.CandidateUnit(CandidateUnit__input_size=4, CandidateUnit__random_seed=9, CandidateUnit__log_level_name=level, CandidateUnit__display_frequency=ctor_disp)
    return u, emitted(lambda: u.train_detailed(x=x, epochs=epochs, residual_error=e, learning_rate=0.1, display_frequency=10**9))
sink = io.StringIO()
with contextlib.redirect_stdout(sink):
    u, train_lines = bare("WARNING")
all_lines = sink.getvalue().splitlines() + train_lines
out["unit_WARNING_5ep_INFO_lines"] = sum("[INFO]" in l for l in all_lines)
out["unit_WARNING_5ep_lines_total"] = len(all_lines)
out["reseeds_global_numpy"] = np.random.get_state()[1][:4].tolist() != before
out["sets_PYTHONHASHSEED"] = os.environ.get("PYTHONHASHSEED")

# 3. Is a unit's level per object? Build A at WARNING, then B at INFO, then train A.
with contextlib.redirect_stdout(io.StringIO()):
    a = cu.CandidateUnit(CandidateUnit__input_size=4, CandidateUnit__random_seed=9, CandidateUnit__log_level_name="WARNING", CandidateUnit__display_frequency=10**9)
    b = cu.CandidateUnit(CandidateUnit__input_size=4, CandidateUnit__random_seed=9, CandidateUnit__log_level_name="INFO", CandidateUnit__display_frequency=10**9)
    a_lines = emitted(lambda: a.train_detailed(x=x, epochs=3, residual_error=e, learning_rate=0.1, display_frequency=10**9))
out["unitA_WARNING_after_unitB_INFO_INFO_lines"] = sum("[INFO]" in l for l in a_lines)

# 4. train_detailed(display_frequency=) vs the constructor's: ctor 10, argument 10**9, level INFO, 30 epochs.
with contextlib.redirect_stdout(io.StringIO()):
    u2, disp_lines = bare("INFO", epochs=30, ctor_disp=10)
out["display_lines_ctor10_arg1e9_30ep"] = sum("Norm Output:" in l for l in disp_lines)  # _display_training_progress's INFO line

# 5. Wall clock per PASSING line and per FILTERED line, at two stack depths. Unprofiled; median of 3 bursts.
# The level is set through all three attributes plus set_level (what the juniper-cambium adapter does), because
# set_level alone does not filter in the wheel and pkg copies.
N = 100
def at_depth(d, fn):
    return at_depth(d - 1, fn) if d > 0 else fn()
def burst():
    for i in range(N):
        Logger.info("CandidateUnit: train: Forward pass: UUID: %s, epoch: %d", "21b20af5", i)
def time_burst(depth, level):
    Logger.set_level(level)
    Logger._level_logger_config = Logger.getLevelNumber(level); Logger._level_logger_name = level; Logger._log_level = level
    ts = []
    for _ in range(3):
        with contextlib.redirect_stdout(io.StringIO()):
            t = time.perf_counter(); at_depth(depth, burst); ts.append((time.perf_counter() - t) / N)
    return round(statistics.median(ts) * 1e6, 1)
for depth in (5, 60):
    out[f"us_per_passing_line_depth{depth}"] = time_burst(depth, "INFO")
    out[f"us_per_filtered_line_depth{depth}"] = time_burst(depth, "WARNING")
print(json.dumps(out))
'''


def run_child(python: str, copy: str, cascor: pathlib.Path, logdir: pathlib.Path, mode: str, child: pathlib.Path) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "JUNIPER_CASCOR_LOG_LEVEL", "CASCOR_LOG_LEVEL")}
    env["JUNIPER_CASCOR_LOG_DIR"] = str(logdir)
    if copy == "pkg":
        env["PYTHONPATH"] = str(cascor / "juniper-cascor-model")
    elif copy == "src":
        env["PYTHONPATH"] = str(cascor / "src")
    if mode == "env":
        env["JUNIPER_CASCOR_LOG_LEVEL"] = "WARNING"
    # The child runs from a real file, not ``-c``: a ``<string>`` frame sends the 0.1.0 logger's ``getouterframes``
    # down inspect's slow source-lookup path and inflates its per-line cost far beyond what a script or pytest sees.
    proc = subprocess.run([python, "-s", str(child), mode], env=env, cwd=str(logdir), capture_output=True, text=True, timeout=900)
    if proc.returncode != 0:
        raise RuntimeError(f"{copy}/{mode} failed:\n{proc.stderr[-3000:]}")
    return json.loads(proc.stdout.strip().splitlines()[-1])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cascor", type=pathlib.Path, default=REPO.parent / "juniper-cascor")
    ap.add_argument("--json", type=pathlib.Path)
    args = ap.parse_args()
    size_before = SHARED_LOG.stat().st_size if SHARED_LOG.exists() else None
    (REPO / "tmp").mkdir(exist_ok=True)
    results = {"shared_log": str(SHARED_LOG), "python": sys.executable, "cascor_head": subprocess.run(["git", "-C", str(args.cascor), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()}
    with tempfile.TemporaryDirectory(prefix="cascor-logger-probe-", dir=REPO / "tmp") as td:
        child = pathlib.Path(td, "child", "probe_child.py")  # its own directory: sys.path[0] for the child holds nothing else
        child.parent.mkdir()
        child.write_text(CHILD)
        for copy in ("wheel", "pkg", "src"):
            logdir = pathlib.Path(td, copy)
            logdir.mkdir()
            res = run_child(sys.executable, copy, args.cascor, logdir, "main", child)
            res.update({k: v for k, v in run_child(sys.executable, copy, args.cascor, logdir, "env", child).items() if k.startswith("env_")})
            rodir = pathlib.Path(td, f"{copy}-readonly")
            rodir.mkdir()
            rodir.chmod(0o555)
            try:
                res.update({k: v for k, v in run_child(sys.executable, copy, args.cascor, rodir, "ro", child).items() if k.startswith("ro_")})
            finally:
                rodir.chmod(0o755)
            res["log_file_written_under_probe_dir"] = res["logging_file"].startswith(td)
            results[copy] = res
    size_after = SHARED_LOG.stat().st_size if SHARED_LOG.exists() else None
    results["shared_log_size_before_after"] = [size_before, size_after]
    text = json.dumps(results, indent=2)
    print(text)
    if args.json:
        args.json.write_text(text + "\n")
    return 2 if size_before != size_after else 0


if __name__ == "__main__":
    sys.exit(main())
