#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed; renamed: meta -> _meta, second -> _second.
"""Fork E2 of Lane 16P-R34A: counts of util/ad-hoc at the three commits, from `git ls-tree -r` listings.

usage: e2_counts.py <lane scratch dir>
Reads lstree_full_{36ef,4963,1e5a}.txt and diff_names_36ef_4963.txt. Prints:
- round 33's archived files by lane (a, b, o), the forks' prefixes among them, and the .bash;
- util/ad-hoc's totals by suffix at each commit;
- the "archived probes" classes: files whose name matches the archiver's phase-16 naming
  (YYYY-MM-DD_phase16_rNN_<lane>_*.py), the 2026-10-10 lane probes (by header line, read from the extracted trees),
  and the files whose first line is the archiver's header ("# Archived ").
"""
import collections
import os
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


lane = sys.argv[1]


def listing(tag):
    out = []
    for raw in _p16_lines(os.path.join(lane, f"lstree_full_{tag}.txt"), "rb"):
        _meta, path = raw.rstrip(b"\n").split(b"\t", 1)
        out.append(path.decode())
    return out


trees = {t: listing(t) for t in ("36ef", "4963", "1e5a")}
adhoc = {t: [p for p in v if p.startswith("util/ad-hoc/")] for t, v in trees.items()}

print("== util/ad-hoc totals")
for t in ("36ef", "4963", "1e5a"):
    c = collections.Counter(os.path.splitext(p)[1] for p in adhoc[t])
    top = [p for p in adhoc[t] if p.count("/") == 2]
    print(f"{t}: {len(adhoc[t])} files ({len(top)} directly in util/ad-hoc/); by suffix {dict(sorted(c.items()))}")

print("== round 33's archived files at 4963")
r33 = [p for p in adhoc["4963"] if re.match(r"util/ad-hoc/2026-11-09_phase16_r33_", p)]
by = collections.Counter()
forks = collections.Counter()
for p in r33:
    b = os.path.basename(p)
    m = re.match(r"2026-11-09_phase16_r33_([abo])_(.*)$", b)
    by[(m.group(1), os.path.splitext(b)[1])] += 1
    f = re.match(r"(f_[a-z0-9]+)_", m.group(2))
    if f and m.group(1) in "ab":
        forks[(m.group(1), f.group(1))] += 1
    if m.group(1) == "o" and m.group(2).startswith("r33_rd_"):
        forks[("o", "r33_rd_")] += 1
print(dict(sorted(by.items())))
print("forks' / fork's:", dict(sorted(forks.items())))
new = set(adhoc["4963"]) - set(adhoc["36ef"])
gone = set(adhoc["36ef"]) - set(adhoc["4963"])
print(f"util/ad-hoc added 36ef->4963: {len(new)} ({collections.Counter(os.path.splitext(p)[1] for p in new)}); removed {len(gone)}")
print("  added that are not r33_{a,b,o}:", sorted(p for p in new if not re.match(r"util/ad-hoc/2026-11-09_phase16_r33_[abo]_", p)))
new2 = set(adhoc["1e5a"]) - set(adhoc["4963"])
print(f"util/ad-hoc added 4963->1e5a: {sorted(new2)}; removed {sorted(set(adhoc['4963']) - set(adhoc['1e5a']))}")

print("== phase-16 archive naming, by commit")
PAT = re.compile(r"util/ad-hoc/\d{4}-\d{2}-\d{2}_phase16_(r\d+|[a-z0-9]+)_")
for t in ("36ef", "4963", "1e5a"):
    py = [p for p in adhoc[t] if p.endswith(".py")]
    bash = [p for p in adhoc[t] if p.endswith(".bash")]
    rn = [p for p in py if re.match(r"util/ad-hoc/\d{4}-\d{2}-\d{2}_phase16_r\d+_[a-z]_", p)]
    rn_bash = [p for p in bash if re.match(r"util/ad-hoc/\d{4}-\d{2}-\d{2}_phase16_r\d+_[a-z]_", p)]
    print(f"{t}: .py named *_phase16_rNN_<lane>_*: {len(rn)}; .bash so named: {len(rn_bash)} {sorted(os.path.basename(x) for x in rn_bash)}")

print("== files whose first line is the archiver's header, by commit (read from the extracted trees)")
for t in ("36ef", "4963", "1e5a"):
    root = os.path.join(lane, f"ref_{t}")
    hdr_py, hdr_bash, d1010, other_hdr = [], [], [], []
    for p in adhoc[t]:
        fp = os.path.join(root, p)
        if not os.path.isfile(fp):
            continue
        try:
            with open(fp, encoding="utf-8", errors="replace") as fh:
                first = fh.readline()
                _second = fh.readline()
        except OSError:
            continue
        if first.startswith("# Archived "):
            (hdr_py if p.endswith(".py") else hdr_bash if p.endswith(".bash") else other_hdr).append(p)
            if p.endswith(".py") and re.match(r"util/ad-hoc/2026-10-10_", p):
                d1010.append(p)
    not1010 = [p for p in hdr_py if p not in set(d1010)]
    print(f"{t}: header '# Archived ': .py {len(hdr_py)} (named 2026-10-10_*: {len(d1010)}; others: {len(not1010)}); .bash {len(hdr_bash)}; other suffix {len(other_hdr)}")
    named = set(p for p in adhoc[t] if p.endswith(".py") and re.match(r"util/ad-hoc/\d{4}-\d{2}-\d{2}_phase16_r\d+_[a-z]_", p))
    print(f"    header .py not named *_phase16_rNN_<lane>_* and not 2026-10-10_*: {sorted(os.path.basename(p) for p in set(not1010) - named)[:12]}")
    print(f"    named *_phase16_rNN_<lane>_*.py without the header: {sorted(os.path.basename(p) for p in named - set(hdr_py))[:12]}")
