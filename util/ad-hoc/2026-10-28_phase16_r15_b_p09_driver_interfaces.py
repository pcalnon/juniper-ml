#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15B (adversarial on round 14's changes: the baseline last under the armed auto-merge, the drivers' defaults, the trio's log copy, the ageing of the system temp directory, a restarted leg's log) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p09_driver_interfaces.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15B probe p09: the 34 util/ad-hoc scripts defaulting a path under the E2E run directory, at c5350c98.

For each: dated or undated; the kind of its default (run directory, or results / log / screenshot path); the
environment variables and flags it reads (os.environ.get / os.getenv / ${VAR:-...} / add_argument); every other line
naming a system temp root (a literal, tempfile, gettempdir, mkdtemp, TMPDIR); and how it uses RUN_DIR (pid files,
logs, results). Reads drv/files_c535.txt and drv/blobs_c535.bin (git cat-file --batch). No git, no network.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from catbatch import read_batch  # noqa: E402

TMPROOT = re.compile(r"(?<![\w.~$})\]/])/(?:var/|private/)?tmp(?![\w-])|tempfile|gettempdir|mkdtemp|mkstemp|TMPDIR")
ENV = re.compile(r"os\.environ\.get\(\s*[\"']([A-Z0-9_]+)|os\.getenv\(\s*[\"']([A-Z0-9_]+)|os\.environ\[[\"']([A-Z0-9_]+)|\$\{([A-Z0-9_]+):-|add_argument\(\s*[\"'](--[a-z0-9-]+)")
E2E = "juniper-" + "e2e"


def main():
    files = (HERE / "drv" / "files_c535.txt").read_text().split()
    lines = (HERE / "drv" / "oids_c535.txt").read_text().split()
    blobs = read_batch(HERE / "drv" / "blobs_c535.bin")
    for path, oid in zip(files, lines):
        text = blobs[oid].decode("utf-8", "replace")
        name = path.split("/")[-1]
        dated = bool(re.match(r"\d{4}-\d{2}-\d{2}_", name))
        reads = []
        for m in ENV.finditer(text):
            v = next(g for g in m.groups() if g)
            if v not in reads:
                reads.append(v)
        print(f"== {name} ({'dated' if dated else 'UNDATED'})")
        print(f"   reads: {', '.join(reads) if reads else '-'}")
        for i, ln in enumerate(text.splitlines(), 1):
            s = ln.strip()
            if E2E in s and TMPROOT.search(s):
                print(f"   DEFAULT {i}: {s[:150]}")
            elif TMPROOT.search(s) and not s.startswith("#") and "tmp-path-literal" not in s:
                print(f"   OTHER-TMP {i}: {s[:150]}")
        uses = [i for i, ln in enumerate(text.splitlines(), 1) if re.search(r"\bRUN_DIR\b", ln)]
        if uses:
            print(f"   RUN_DIR used at lines {uses[:14]}{' ...' if len(uses) > 14 else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
