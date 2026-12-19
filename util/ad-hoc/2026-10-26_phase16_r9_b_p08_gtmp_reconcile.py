#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9B (adversarial on round 8's changes: the guard check, O13 and the /tmp writes, item 35's guards, A9 and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p08_gtmp_reconcile.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9B probe 08: reconcile G-TMP's exposure at 33d3605e and 76d5f2c7 against #2360's baseline.

Same PATTERN / PRAGMA / scope as util/tmp_path_literal_check.py at #2360's head 3286ad6a (read, not executed).
For each commit, counts literal lines in every in-scope file the branch adds or modifies relative to f694a450,
then checks which of those paths #2360's conf/tmp_path_literal_baseline.json lists and with what allowance.
Prints totals, the split by directory, and round 8's delta. Writes nothing.
"""
import json
import re
import sys
import tarfile
from pathlib import Path

D = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round9/lane16PR9B"
PATTERN = re.compile(r"(?<![\w.~$})\]/])/(?:var/|private/)?tmp(?![\w-])")
PRAGMA = "tmp-path-literal: allow"
SCOPE_DIRS = ("util", "scripts", "tests", "conf", ".claude", "juniper-ci-tools", "juniper-config-tools", "juniper-doc-tools", "juniper-model-core", "juniper-observability", "juniper-service-core")
SCOPE_SUFFIXES = (".bash", ".sh", ".py", ".yml", ".yaml", ".toml", ".service", ".timer")


def in_scope(rel):
    parts = rel.split("/")
    return len(parts) > 1 and parts[0] in SCOPE_DIRS and rel.endswith(SCOPE_SUFFIXES)


def count(data):
    n = 0
    for raw in data.split(b"\n"):
        if b"tmp" in raw:
            t = raw.decode("utf-8", "replace")
            if PATTERN.search(t) and PRAGMA not in t:
                n += 1
    return n


def exposure(tar_name, status_name):
    paths = [l.split("\t", 1)[1] for l in (D / status_name).read_text().split("\n") if l]
    paths = [p for p in paths if in_scope(p)]
    out = {}
    with tarfile.open(D / "ext76_all" / tar_name) as tf:
        members = {m.name: m for m in tf.getmembers() if m.isfile()}
        for p in paths:
            if p in members:
                n = count(tf.extractfile(members[p]).read())
                if n:
                    out[p] = n
    return out


base = json.loads((D / "dl_pr2360" / "baseline.json").read_text(encoding="utf-8"))
listed = base.get("files", {})
for label, tarn, stn in (("33d3605e", "branch33d.tar", "branch33d_namestatus.txt"), ("76d5f2c7", "branch76.tar", "branch_namestatus.txt")):
    ex = exposure(tarn, stn)
    in_base = {p: (n, listed[p]) for p, n in ex.items() if p in listed}
    over = {p: n for p, n in ex.items() if n > listed.get(p, 0)}
    dirs = {}
    for p in ex:
        k = "util/ad-hoc/" if p.startswith("util/ad-hoc/") else p.split("/")[0] + "/"
        dirs[k] = dirs.get(k, 0) + 1
    print(f"{label}: files with literal lines {len(ex)}, lines {sum(ex.values())}; listed in #2360's baseline {len(in_base)} {in_base}; over their allowance {len(over)} files / {sum(over.values())} lines; by dir {dirs}")
    if label == "33d3605e":
        prev = ex
r8 = {p: n for p, n in exposure("branch76.tar", "branch_namestatus.txt").items() if p not in prev}
print(f"round 8's delta: {len(r8)} files, {sum(r8.values())} lines: {sorted((p.split('/')[-1], n) for p, n in r8.items())}")
print(f"#2360 baseline: schema={base.get('schema')} files listed={len(listed)} total allowed lines={sum(listed.values())}")
sys.exit(0)
