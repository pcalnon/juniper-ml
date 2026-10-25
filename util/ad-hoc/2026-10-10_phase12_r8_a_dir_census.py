#!/usr/bin/env python3
<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 8 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R8A.KEhEbh/bin/dir_census.py
# Written by Lane 12-R8A (measurement re-creation, on round 7's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R8A: per top-level directory of the two round-7 lane directories, how many files (of any type) are
byte-identical to a blob in juniper-ml's or canopy's object store, and how many are not (listed by path)."""
import collections
import hashlib
import os
import subprocess
<<<<<<< HEAD
<<<<<<< HEAD
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

BASE = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad"
ML = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
CAN = str(Path.home()) + "/Development/python/Juniper/juniper-canopy"
=======

BASE = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad"
ML = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
CAN = "/home/pcalnon/Development/python/Juniper/juniper-canopy"
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
=======
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

BASE = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad"
ML = str(Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke")
CAN = str(Path.home() / "Development/python/Juniper/juniper-canopy")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
LANES = ["lane12R7A.5JjGiQ", "lane12R7B.YMiD9P"]


def present(repo, shas):
    out = subprocess.run(["git", "-C", repo, "cat-file", "--batch-check"], input=("\n".join(shas) + "\n").encode(), capture_output=True, check=True).stdout.decode()
    return {ln.split()[0] for ln in out.splitlines() if len(ln.split()) >= 2 and ln.split()[1] != "missing"}


rows = []
for lane in LANES:
    root = os.path.join(BASE, lane)
    for dp, _dn, fn in os.walk(root):
        for f in fn:
            p = os.path.join(dp, f)
            with open(p, "rb") as fh:
                data = fh.read()
            rel = os.path.relpath(p, root)
            rows.append((lane, rel.split("/")[0] if "/" in rel else ".", rel, hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()))
shas = sorted({r[3] for r in rows})
ml, can = present(ML, shas), present(CAN, shas)
agg = collections.Counter()
non = collections.defaultdict(list)
for lane, top, rel, s in rows:
    k = "blob" if (s in ml or s in can) else "not-blob"
    agg[(lane, top, k)] += 1
    if k == "not-blob":
        non[(lane, top)].append(rel)
for key in sorted(agg):
    print(*key, agg[key])
for key in sorted(non):
    if key[1] not in ("bin", "."):
        print("NOT-BLOB in", key, non[key][:12])
