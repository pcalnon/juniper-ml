#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p_pack_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B probe: the landing's REST calls, by the push script's own packing, from git objects only.

Usage: p_pack_sim.py <git ls-tree -r -l listing of the commit> <git diff --name-status base commit> [--extra N:BYTES ...]

Re-implements `pack` of util/ad-hoc/2026-09-24_push_phase9_signed_groups.py (`:64-78`): the changed files but
the ledger, in sorted path order, into groups of at most 250,000 raw bytes (a file that would take a non-empty
group over the limit starts a new one), the ledger alone and last. Sizes are the blobs' (`ls-tree -l`), which
are the working files' on a clean tree, as the script requires (`:92`). REST calls, read from the two scripts:
  1                       the push script's `branch_head` before the first group (`:108`)
  per group: 2            psc.main's `default_branch` and `branch_head` (push_signed_commit.py `:258`, `:262`)
             2            read_back's ref and commit reads (`:161`, `:168`)
             1 per path   read_back's contents read (`:188`)
             2            the push script's `branch_head` and `parents_of` after the call (`:125`, `:127`)
  1 per path              the push script's last step (`:142-151`)
so 1 + 6 x groups + 2 x paths, plus one GraphQL mutation a group, which the REST budget does not count.
--extra N:BYTES adds N hypothetical files of BYTES each (sorted after every real path), to size a later tree.
"""
from __future__ import annotations

import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
MAX = 250_000


def main() -> int:
    listing, status = sys.argv[1:3]
    extras = [a for a in sys.argv[3:] if not a.startswith("--")]
    sizes = {}
    for line in Path(listing).read_text(encoding="utf-8", errors="surrogateescape").splitlines():
        meta, _, rel = line.partition("\t")
        f = meta.split()
        if f[1] == "blob":
            sizes[rel] = int(f[3])
    files = []
    kinds = {}
    for line in Path(status).read_text(encoding="utf-8", errors="surrogateescape").splitlines():
        if not line:
            continue
        parts = line.split("\t")
        kinds[parts[0]] = kinds.get(parts[0], 0) + 1
        files.append(parts[-1])
    for i, spec in enumerate(extras):
        n, size = spec.split(":")
        for j in range(int(n)):
            name = f"zzz/extra_{i}_{j:04d}"
            files.append(name)
            sizes[name] = int(size)
    rest = sorted(f for f in files if f != LEDGER)
    groups, cur, size = [], [], 0
    for f in rest:
        n = sizes[f]
        if cur and size + n > MAX:
            groups.append(cur)
            cur, size = [], 0
        cur.append(f)
        size += n
    if cur:
        groups.append(cur)
    if LEDGER in files:
        groups.append([LEDGER])
    paths = len(files)
    rest_calls = 1 + 6 * len(groups) + 2 * paths
    print(f"status kinds: {kinds}; paths {paths}; groups {len(groups)}; REST calls 1 + 6*{len(groups)} + 2*{paths} = {rest_calls}; GraphQL mutations {len(groups)}")
    before_last = 1 + 6 * len(groups) + paths
    print(f"calls made when the last group has landed and been read back: {before_last}; the last step then makes {paths} more")
    gs = [(sum(sizes[f] for f in g), len(g), g[0]) for g in groups]
    big = sorted(gs, reverse=True)[:6]
    print("largest groups by raw bytes (bytes, files, first path):")
    for b, n, first in big:
        print(f"  {b:9d} {n:4d} {first}")
    print(f"most files in one group: {max(n for _b, n, _f in gs)}; ledger bytes: {sizes.get(LEDGER)}; ledger base64: {4 * ((sizes.get(LEDGER, 0) + 2) // 3)}")
    over = [(b, n, first) for b, n, first in gs if b > MAX]
    print(f"groups over {MAX} raw bytes (a single file larger than the limit goes alone): {len(over)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
