#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-26
# Status      : ad-hoc — a Phase 16 orchestrator gate helper; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Run pre-commit over every path a Phase 16 round's PR changes, keep its full output, and print each hook's status.

Rounds 5 to 7 each wrote this as ``r<N>_precommit.py`` in the orchestrator's tmpfs scratchpad with its paths written
in, and none was archived. From round 8 the scratch is the worktree's gitignored ``tmp/`` (the owner's 2026-10-26
directive that no file be written under ``/tmp``), and this archived form takes its paths as arguments:

    TMPDIR=<repo>/tmp python3 util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py \\
        --paths <file of paths, one per line> --out <full output file> [--pre-commit /opt/miniforge3/bin/pre-commit]

The path list is ``git diff --cached --name-only f694a450`` after ``git add -A``, because that ``diff`` lists no
untracked file (``--files`` itself checks paths as given; only ``--all-files`` reads ``git ls-files``), and because the
gitleaks hook scans only the staged diff (``.pre-commit-config.yaml:312-326``; round 10, Lane 16P-R10B). A hook's fix
lands in the working tree, not the index, so re-add and re-run after one. Exit status is pre-commit's.

Set ``SKIP=juniper-check-doc-links`` and run the link checker separately with the hook's arguments
(``.pre-commit-config.yaml:264-284``) and ``--exclude tmp``: the hook is given no paths and walks the whole tree
(``pass_filenames: false``, ``:285``; ``juniper-doc-tools/juniper_doc_tools/cli.py:91``, ``:95``;
``check_doc_links.py:191``), so the lanes' scratch under ``tmp/`` fails it. Round 8's run did so (round 9, Lanes
16P-R9A and 16P-R9B; rounds 10 and 11, Lanes 16P-R10A and 16P-R11A).
"""

import argparse
import subprocess  # nosec B404 -- runs pre-commit with a fixed argv
import sys
from pathlib import Path

STATUS_ENDINGS = ("Passed", "Failed", "Skipped")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--paths", required=True, help="a file of repository paths, one per line")
    ap.add_argument("--out", required=True, help="where to write pre-commit's full output")
    ap.add_argument("--pre-commit", default="pre-commit", help="the pre-commit executable (a PATH shim can be broken)")
    args = ap.parse_args()
    paths = [p for p in Path(args.paths).read_text(encoding="utf-8").splitlines() if p.strip()]
    run = subprocess.run([args.pre_commit, "run", "--files", *paths], capture_output=True, text=True, check=False)  # nosec B603
    output = run.stdout + run.stderr
    Path(args.out).write_text(output, encoding="utf-8")
    print(f"paths {len(paths)} exit {run.returncode}")
    for line in output.splitlines():
        if line.rstrip().endswith(STATUS_ENDINGS) or "files were modified" in line or line.startswith("- "):
            print(line)
    return run.returncode


if __name__ == "__main__":
    sys.exit(main())
