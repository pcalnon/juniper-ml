#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p_dryrun_pin.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B probe: does the push script's --dry-run list a group's paths once the branch has left --base?

Usage: p_dryrun_pin.py <dir holding copies of util/push_signed_commit.py and util/open_signed_pr.py> <stub gh dir>

Runs `push_signed_commit.main` in --dry-run, as util/ad-hoc/2026-09-24_push_phase9_signed_groups.py does for each group
(`:113-119`: `--expected-head` is `head`, which a dry run never advances from `args.base`, `:107`), against a stub `gh`
that reports the branch head, twice: with the branch at the pinned head, and with it moved on. No network: the stub
answers two reads and refuses every other call.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

BASE = "f694a450" + "0" * 32  # a full-length stand-in for --base
MOVED = "1" * 40


def main() -> int:
    scripts, stub = sys.argv[1:3]
    sys.path.insert(0, scripts)
    os.environ["PATH"] = str(Path(stub).resolve()) + os.pathsep + os.environ["PATH"]
    import push_signed_commit as psc  # noqa: E402

    probe = Path(scripts) / "push_signed_commit.py"
    argv = ["--repo", "juniper-ml", "--branch", "docs/canopy-e2e-phase16", "--expected-head", BASE, "--message", "probe, signed upload 1/1 -- 1 files", "--add", f"{probe}:util/push_signed_commit.py", "--dry-run"]
    for label, head in (("branch still at --base", BASE), ("branch moved on (a group has landed)", MOVED)):
        os.environ["STUB_HEAD"] = head
        print(f"== {label}")
        sys.stdout.flush()
        rc = psc.main(list(argv))
        sys.stdout.flush()
        sys.stderr.flush()
        print(f"   exit {rc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
