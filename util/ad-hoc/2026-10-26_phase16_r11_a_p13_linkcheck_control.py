#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_linkcheck_control.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-10-26 by hand for gate G5 (decision D12): line 30's TMPDIR value derives from Path.home() (the rewrite tool refuses a dict literal); as archived it read "TMPDIR": "<home>/Development/python/Juniper/juniper-ml/tmp".
"""Lane 16P-R11A probe 13: the link-check reason, behaviourally, on a clean extraction of 6a098df8.

Extracts ``tars/full_6a098df8.tar`` into ``full6a/`` (a full-tree copy, as the owner's ``tmp/`` ruling allows), then runs
the freeze's own ``juniper_doc_tools.cli`` from that extraction with the hook's arguments (``.pre-commit-config.yaml:
264-284``, no paths, as ``pass_filenames: false`` gives it), from the extraction's root:
  1. as is: expect a pass, and a file count;
  2. with a ``tmp/`` holding a copy of one note (its relative links now break): expect a failure, which shows the
     walk reaches ``tmp/``;
  3. the same with ``--exclude tmp``: expect a pass.
The planted ``tmp/`` is removed afterwards.
"""

import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FULL = HERE / "full6a"
HOOK_ARGS = ["--exclude", "templates", "--exclude", "history", "--exclude", "legacy", "--exclude", "pull_requests", "--exclude", "releases", "--exclude", "analysis", "--exclude", "fixes", "--exclude", "development", "--exclude", "CHANGELOG.md", "--cross-repo", "skip"]


def run(extra):
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": str(FULL / "juniper-doc-tools"), "HOME": str(Path.home()), "TMPDIR": str(Path.home() / "Development/python/Juniper/juniper-ml/tmp")}
    r = subprocess.run([sys.executable, "-B", "-m", "juniper_doc_tools.cli", *HOOK_ARGS, *extra], cwd=FULL, env=env, capture_output=True, text=True, check=False)
    scanned = [ln for ln in r.stdout.splitlines() if ln.startswith("Scanning ") or "broken link" in ln or ln.startswith("All links") or ln.startswith("PASSED") or ln.startswith("FAILED") or ln.startswith("FOUND")]
    return r.returncode, scanned


def main():
    if not FULL.exists():
        FULL.mkdir()
        with tarfile.open(HERE / "tars" / "full_6a098df8.tar") as tf:
            tf.extractall(FULL, filter="data")
    print("1. as is:", run([]))
    plant = FULL / "tmp" / "phase16-round11" / "lane-control"
    plant.mkdir(parents=True, exist_ok=True)
    src = FULL / "notes" / "JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
    print("   planted file's ../ links:", sum(1 for _ in __import__("re").finditer(r"\]\(\.\./[^)]+\)", src.read_text(encoding="utf-8"))))
    shutil.copy(src, plant / src.name)
    rc, out = run([])
    print("2. with a planted tmp/ copy:", rc, out[:3])
    print("3. with --exclude tmp:", run(["--exclude", "tmp"]))
    shutil.rmtree(FULL / "tmp")
    return 0


if __name__ == "__main__":
    sys.exit(main())
