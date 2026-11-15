#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE1/dryrun_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: returncode -> _returncode.
"""Fork E1 of Lane 16P-R34A: does the group push script's `--dry-run` list each group's paths once a group has landed?

Runs the REAL code of util/ad-hoc/2026-09-24_push_phase9_signed_groups.py and util/push_signed_commit.py (copies of
36ef1019's, placed in a scratch root that holds three small stand-in files), with every git and gh call stubbed: no
git, no GitHub, no network. Two cases, each `--dry-run`:
  A. the remote branch is at --base (before the first group lands);
  B. the remote branch has moved past --base (the resume h1025 describes).
Prints the script's own stdout and stderr and its exit code for each.

usage: dryrun_sim.py <scratch root holding util/ and the stand-in files>
"""
import contextlib
import importlib.util
import io
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
BASE = "f" * 40
MOVED = "a" * 40
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
FILES = ["a.txt", "b.txt", LEDGER]


def load():
    sys.path.insert(0, str(root / "util"))
    spec = importlib.util.spec_from_file_location("groups", root / "util" / "ad-hoc" / "2026-09-24_push_phase9_signed_groups.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_case(label, remote_head):
    mod = load()

    def fake_out(*argv):
        if argv[:2] == ("git", "status"):
            return ""
        if argv[:2] == ("git", "diff"):
            return "".join(f"A\t{f}\n" for f in FILES)
        if argv[:2] == ("gh", "api"):
            return remote_head + "\n"
        raise AssertionError(f"unexpected call {argv[:3]}")

    class Done:
        _returncode = 0

    real_run = subprocess.run

    def fake_run(argv, *a, **k):
        if list(argv[:2]) == ["git", "merge-base"]:
            return Done()
        raise AssertionError(f"unexpected subprocess {argv[:3]}")

    mod._out = fake_out
    mod.subprocess.run = fake_run
    mod.psc.default_branch = lambda owner, repo: "main"
    mod.psc.branch_head = lambda owner, repo, branch: remote_head
    out, err = io.StringIO(), io.StringIO()
    old_argv = sys.argv
    sys.argv = ["groups", "--base", BASE, "--branch", "docs/canopy-e2e-phase16", "--max-bytes", "10", "--dry-run"]
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = mod.main()
    finally:
        sys.argv = old_argv
        mod.subprocess.run = real_run
    print(f"=== case {label}: remote head {'== --base' if remote_head == BASE else 'moved past --base'}; exit {rc}")
    for ln in out.getvalue().splitlines():
        print("  out| " + ln.replace(str(root), "<root>")[:200])
    for ln in err.getvalue().splitlines():
        print("  err| " + ln.replace(str(root), "<root>")[:260])
    adds = sum(1 for ln in out.getvalue().splitlines() if ln.strip().startswith("add "))
    print(f"  paths listed (`add` lines): {adds} of {len(FILES)}")


run_case("A", BASE)
run_case("B", MOVED)
