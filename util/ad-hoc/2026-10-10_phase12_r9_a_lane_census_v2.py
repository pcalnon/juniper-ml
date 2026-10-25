<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9A.qrbWIB/bin/lane_census_v2.py
# Written by Lane 12-R9A (measurement re-creation, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R9A: census every script file in the round-8 lane directories against known blobs.

Known = every blob in juniper-ml at the given commits, every blob in canopy at the given commits, and every file in
the given local directories (archiver rebuilds). A script whose blob is unknown is listed with its path, so a lane's
own script left out of the archive would show here. Read-only on every repo (git ls-tree only).
"""
import hashlib
import subprocess
import sys
from pathlib import Path

<<<<<<< HEAD
<<<<<<< HEAD
WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
CANOPY = str(Path.home()) + "/Development/python/Juniper/juniper-canopy"
=======
WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
CANOPY = "/home/pcalnon/Development/python/Juniper/juniper-canopy"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
CANOPY = str(Path.home() / "Development/python/Juniper/juniper-canopy")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
SCR = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad")
ML_REVS = ["2c7fdd57", "cb8f792c", "2df398ec", "edf8984a", "3e755469", "2a69b817"]
CANOPY_REVS = ["25c5c887", "4f69524b", "ce78e0de", "a1a0f13c"]
EXT = {".py", ".bash", ".sh", ".js", ".mjs"}


def blob(b: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


known = {}
for repo, revs in ((WT, ML_REVS), (CANOPY, CANOPY_REVS)):
    for rev in revs:
        out = subprocess.run(["git", "-C", repo, "ls-tree", "-r", rev], capture_output=True, text=True, check=True).stdout
        for line in out.splitlines():
            meta, path = line.split("\t", 1)
            known.setdefault(meta.split()[2], f"{Path(repo).name}@{rev}:{path}")
for d in sys.argv[1:]:
    for p in Path(d).rglob("*"):
        if p.is_file():
            known.setdefault(blob(p.read_bytes()), f"local:{p}")
for lane in ("lane12R8A.KEhEbh", "lane12R8B.h5n4yT"):
    root = SCR / lane
    files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in EXT)
    unknown = [p for p in files if blob(p.read_bytes()) not in known]
    print(f"{lane}: {len(files)} script files, {len(files) - len(unknown)} known blobs, {len(unknown)} unknown")
    for p in unknown:
        print("   UNKNOWN", p.relative_to(root))
    for p in files:
        if p.parent == root or p.parent.name == "bin":
            print("   top/bin", p.relative_to(root), "->", known.get(blob(p.read_bytes()), "UNKNOWN"))
