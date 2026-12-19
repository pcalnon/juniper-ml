#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p01_replay_setup.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: set up a replay tree of round 2's seven files at 486e05ba, and (with --compare) compare the
replayed tree with the 5b6fdb57 blobs extracted to out/."""
import hashlib
import shutil
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
REPLAY = BASE / "replay"
MAP = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": ("ledger_486e.md", "ledger_5b6f.md"),
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": ("h1025_486e.md", "h1025_5b6f.md"),
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md": ("h1021_486e.md", "h1021_5b6f.md"),
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": ("hparent_486e.md", "hparent_5b6f.md"),
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md": ("hindex_486e.md", "hindex_5b6f.md"),
    "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md": ("evid_readme_486e.md", "evid_readme_5b6f.md"),
    "reports/e2e-canopy-2026-09-02/phase16-port/README.md": ("port_readme_486e.md", "port_readme_5b6f.md"),
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def setup():
    if REPLAY.exists():
        shutil.rmtree(REPLAY)
    for rel, (before, _after) in MAP.items():
        dst = REPLAY / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(OUT / before, dst)
    print("replay tree set up at", REPLAY)


def compare():
    ok = True
    for rel, (_before, after) in MAP.items():
        a = REPLAY / rel
        b = OUT / after
        same = a.read_bytes() == b.read_bytes()
        ok &= same
        print(("IDENTICAL " if same else "DIFFERS   ") + sha(a) + " " + sha(b) + " " + rel)
    print("ALL IDENTICAL" if ok else "SOME DIFFER")


if __name__ == "__main__":
    if "--compare" in sys.argv:
        compare()
    else:
        setup()
