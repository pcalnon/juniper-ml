# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p18_marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 18: do any of round 22's 68 paths at 7be65215 (or round 21's four reports/ files) hold one of
detect-private-key's ten markers (pre-commit-hooks v6.0.0) whole? The markers are built by concatenation so this file
never holds one whole. Never prints a marker; prints only file names and marker indexes.
    python3 p18_marker_scan.py
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
B = "BEG" + "IN "
PK = " PRIV" + "ATE KEY"
MARKERS = [
    (B + "RSA" + PK).encode(),
    (B + "DSA" + PK).encode(),
    (B + "EC" + PK).encode(),
    (B + "OPENSSH" + PK).encode(),
    (B + PK.strip()).encode(),
    ("PuTTY-User-" + "Key-File-2").encode(),
    (B + "SSH2 ENCRYPTED" + PK).encode(),
    (B + "PGP" + PK + " BLOCK").encode(),
    (B + "ENCRYPTED" + PK).encode(),
    (B + "OpenVPN Static" + " key V1").encode(),
]
# check the reconstruction against the cached hook without printing either
cached = Path.home() / ".cache/pre-commit/repoq1ups93q/pre_commit_hooks/detect_private_key.py"
src = cached.read_bytes()
print(f"all ten rebuilt markers occur in the cached hook: {all(m in src for m in MARKERS)}; count {len(MARKERS)}")

ROOTS = [HERE / "frozen7", HERE / "adhoc7", HERE / "x68"]
paths = [ln.strip() for ln in (HERE / "r22_paths68.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
extra = [
    "reports/e2e-canopy-2026-09-02/consensus/2026-10-30_validator_reports_phase16_port_round21.md",
    "reports/e2e-canopy-2026-09-02/drafts/lane16PR21A_phase16_port_brief.md",
    "reports/e2e-canopy-2026-09-02/drafts/lane16PR21B_phase16_port_brief.md",
    "reports/e2e-canopy-2026-09-02/drafts/lane16PR21_common_brief.md",
]
found, seen = [], 0
for rel in paths + extra:
    f = next((r / rel for r in ROOTS if (r / rel).is_file()), None)
    if f is None:
        print(f"missing: {rel}")
        continue
    seen += 1
    data = f.read_bytes()
    hits = [k for k, m in enumerate(MARKERS) if m in data]
    if hits:
        found.append((rel, hits))
print(f"scanned {seen} files ({len(paths)} of round 22's paths and round 21's four reports/ files)")
print(f"files holding a whole marker: {found if found else 'none'}")
