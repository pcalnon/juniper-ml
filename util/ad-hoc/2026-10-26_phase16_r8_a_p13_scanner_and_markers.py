#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_scanner_and_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 13:
1. the archived email/secret scanner's EMAIL, HEXISH and SECRET patterns against the round-6/7 scratch form's,
   read from each file's AST (neither file is executed);
2. every file given, scanned for a whole detect-private-key marker (each marker built here from parts).

usage: p13_scanner_and_markers.py <scratch scanner> <archived scanner> <file> [<file> ...]
"""

import ast
import sys
from pathlib import Path

B = "BEGIN "
P = "PRIVATE " + "KEY"
MARKERS = [B + "RSA " + P, B + "DSA " + P, B + "EC " + P, B + "OPENSSH " + P, B + P, "PuTTY-User-" + "Key-File-2",
           B + "SSH2 ENCRYPTED " + P, B + "PGP " + P + " BLOCK", B + "ENCRYPTED " + P, B + "OpenVPN Static " + "key V1"]


def patterns(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            v = node.value
            if name in ("EMAIL", "HEXISH", "SECRET") and isinstance(v, ast.Call) and v.args and isinstance(v.args[0], ast.Constant):
                out[name] = v.args[0].value
    return out


def main():
    a, b = patterns(sys.argv[1]), patterns(sys.argv[2])
    for k in ("EMAIL", "HEXISH", "SECRET"):
        print(f"{k}: identical={a.get(k) == b.get(k)} (scratch len {len(a.get(k) or '')}, archived len {len(b.get(k) or '')})")
    hits = 0
    for f in sys.argv[3:]:
        text = Path(f).read_text(encoding="utf-8", errors="replace")
        for m in MARKERS:
            if m in text:
                hits += 1
                print(f"  WHOLE MARKER in {f}: {m[:9]}...")
    print(f"marker scan: {len(sys.argv) - 3} files, {hits} whole markers")


if __name__ == "__main__":
    sys.exit(main())
