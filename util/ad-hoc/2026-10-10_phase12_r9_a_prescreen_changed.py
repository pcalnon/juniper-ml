<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9A.qrbWIB/bin/prescreen_changed.py
# Written by Lane 12-R9A (measurement re-creation, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R9A: extract every .py path `git diff --name-only 2a69b817 2c7fdd57` lists (at 2c7fdd57) and prescreen them.

Writes the blobs under <scratch>/prescreen_tree/ (keeping repo paths), then runs the repo's prescreen (its 2c7fdd57
copy, in the scratch rebuild tree) on all of them in one call, and prints its summary and any alert lines.
"""
import subprocess
import sys
from pathlib import Path

<<<<<<< HEAD
<<<<<<< HEAD
WT = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
=======
WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
WT = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
S = Path(__file__).resolve().parent.parent
allp = (S / "changed_all.txt").read_text().split()
live = set((S / "changed_2a69_2c7.txt").read_text().split())
py = [p for p in allp if p.endswith(".py")]
print(f"paths {len(allp)}, deleted {len(set(allp) - live)}, .py {len(py)}, .py deleted {len([p for p in py if p not in live])}")
tree = S / "prescreen_tree"
files = []
for p in py:
    if p not in live:
        continue
    data = subprocess.run(["git", "-C", WT, "show", f"2c7fdd57:{p}"], capture_output=True, check=True).stdout
    dst = tree / p
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    files.append(str(dst))
r = subprocess.run([sys.executable, "-B", str(S / "rebuild/util/ad-hoc/2026-10-05_codeql_python_prescreen.py"), *files], capture_output=True, text=True)
lines = r.stdout.strip().splitlines()
print("\n".join(lines[-25:]))
print("exit", r.returncode, "stderr chars", len(r.stderr))
