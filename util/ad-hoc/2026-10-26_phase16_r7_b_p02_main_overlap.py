#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7B (adversarial on round 6's changes: the reaper rule, the trio, the holders and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p02_main_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 3 open() closed; dropped import(s): re (from `import re`).
"""Lane 16P-R7B probe p02: intersect main's changed files since f694a450 (compare API JSON) with the
branch's changed paths (name-status file), and flag main files that the branch's text cites by path."""
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


compare_json, branch_ns, *cited_texts = sys.argv[1:]
d = json.loads(_p16_read(compare_json, encoding="utf-8"))
main_files = {f["filename"]: f["status"] for f in d.get("files", [])}
branch = {line.rstrip("\n").split("\t")[1] for line in _p16_lines(branch_ns, encoding="utf-8") if line.strip()}
print("main files", len(main_files), "branch files", len(branch))
shared = sorted(set(main_files) & branch)
print("SHARED:", shared)

# Which main-changed files are cited by path in the given branch texts?
for t in cited_texts:
    txt = _p16_read(t, encoding="utf-8")
    hits = []
    for f in sorted(main_files):
        base = f.rsplit("/", 1)[-1]
        if f in txt or (len(base) > 12 and base in txt):
            hits.append((f, main_files[f]))
    print(f"\n{t.rsplit('/', 1)[-1]}: main-changed files it names ({len(hits)}):")
    for f, s in hits:
        print("   ", s, f)

print("\nAll main files:")
for f in sorted(main_files):
    print("   ", main_files[f], f)
