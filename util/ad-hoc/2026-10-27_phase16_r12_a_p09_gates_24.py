#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_gates_24.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p09: gates on round 11's 21 archived probes and round 10's 3 orchestrator scripts at 4dcd0cd7.

- G5: lines holding the home-directory needle (the G5 rewrite tool's own NEEDLE, built from parts there);
- the ``detect-private-key`` hook's ten markers, each built here by concatenation so this file holds none whole;
- e-mail shapes, by the archiver's own ``emails()`` (noreply and dash callback ids excepted);
- the G5 tool's change list for ``r11_a_p06`` (its ``rewrite()`` of the archived text after ``reverse()``).
Prints counts and file names only.

Usage: python3 p09_gates_24.py
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


G5 = load("g5_real9", HERE / "tools" / "real" / "2026-10-24_phase16_home_path_literal_rewrite.py")
ARCH = load("arch_real9", HERE / "tools" / "real" / "2026-10-24_archive_phase16_lane_probes.py")
B = "BEGIN "
MARKERS = [B + "RSA PRIVATE KEY", B + "DSA PRIVATE KEY", B + "EC PRIVATE KEY", B + "OPENSSH PRIVATE KEY", B + "PRIVATE KEY",
           "PuTTY-User-Key-" + "File-2", B + "SSH2 ENCRYPTED PRIVATE KEY", B + "PGP PRIVATE KEY BLOCK", B + "ENCRYPTED PRIVATE KEY",
           B + "OpenVPN Static key V1"]


def main():
    files = sorted(p for p in (HERE / "arch_all").glob("2026-10-26_phase16_r1[01]_*.py") if "_r10_a_" not in p.name and "_r10_b_" not in p.name)
    print(f"files: {len(files)}")
    g5 = {p.name: sum(1 for ln in p.read_text(encoding="utf-8").splitlines() if G5.NEEDLE in ln) for p in files}
    mk = {p.name: [m for m in MARKERS if m in p.read_text(encoding="utf-8")] for p in files}
    em = {p.name: len(ARCH.emails(p.read_text(encoding="utf-8"))) for p in files}
    print(f"G5 needle lines: total {sum(g5.values())}; files with any: {[k for k, v in g5.items() if v]}")
    print(f"whole markers: files with any: {[k for k, v in mk.items() if v]}")
    print(f"email shapes: files with any: {[k for k, v in em.items() if v]}")
    p06 = next(p for p in files if "_r11_a_p06_" in p.name)
    text = p06.read_text(encoding="utf-8")
    orig = G5.reverse(text)
    new, changes = G5.rewrite(orig)
    kinds = [("marker" if c[2] == G5.MARKER.strip() else "import" if c[2] == G5.ADDED.strip() else "assignment") for c in changes]
    print(f"p06: rewrite(reverse(archived)) == archived: {new == text}; changes: {kinds}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
