"""Ruling 53 builder: targeted mutants of the busy-worker refusal and the cancel_round() release.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 20)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- ran ruling 53's eleven targeted mutants and two equivalent ones on a dedicated copy; written by session 20's ruling-53 builder, promoted by session 21 when
        juniper-ml#2773 merged (ruling 53 in section 8 of notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session20/fix/r53/report.txt (the builder's report); util/ad-hoc/2026-12-03_flood4_s21_r53_recut.py

Each mutant is one exact text substitution (its anchor must occur exactly once) applied to the coordinator of a
DEDICATED copy, r53/sc_mut/ (a copy of r53/sc_copy/), never to sc_copy itself. For each mutant: the new test file
runs first, then the whole suite. The file is restored in a ``finally`` after every mutant, and at the end its
sha256 is checked against the original's and against sc_copy's.

RECOVERY KEY: the first line printed is the original coordinator's sha256. If this script is killed (SIGKILL, a
session limit) the ``finally`` does not run and sc_mut's coordinator may hold a mutant: compare its sha256 with that
line, and if they differ, copy sc_copy's coordinator.py over it. sc_copy is never written.

The two EQUIVALENT mutants at the end are run for the record; they are not expected to be killed (see each one's
reason).

Usage: python3 mutants.py [--interpreter PATH]
"""

from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

# Moved from tmp/flood4/session20/fix/r53/ into util/ad-hoc/ when ruling 53 landed (session 21); the build
# directory it reads and writes stays where the builder made it.
R53 = Path(__file__).resolve().parents[2] / "tmp" / "flood4" / "session20" / "fix" / "r53"
SC = R53 / "sc_copy"
MUT = R53 / "sc_mut"
COORD = Path("juniper_service_core/workers/coordinator.py")
NEW_FILE = "tests/test_coordinator_busy_refusal_and_cancel_release.py"

CAPTURE = "busy_worker_ids = [task.assigned_worker_id for task in self._pending_tasks.values() if task.assigned_worker_id is not None and not task.completed]"
REFUSAL = (
    "            if not self._registry.assign_task(worker_id, task_id):\n"
    "                self._unassigned_tasks.insert(0, task_id)\n"
    '                logger.debug("Refusing assignment of task %s to worker %s (busy or unregistered)", task.task_id, worker_id)\n'
    "                return None\n"
)
ASSIGN = "            # Assign to the worker (state mutation is generic; the wire encoding is injected).\n" "            task.assigned_worker_id = worker_id\n" "            task.dispatched_at = time.time()\n"
BUILD = "\n            msg, frames = self._protocol.build_assignment(task)\n"
CANCEL_CAPTURE_AND_DROP = f"            {CAPTURE}\n" "            self._pending_tasks.clear()\n" "            self._unassigned_tasks.clear()\n" "            self._results.clear()\n"
CANCEL_RELEASE = "            for worker_id in busy_worker_ids:\n" "                self._registry.complete_task(worker_id, success=False)\n"

