#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_pr2360_run_regression_step_local.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run ci.yml's "Run Python regression tests" step locally, one command at a time, past failures.

Project:    juniper-ml
Author:     Paul Calnon (authored via Claude Code)
Created:    2026-11-12
Status:     single-use (juniper-ml#2360's landing; the canopy E2E arc's Phase 16 round 34 orchestration)

CI runs the step under ``bash -e``, so it stops at the first failing suite and the suites after it
never run. On #2360's head ``3aa722c0`` that was the second of 236 commands
(``tests/test_claude_interactive.py``), so no later suite had run on that head. This runs every
``python3 -m unittest`` command of the step, in the step's order, and keeps going after a failure.

It reads the step's text from the workflow file itself (PyYAML), never from a copied list.

Usage:
    python3 -B run_regression_step_local.py <checkout> <out-dir> [--only N[,N...]]

Prints one line per command (index, exit status, seconds, the command) and a summary; writes each
command's combined output to ``<out-dir>/NNN.log``. Exit status 1 if any command failed.

Scope note: nothing is counted with grep or find here; the commands come from one named file.
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

import yaml

STEP_NAME = "Run Python regression tests"
COMMAND_PREFIX = "python3 -m unittest "


def step_commands(workflow: Path) -> list[str]:
    """The step's ``python3 -m unittest`` commands, backslash continuations joined, in order."""
    data = yaml.safe_load(workflow.read_text(encoding="utf-8"))
    runs = [step["run"] for job in data["jobs"].values() for step in job.get("steps", []) if step.get("name") == STEP_NAME]
    if len(runs) != 1:
        raise SystemExit(f"expected one step named {STEP_NAME!r}, found {len(runs)}")
    commands: list[str] = []
    pending = ""
    for raw in runs[0].splitlines():
        line = raw.strip()
        if pending:
            line = pending + " " + line
            pending = ""
        if line.endswith("\\"):
            pending = line[:-1].rstrip()
            continue
        if line.startswith(COMMAND_PREFIX):
            commands.append(line)
    if pending:
        raise SystemExit("the step ends inside a continued line")
    return commands


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    checkout = Path(argv[1]).resolve()
    out_dir = Path(argv[2]).resolve()
    only: set[int] | None = None
    if len(argv) >= 5 and argv[3] == "--only":
        only = {int(part) for part in argv[4].split(",")}
    out_dir.mkdir(parents=True, exist_ok=True)
    commands = step_commands(checkout / ".github" / "workflows" / "ci.yml")
    print(f"commands: {len(commands)}", flush=True)
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    failed: list[int] = []
    started = time.monotonic()
    for index, command in enumerate(commands, start=1):
        if only is not None and index not in only:
            continue
        t0 = time.monotonic()
        with (out_dir / f"{index:03d}.log").open("w", encoding="utf-8") as log:
            log.write(f"$ {command}\n")
            log.flush()
            proc = subprocess.run(["bash", "-c", command], cwd=checkout, env=env, stdout=log, stderr=subprocess.STDOUT, check=False)
        if proc.returncode != 0:
            failed.append(index)
        print(f"{index:03d} rc={proc.returncode} {time.monotonic() - t0:7.1f}s {command}", flush=True)
    print(f"done: {len(commands) if only is None else len(only)} run, {len(failed)} failed {failed}, {time.monotonic() - started:.0f}s", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
