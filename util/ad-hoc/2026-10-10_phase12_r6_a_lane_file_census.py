<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 6 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R6A.EYWGbA/scripts/lane_file_census.py
# Written by Lane 12-R6A (measurement re-creation, on round 5's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/unused-import: an import nothing reads is gone),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R6A: which .py files in the round-5 lanes' scratch dirs are NOT a blob in juniper-ml's or canopy's
object store (i.e. are the lane's own or modified copies), and which of those the archiver's --round 5 list omits."""
import hashlib
import os
import subprocess
from pathlib import Path

SCR = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad")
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
env = dict(os.environ, TMPDIR=str(SCR / "lane12R6A.EYWGbA"))
ARCHIVED = {
    "lane12R5A.a1GyI5": {"bin/cadence.py", "bin/extract_canopy.py", "bin/extract_ml.py", "bin/pair_run.py", "bin/prescreen_changed.py"},
    "lane12R5B.B29F57": {"cadence_stats.py", "census_props.py", "census_req.py", "extract.py", "extract2.py", "extract_canopy.py", "peek_cadence.py", "peek_census.py", "prescreen_r4.py", "replay.py", "triage_run.py"},
}


def blob(p: Path) -> str:
    d = p.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(d) + d).hexdigest()


def present(repo: str, shas: list[str]) -> set[str]:
    r = subprocess.run(["git", "-C", repo, "cat-file", "--batch-check"], input="\n".join(shas) + "\n", capture_output=True, text=True, env=env)
    return {ln.split()[0] for ln in r.stdout.splitlines() if len(ln.split()) == 3 and ln.split()[1] == "blob"}


for lane, own in ARCHIVED.items():
    root = SCR / lane
    files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in (".py", ".bash", ".sh", ".js", ".mjs"))
    shas = {p: blob(p) for p in files}
    in_ml = present(WT, list(shas.values()))
    in_cn = present(CANOPY, list(shas.values()))
    print(f"== {lane}: {len(files)} script files")
    for p, s in shas.items():
        rel = str(p.relative_to(root))
        where = "ML" if s in in_ml else ("CANOPY" if s in in_cn else "-")
        arch = "ARCHIVED" if rel in own else ""
        if where == "-" or arch:
            print(f"  {where:7} {arch:9} {rel}")
