#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_r33/pack_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): base64 (from `import base64`).
"""Lane 16P-R34B, fork f_r33: re-implement the grouping of
util/ad-hoc/2026-09-24_push_phase9_signed_groups.py (pack(), :64-78) over git objects only.

Inputs (written by plain git commands, never the working tree):
  out/ns_<tag>.txt      git diff --name-status f694a450 <commit>
  out/lstree_<tag>.txt  git ls-tree -r -l --full-tree <commit>
  out/lstree_f694.txt   the same at the base

Prints, per commit: paths by status, modes, groups, the REST calls of a clean run
(1 + 6*groups + 2*paths), the GraphQL mutations (one per group), and each group's size.
The script's stat().st_size is the working file's size; with a clean tree and no filters
that is the blob's size, which ls-tree -l gives.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
MAX_BYTES = 250_000


def lstree(tag):
    d = {}
    for ln in (HERE / "out" / f"lstree_{tag}.txt").read_text().splitlines():
        meta, path = ln.split("\t", 1)
        mode, typ, sha, size = meta.split()
        d[path] = (mode, typ, sha, int(size) if size != "-" else -1)
    return d


def pack(files, sizes):
    rest = sorted(f for f in files if f != LEDGER)
    groups, cur, size = [], [], 0
    for f in rest:
        n = sizes[f]
        if cur and size + n > MAX_BYTES:
            groups.append(cur)
            cur, size = [], 0
        cur.append(f)
        size += n
    if cur:
        groups.append(cur)
    if LEDGER in files:
        groups.append([LEDGER])
    return groups


def main():
    base = lstree("f694")
    verbose = "--groups" in sys.argv
    for tag in ("36ef", "4963", "1e5a"):
        tree = lstree(tag)
        status = [ln.split("\t") for ln in (HERE / "out" / f"ns_{tag}.txt").read_text().splitlines() if ln]
        by = {}
        for s in status:
            by[s[0]] = by.get(s[0], 0) + 1
        odd = [s for s in status if s[0] not in ("A", "M")]
        files = [s[1] for s in status]
        sizes = {f: tree[f][3] for f in files}
        modes = {}
        for f in files:
            modes[tree[f][0]] = modes.get(tree[f][0], 0) + 1
        mode_changed = [f for f in files if f in base and base[f][0] != tree[f][0]]
        groups = pack(files, sizes)
        p, g = len(files), len(groups)
        rest_calls = 1 + 6 * g + 2 * p
        led = sizes.get(LEDGER, 0)
        enc = 4 * ((led + 2) // 3)
        print(f"== {tag}: paths {p} by status {by}; odd (not A/M) {len(odd)}; modes {modes}; mode changed vs base {len(mode_changed)}")
        print(f"   groups {g} (max-bytes {MAX_BYTES}); REST calls of a clean run 1 + 6*{g} + 2*{p} = {rest_calls}; GraphQL mutations {g}")
        print(f"   ledger {led} bytes, base64 {enc}; total bytes {sum(sizes.values())}; largest non-ledger group {max(sum(sizes[f] for f in gr) for gr in groups[:-1])} bytes; largest single non-ledger file {max((sizes[f], f) for f in files if f != LEDGER)}")
        over = [(sum(sizes[f] for f in gr), len(gr)) for gr in groups[:-1] if sum(sizes[f] for f in gr) > MAX_BYTES]
        print(f"   non-ledger groups over max-bytes (a single file larger than the limit): {over}")
        if verbose:
            for i, gr in enumerate(groups, 1):
                print(f"   group {i}/{g}: {len(gr)} files, {sum(sizes[f] for f in gr)} bytes; first {gr[0]}; last {gr[-1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
