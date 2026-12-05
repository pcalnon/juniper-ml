#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_linkcheck.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p13: the hook's link check on a clean extraction, with and without ``--exclude tmp``.

Runs the freeze's own ``juniper_doc_tools.cli.main`` (copied from 4dcd0cd7 into tools/doctools/, not imported from
the extraction) with ``.pre-commit-config.yaml:264-284``'s arguments, ``--repo-root <extraction>``, and optionally
``--exclude tmp``. Prints the checker's own summary lines.

Usage: python3 p13_linkcheck.py <extraction dir> [--with-tmp-exclude]
"""

import contextlib
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "tools" / "doctools"))
from juniper_doc_tools.cli import main as cli_main  # noqa: E402

HOOK_ARGS = ["--exclude", "templates", "--exclude", "history", "--exclude", "legacy", "--exclude", "pull_requests", "--exclude", "releases",
             "--exclude", "analysis", "--exclude", "fixes", "--exclude", "development", "--exclude", "CHANGELOG.md", "--cross-repo", "skip"]


def main():
    root = Path(sys.argv[1]).resolve()
    args = HOOK_ARGS + ["--repo-root", str(root)]
    if "--with-tmp-exclude" in sys.argv[2:]:
        args += ["--exclude", "tmp"]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = cli_main(args)
    for line in buf.getvalue().splitlines():
        if line.startswith(("Scanning", "All links", "PASSED", "FAILED", "Cross-repo", "Excluding")) or "broken" in line.lower():
            print(line[:200])
    print(f"exit {rc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
