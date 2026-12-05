# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/junctions.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: show the bytes around each section junction of the archive record and the ledger's
record junction, at 36f40700 (t36/) and 1067347f (t1067/), with line widths, so that the Round 31 section's and round
31's record's placement, spacing and termination can be compared with their neighbours'. Prints repr() of lines.

Usage: python3 -B junctions.py   (from this directory)
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
A = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"
LED = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"


def show(tag, path, around):
    raw = (HERE / tag / path).read_bytes()
    lines = raw.decode("utf-8").split("\n")
    print(f"== {tag} {path}: {len(raw)} bytes, ends with {raw[-3:]!r}, {len(lines)} split parts")
    for n in around:
        for k in range(max(1, n - 2), min(len(lines), n + 2) + 1):
            s = lines[k - 1]
            print(f"   {k:6d} ({len(s):3d}) {s[:90]!r}")
        print("   --")


def main():
    show("t36", A, [1174, 1263, 1330])
    show("t1067", A, [1263, 1336, 1433])
    t = (HERE / "t1067" / A).read_text(encoding="utf-8").split("\n")
    # the Round 30 section's and Round 31 section's line counts and their last lines
    print("Round 30 section at 1067347f ends at", next(k for k in range(1336, 0, -1) if t[k - 1].strip() and k < 1335))
    show("t36", LED, [16909])
    show("t1067", LED, [16926, 17121])


if __name__ == "__main__":
    main()