# (id, what it does, anchor, replacement)
MUTANTS = [
    ("M1", "refusal re-queues the task at the BACK, not the front", "                self._unassigned_tasks.insert(0, task_id)\n", "                self._unassigned_tasks.append(task_id)\n"),
    ("M2", "refusal does not re-queue the task (it is lost)", "                self._unassigned_tasks.insert(0, task_id)\n", ""),
    ("M3", "cancel_round releases with success=True", CANCEL_RELEASE, CANCEL_RELEASE.replace("success=False", "success=True")),
    ("M4", "cancel_round releases only the first captured worker", CANCEL_RELEASE, CANCEL_RELEASE.replace("in busy_worker_ids:", "in busy_worker_ids[:1]:")),
    (
        "M5",
        "cancel_round captures the holders AFTER the drop",
        CANCEL_CAPTURE_AND_DROP,
        "            self._pending_tasks.clear()\n" "            self._unassigned_tasks.clear()\n" f"            {CAPTURE}\n" "            self._results.clear()\n",
    ),
    ("M6", "refusal checked AFTER the task is marked assigned (not undone)", REFUSAL + ASSIGN, ASSIGN + REFUSAL),
    ("M7", "refusal ignored (assign_task called, its False dropped: main's permissive dispatch)", "            if not self._registry.assign_task(worker_id, task_id):\n", "            if not (self._registry.assign_task(worker_id, task_id) or True):\n"),
    ("M8", "cancel_round releases nobody (main's cancel_round)", CANCEL_RELEASE, "            for worker_id in []:\n                self._registry.complete_task(worker_id, success=False)\n"),
    ("M9", "assignment built BEFORE the refusal check", REFUSAL + ASSIGN + BUILD, "            msg, frames = self._protocol.build_assignment(task)\n" + REFUSAL + ASSIGN + "\n"),
    ("M10", "refusal re-queues but does not return (assigns anyway)", "                return None\n            # Assign to the worker", "            # Assign to the worker"),
    ("M11", "cancel_round captures FINISHED tasks' workers instead of unfinished", CANCEL_CAPTURE_AND_DROP, CANCEL_CAPTURE_AND_DROP.replace("and not task.completed]", "and task.completed]")),
]
EQUIVALENT = [
    ("E1", "cancel_round's capture drops `not task.completed` (complete_task on an idle worker is a no-op, and a worker holding an unfinished task is captured anyway)", CANCEL_CAPTURE_AND_DROP, CANCEL_CAPTURE_AND_DROP.replace(" and not task.completed]", "]")),
    ("E2", "cancel_round's capture drops `assigned_worker_id is not None` (complete_task(None, ...) finds no registration and returns False)", CANCEL_CAPTURE_AND_DROP, CANCEL_CAPTURE_AND_DROP.replace("if task.assigned_worker_id is not None and not task.completed]", "if not task.completed]")),
]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(interpreter: str, args: list[str]) -> tuple[int, str]:
    # No "-q" here: the package's addopts already carry one, and a second suppresses the count line.
    proc = subprocess.run([interpreter, "-m", "pytest", *args, "-p", "no:cacheprovider", "-rf", "--tb=no"], cwd=MUT, capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def failed_names(out: str) -> list[str]:
    return sorted({m.group(1).split("::")[-1] for m in re.finditer(r"^FAILED (\S+)", out, re.MULTILINE)})


def tally(out: str) -> str:
    lines =[line for line in out.splitlines() if re.search(r"\d+ (passed|failed)", line)]
    return lines[-1].strip("= ") if lines else "?"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--interpreter", default=sys.executable)
    opts = parser.parse_args()

    if MUT.exists():
        shutil.rmtree(MUT)
    shutil.copytree(SC, MUT, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".coverage", "coverage.json"))
    target = MUT / COORD
    original = target.read_text()
    original_sha = sha(target)
    print(f"RECOVERY KEY: original coordinator sha256 {original_sha} ({target})")
    print(f"sc_copy coordinator sha256 {sha(SC / COORD)}")
    probe = subprocess.run([opts.interpreter, "-c", "import juniper_service_core; print(juniper_service_core.__file__)"], cwd=MUT, capture_output=True, text=True)
    print("import:", probe.stdout.strip())

    rc, out = run(opts.interpreter, [NEW_FILE])
    print(f"unmutated: new file rc={rc} ({tally(out)})")
    assert rc == 0, out

    rows = []
    try:
        for kind, group in (("targeted", MUTANTS), ("equivalent", EQUIVALENT)):
            for mid, what, anchor, repl in group:
                count = original.count(anchor)
                if count != 1:
                    print(f"{mid}: anchor occurs {count} times -- SKIPPED (fix the mutant)")
                    rows.append((mid, kind, what, "ANCHOR", "", "", ""))
                    continue
                target.write_text(original.replace(anchor, repl))
                rc_new, out_new = run(opts.interpreter, [NEW_FILE])
                rc_all, out_all = run(opts.interpreter, ["tests/"])
                target.write_text(original)
                killed_by = failed_names(out_new)
                verdict = "KILLED" if rc_new != 0 else "SURVIVES"
                rows.append((mid, kind, what, verdict, killed_by, tally(out_new), f"rc={rc_all}; {tally(out_all)}; failing: {failed_names(out_all)}"))
                print(f"{mid} [{kind}] {what}\n    new file: {verdict} ({tally(out_new)}) by {killed_by}\n    whole suite: rc={rc_all}; {tally(out_all)}; failing: {failed_names(out_all)}", flush=True)
    finally:
        target.write_text(original)
        restored = sha(target)
        print(f"RESTORED: sc_mut coordinator sha256 {restored} == original: {restored == original_sha}; == sc_copy's: {restored == sha(SC / COORD)}")

    targeted = [r for r in rows if r[1] == "targeted"]
    print(f"\nSUMMARY: {sum(r[3] == 'KILLED' for r in targeted)} of {len(targeted)} targeted mutants killed by the new file; equivalent: " + ", ".join(f"{r[0]} {r[3]}" for r in rows if r[1] == "equivalent"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
