#!/usr/bin/env python3
<<<<<<< HEAD
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
=======
>>>>>>> dee7b01c0 (freeze: canopy E2E ledger Phase 16 (the Linux host's 2026-10-10 checks on canopy#731's merge, ported), round 1 (local, never pushed))
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 8 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R8A.KEhEbh/bin/lane_census.py
# Written by Lane 12-R8A (measurement re-creation, on round 7's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R8A's census of the round-7 lane directories' script files (read only).

For every *.py / *.sh / *.bash / *.js file under the two round-7 lane directories, classify it:
  ARCHIVED   one of the 22 sources the archiver's --round 7 list names;
  BLOB-ML    byte-identical to a blob in juniper-ml's object store (git hash-object + cat-file -e);
  BLOB-CAN   byte-identical to a blob in canopy's object store;
  DERIVED    byte-identical, after stripping an archiver header, to a juniper-ml blob at edf8984a's round-6 probes'
             verbatim form (i.e. an archiver output), or an archiver header present;
  OTHER      none of these: printed in full for a manual look.
"""
import hashlib
import os
import subprocess
import sys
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
ARCH = {
    "lane12R7A.5JjGiQ": ["bin/canopy_blobs.py", "bin/cmp_archived.py", "bin/cmp_transcripts.py", "bin/extract.py", "bin/extract_evidence.py", "bin/headers.py", "bin/lane_census.py", "bin/lines.py", "bin/own_counts.py", "bin/pair_runs.py", "bin/prescreen_changed.py", "bin/report_lengths.py"],
    "lane12R7B.YMiD9P": ["canopy_extract.py", "census_probe.py", "extract.py", "f055_probe.py", "f055_values.py", "inj_probe.py", "mc07_probe.py", "mentions.py", "replay.py", "show.py"],
}
EXT = (".py", ".sh", ".bash", ".js")


def blob_sha(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def batch_exists(repo, shas):
    inp = "\n".join(shas) + "\n"
    out = subprocess.run(["git", "-C", repo, "cat-file", "--batch-check"], input=inp.encode(), capture_output=True, check=True).stdout.decode()
    present = set()
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1] != "missing":
            present.add(parts[0])
    return present


def main():
    files = []
    for lane in ARCH:
        root = os.path.join(BASE, lane)
        for dp, _dn, fn in os.walk(root):
            for f in fn:
                if f.endswith(EXT):
                    p = os.path.join(dp, f)
                    with open(p, "rb") as fh:
                        files.append((lane, os.path.relpath(p, root), fh.read()))
    shas = sorted({blob_sha(d) for _l, _r, d in files})
    in_ml, in_can = batch_exists(ML, shas), batch_exists(CAN, shas)
    counts, other = {}, []
    for lane, rel, data in files:
        s = blob_sha(data)
        if rel in ARCH[lane]:
            k = "ARCHIVED"
        elif s in in_ml:
            k = "BLOB-ML"
        elif s in in_can:
            k = "BLOB-CAN"
        elif b"ARCHIVED VERBATIM" in data[:2000]:
            k = "DERIVED"
        else:
            k = "OTHER"
            other.append(f"{lane}/{rel}")
        top = rel.split("/")[0] if "/" in rel else "."
        counts.setdefault((lane, top, k), 0)
        counts[(lane, top, k)] += 1
    for key in sorted(counts):
        print(*key, counts[key])
    print("total files:", len(files))
    print("OTHER:", other)


if __name__ == "__main__":
    sys.exit(main())
