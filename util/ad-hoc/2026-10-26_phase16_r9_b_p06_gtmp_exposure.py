#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9B (adversarial on round 8's changes: the guard check, O13 and the /tmp writes, item 35's guards, A9 and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_gtmp_exposure.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9B probe 06: how many of the branch's files G-TMP (juniper-ml#2360, open) would refuse.

Re-implements util/tmp_path_literal_check.py's PATTERN, PRAGMA and scope, copied from #2360's head 3286ad6a (read,
not executed). Reads the branch's path list (git diff --name-only f694a450 76d5f2c7, saved), extracts each in-scope
file's bytes from a `git archive` of 76d5f2c7 saved in this lane's scratch, and counts literal lines per file.
#2360's baseline is built from main, which holds none of these new files, so each new file is allowed 0. Prints the
totals by group, and the in-scope files the branch MODIFIES (they would have a baseline count). Writes nothing.
"""
import re
import sys
import tarfile
from collections import Counter
from pathlib import Path

D = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round9/lane16PR9B"
PATTERN = re.compile(r"(?<![\w.~$})\]/])/(?:var/|private/)?tmp(?![\w-])")
PRAGMA = "tmp-path-literal: allow"
SCOPE_DIRS = ("util", "scripts", "tests", "conf", ".claude", "juniper-ci-tools", "juniper-config-tools", "juniper-doc-tools", "juniper-model-core", "juniper-observability", "juniper-service-core")
SCOPE_SUFFIXES = (".bash", ".sh", ".py", ".yml", ".yaml", ".toml", ".service", ".timer")


def in_scope(rel):
    parts = rel.split("/")
    return len(parts) > 1 and parts[0] in SCOPE_DIRS and rel.endswith(SCOPE_SUFFIXES)


def literal_lines(data):
    n = 0
    for raw in data.split(b"\n"):
        if b"tmp" not in raw:
            continue
        text = raw.decode("utf-8", "replace")
        if PATTERN.search(text) and PRAGMA not in text:
            n += 1
    return n


branch = [l for l in (D / "branch_files.txt").read_text().split("\n") if l]
status = {}
for line in (D / "branch_namestatus.txt").read_text().split("\n"):
    if line:
        st, path = line.split("\t", 1)
        status[path] = st
scoped = [p for p in branch if in_scope(p)]
with tarfile.open(D / "ext76_all" / "branch76.tar") as tf:
    members = {m.name: m for m in tf.getmembers() if m.isfile()}
    counts = {}
    for p in scoped:
        m = members.get(p)
        if m is None:
            continue
        counts[p] = literal_lines(tf.extractfile(m).read())

groups = Counter()
gfiles = Counter()
for p, n in counts.items():
    name = p.split("/")[-1]
    if re.match(r"2026-10-1\d_phase12_r", name):
        g = "2026-10-10 lane probes (phase12_r*)"
    elif re.match(r"2026-10-2[4-6]_phase16_r\d+_", name):
        g = "Phase 16 round probes (phase16_r*)"
    elif "ledger_round" in name and "corrections" in name:
        g = "Phase 16 round passes"
    elif "phase12" in name and "corrections" in name:
        g = "2026-10-10 passes"
    else:
        g = "other util files"
    if n:
        groups[g] += n
        gfiles[g] += 1
print(f"in-scope branch files: {len(scoped)} (extracted {len(counts)})")
print(f"files with >=1 G-TMP literal line: {sum(1 for n in counts.values() if n)}; literal lines: {sum(counts.values())}")
for g in sorted(gfiles):
    print(f"  {g}: {gfiles[g]} files, {groups[g]} lines")
mod = [p for p in scoped if status.get(p, "A") != "A"]
print("in-scope files the branch MODIFIES (would have a main baseline):", [(p, status.get(p), counts.get(p)) for p in mod])
r8 = sorted(p for p in counts if "phase16_r8_" in p or "round8_corrections" in p or "orchestrator_precommit" in p)
print("round 8's own in-scope files with literals:", [(p.split("/")[-1], counts[p]) for p in r8 if counts[p]])
sys.exit(0)
