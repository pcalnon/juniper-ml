#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkB/b_main_after_2360.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R34A fork B: what the record says is on `main` since juniper-ml#2360's merge, from `git ls-tree -r`
listings saved as files and the baseline extracted from 187e3258.

- the baseline's files and lines, the files under util/ad-hoc/, and how many of those are dated (YYYY-MM-DD_ prefix);
- the blobs of the reaper, the stack script and the leg launcher at each listing;
- the undated util/ad-hoc/e2e_* files at each listing, compared blob by blob with f694a450's;
- AGENTS.md, ci.yml, the checker, the baseline and the convention doc by blob at each listing.

usage: b_main_after_2360.py <baseline.json> <name=lstree file> [<name=lstree file> ...]
"""
import json
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


base = json.loads(_p16_read(sys.argv[1], encoding="utf-8"))
print("baseline top-level keys:", sorted(base) if isinstance(base, dict) else type(base).__name__)


def walk_counts(b):
    # find the mapping of path -> list (or count) of literal lines, whatever the key is called
    for k, v in b.items():
        if isinstance(v, dict) and v and all(isinstance(x, (list, int, dict)) for x in v.values()):
            return k, v
    return None, None


key, files = walk_counts(base)
print("file map under key:", key, "| files:", len(files))
lines = 0
for p, v in files.items():
    if isinstance(v, list):
        lines += len(v)
    elif isinstance(v, int):
        lines += v
    elif isinstance(v, dict):
        lines += sum(x if isinstance(x, int) else len(x) for x in v.values())
print("lines:", lines)
adhoc = [p for p in files if p.startswith("util/ad-hoc/")]
dated = [p for p in adhoc if re.match(r"util/ad-hoc/\d{4}-\d{2}-\d{2}_", p)]
print("under util/ad-hoc/:", len(adhoc), "| dated:", len(dated), "| undated:", len(adhoc) - len(dated))
for k, v in base.items():
    if not isinstance(v, (dict, list)):
        print("  scalar", k, "=", v)

trees = {}
for arg in sys.argv[2:]:
    name, path = arg.split("=", 1)
    d = {}
    for raw in _p16_lines(path, encoding="utf-8", errors="replace"):
        if "\t" not in raw:
            continue
        meta, p = raw.rstrip("\n").split("\t", 1)
        parts = meta.split()
        if len(parts) == 3:
            d[p] = parts[2]
    trees[name] = d
    print(f"listing {name}: {len(d)} paths")

WATCH = [
    "util/reap_pytest_orphans.bash",
    "util/isolated_stack.bash",
    "util/ad-hoc/2026-09-04_canopy_verify_instance.bash",
    "AGENTS.md",
    ".github/workflows/ci.yml",
    "util/tmp_path_literal_check.py",
    "conf/tmp_path_literal_baseline.json",
    "notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md",
    "CHANGELOG.md",
    "docs/REFERENCE.md",
    "tests/test_claude_interactive.py",
    "util/juniper_repo_tmp.bash",
]
for p in WATCH:
    print(p)
    print("   ", "  ".join(f"{n}:{trees[n].get(p, '-')[:8]}" for n in trees))

ref = trees.get("f694a450", {})
e2e = sorted(p for p in ref if re.match(r"util/ad-hoc/e2e_[^/]*$", p))
print("undated util/ad-hoc/e2e_* at f694a450:", len(e2e))
for n, d in trees.items():
    here = sorted(p for p in d if re.match(r"util/ad-hoc/e2e_[^/]*$", p))
    same = [p for p in e2e if d.get(p) == ref[p]]
    print(f"  {n}: {len(here)} such files; {len(same)} of f694a450's {len(e2e)} are the same blob; differing: {[p for p in e2e if d.get(p) != ref[p]]}; new: {[p for p in here if p not in ref]}")
for p in e2e:
    print("   ", p.split("/")[-1])
