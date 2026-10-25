<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R4A.B86lgL/bin/unarchived.py
# Written by Lane 12-R4A (measurement re-creation, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""List every .py in the round-3 lanes' scratch outside the archived set, and whether each is a byte copy of a repo
or canopy blob (at 3a929ce9 / 5996ef22 for juniper-ml; 25c5c887 / 4f69524b / tags for canopy) or of an archived probe."""
import hashlib
import subprocess
from pathlib import Path

SP = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad")
<<<<<<< HEAD
<<<<<<< HEAD
W = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
C = str(Path.home()) + "/Development/python/Juniper/juniper-canopy"
=======
W = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
C = "/home/pcalnon/Development/python/Juniper/juniper-canopy"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
W = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
C = str(Path.home() / "Development/python/Juniper/juniper-canopy")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
ARCH = {
    "lane12R3A.LICwzA": {f"bin/{n}" for n in ["cadence_periods.py", "census_peek.py", "cmp_archive.py", "cmp_replay.py", "extract.py", "handler_gate.py", "inflight.py", "inj_dump.py", "inj_summary.py", "prescreen_all.py", "req_window.py", "shape.py"]},
    "tmp.ARbJPNm0rf": {f"bin/{n}" for n in ["extract_probes.py", "inj.py", "periods.py", "reverse_r2_edits.py"]},
}


def blobs(repo, revs, pathspec):
    out = {}
    for rev in revs:
        ls = subprocess.run(["git", "-C", repo, "ls-tree", "-r", rev, "--", *pathspec], capture_output=True, text=True).stdout
        for line in ls.splitlines():
            meta, path = line.split("\t", 1)
            sha = meta.split()[2]
            out.setdefault(sha, f"{rev}:{path}")
    return out


def gitsha(b):
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


ml = blobs(W, ["3a929ce9", "5996ef22", "4dc1c917", "9d514232"], ["util", "notes", "reports/e2e-canopy-2026-09-02/pacer-merged-live"])
cn = blobs(C, ["25c5c887", "4f69524b", "v0.8.1", "v0.8.0", "v0.7.0", "v0.6.0"], ["src", "docs", "CHANGELOG.md"])
for lane, archived in ARCH.items():
    root = SP / lane
    for f in sorted(root.rglob("*.py")):
        rel = str(f.relative_to(root))
        if rel in archived:
            continue
        s = gitsha(f.read_bytes())
        where = ml.get(s) or cn.get(s) or "NOT A REPO/CANOPY BLOB"
        print(f"{lane}/{rel}: {where}")
