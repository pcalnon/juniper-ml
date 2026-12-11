#!/usr/bin/env python3
"""Session 22: does juniper-ml#2790 (merged 2026-12-04) kill ruling 53's lock mutants on main?

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 22)
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- written and run by session 22 from tmp/flood4/session22/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session22/STATE_S22.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md

Ruling 53's code lens (tmp/flood4/session21/val/r53-code/findings.txt, NIT-2) found that mutant N3 (cancel_round()'s
release moved after the coordinator lock) and the same move in ruling 50's submit_tasks release survive the whole
service-core suite. #2790's test file (tests/test_release_holds_the_coordinator_lock.py) says it pins both. This copies
main's juniper-service-core to a scratch dir (never the checkout), applies each mutant there, and runs #2790's file and
the whole suite.

Usage: python3 n3_mutants_on_main.py <repo_root> <scratch_dir>
"""
import shutil
import subprocess
import sys
from pathlib import Path

repo = Path(sys.argv[1]).resolve()
scratch = Path(sys.argv[2]).resolve()
if scratch.exists():
    shutil.rmtree(scratch)
shutil.copytree(repo / "juniper-service-core", scratch / "juniper-service-core", ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
pkg = scratch / "juniper-service-core"
coord = pkg / "juniper_service_core" / "workers" / "coordinator.py"
orig = coord.read_text()

CANCEL_RELEASE = "            for worker_id in busy_worker_ids:\n                self._registry.complete_task(worker_id, success=False)\n            logger.info(\"Current round cancelled\")\n"
CANCEL_AFTER = "            logger.info(\"Current round cancelled\")\n        for worker_id in busy_worker_ids:\n            self._registry.complete_task(worker_id, success=False)\n"
SUBMIT_RELEASE = "            for stale_worker_id in busy_worker_ids:\n                self._registry.complete_task(stale_worker_id, success=False)\n\n            self._current_round_id = round_id\n"
SUBMIT_TAIL = "            self._completed_task_ids.clear()\n"

MUTANTS = {
    "N3_cancel_release_after_lock": [(CANCEL_RELEASE, CANCEL_AFTER)],
}


def apply(text, subs):
    for old, new in subs:
        assert text.count(old) == 1, f"anchor occurs {text.count(old)} times: {old[:60]!r}"
        text = text.replace(old, new)
    return text


# submit_tasks: move its release to just after its `with self._lock:` block ends. Find the block's end: the first
# line after SUBMIT_RELEASE's position that is indented at 8 spaces (method body level) and is not blank.
i = orig.index(SUBMIT_RELEASE)
lines_after = orig[i + len(SUBMIT_RELEASE):].split("\n")
offset = i + len(SUBMIT_RELEASE)
pos = offset
for ln in lines_after:
    if ln.startswith("        ") and not ln.startswith("         ") and ln.strip():
        break
    pos += len(ln) + 1
mut_submit = orig[:i] + "            self._current_round_id = round_id\n" + orig[i + len(SUBMIT_RELEASE):pos] + "        for stale_worker_id in busy_worker_ids:\n            self._registry.complete_task(stale_worker_id, success=False)\n" + orig[pos:]

env_py = sys.executable
# The env has juniper-service-core installed EDITABLE from the primary checkout; PYTHONPATH puts the scratch copy first.
import os  # noqa: E402

ENV = dict(os.environ, PYTHONPATH=str(pkg))


def run(args):
    cp = subprocess.run([env_py, "-m", "pytest", "-q", "-p", "no:cacheprovider", *args], cwd=pkg, capture_output=True, text=True, env=ENV)
    tail = [ln for ln in cp.stdout.strip().splitlines() if ln.strip()][-1:] or [""]
    return cp.returncode, tail[0]


probe = subprocess.run([env_py, "-c", "import juniper_service_core; print(juniper_service_core.__file__)"], cwd=pkg, capture_output=True, text=True, env=ENV).stdout.strip()
print("imports:", probe)
assert probe.startswith(str(pkg)), "the scratch copy is not the one imported"
rc, t = run(["tests/test_release_holds_the_coordinator_lock.py"])
print(f"control (main, unmutated): #2790 file rc={rc} {t}")
try:
    for name, text in [("N3_cancel_release_after_lock", apply(orig, MUTANTS["N3_cancel_release_after_lock"])), ("R50_submit_release_after_lock", mut_submit)]:
        coord.write_text(text)
        cp = subprocess.run([env_py, "-c", f"import ast,sys; ast.parse(open({str(coord)!r}).read())"], capture_output=True, text=True)
        if cp.returncode:
            print(name, "DOES NOT PARSE", cp.stderr[-300:])
            continue
        rc1, t1 = run(["tests/test_release_holds_the_coordinator_lock.py"])
        rc2, t2 = run(["tests"])
        print(f"{name}: #2790 file rc={rc1} {t1} | whole suite rc={rc2} {t2}")
finally:
    coord.write_text(orig)
print("restored:", coord.read_text() == orig)
