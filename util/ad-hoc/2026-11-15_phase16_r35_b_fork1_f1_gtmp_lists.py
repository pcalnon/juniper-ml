#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_gtmp_lists.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): write ``git cat-file --batch`` inputs for the branch's in-scope paths.

For each tag (rev) given as ``tag=rev``, reads ``ns_<tag>.txt`` beside this script and writes
``catin_<tag>.txt``: one ``<rev>:<path>`` line per path the branch adds or changes that gate G-TMP's checker
scopes (its ``in_scope``, ``util/tmp_path_literal_check.py:100-101`` and ``:120-122`` on main), and
``paths_<tag>.txt``, those paths alone.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCOPE_DIRS = ("util", "scripts", "tests", "conf", ".claude", "juniper-ci-tools", "juniper-config-tools", "juniper-doc-tools", "juniper-model-core", "juniper-observability", "juniper-service-core")
SCOPE_SUFFIXES = (".bash", ".sh", ".py", ".yml", ".yaml", ".toml", ".service", ".timer")


def in_scope(rel):
    parts = rel.split("/")
    return len(parts) > 1 and parts[0] in SCOPE_DIRS and rel.endswith(SCOPE_SUFFIXES)


for arg in sys.argv[1:]:
    tag, rev = arg.split("=", 1)
    paths = [ln.split("\t")[1] for ln in (HERE / f"ns_{tag}.txt").read_text().splitlines() if ln]
    scoped = [p for p in paths if in_scope(p)]
    (HERE / f"catin_{tag}.txt").write_text("".join(f"{rev}:{p}\n" for p in scoped))
    (HERE / f"paths_{tag}.txt").write_text("".join(f"{p}\n" for p in scoped))
    tops = {}
    for p in paths:
        tops[p.split("/")[0]] = tops.get(p.split("/")[0], 0) + 1
    print(f"{tag}: {len(paths)} paths, {len(scoped)} in G-TMP's scope; by top directory {tops}")
