#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/blocks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List a pass's SUBS blocks: index, file, the comment line before the block, and the finding ids it cites.

Usage: blocks.py <pass.py> [--ids]
Parses the source for '    # ====' comment lines and imports the module (by path) for SUBS; checks that the
comment count equals the block count. With --ids, prints the sorted set of finding ids cited across all comments.
Prints no email address (none is in a comment).
"""
import importlib.util
import re
import sys
from pathlib import Path

ID_RE = re.compile(r"Lane 16P-R34([AB])(?:'s)? (MAJOR|MINOR|NIT|NITs)s? ?([0-9][0-9, and]*)?")


def ids_in(text):
    out = []
    # normalise "Lane 16P-R34A NITs 4 and 5" / "Lane 16P-R34A MINOR 9" / "Lane 16P-R34B's NIT"
    for m in re.finditer(r"Lane 16P-R34([AB])(?:'s)? (MAJORs?|MINORs?|NITs?)((?: ?[0-9]+(?:,| and)?)*)", text):
        lane, kind, nums = m.group(1), m.group(2).rstrip("s"), m.group(3)
        ns = re.findall(r"[0-9]+", nums or "")
        if not ns:
            out.append(f"{lane} {kind} -")
        for n in ns:
            out.append(f"{lane} {kind} {n}")
    # "its MINOR 13", "its NIT 31", "(its NIT)" after a lane: keep raw for manual reading
    return out


def main():
    p = Path(sys.argv[1])
    src = p.read_text(encoding="utf-8").splitlines()
    comments = [(i + 1, l.strip()[len("# ==== "):]) for i, l in enumerate(src) if l.startswith("    # ====")]
    spec = importlib.util.spec_from_file_location("passmod", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    subs = mod.SUBS
    names = {getattr(mod, k): k for k in dir(mod) if k.isupper() and isinstance(getattr(mod, k), str) and "/" in getattr(mod, k)}
    print(f"{len(subs)} blocks, {len(comments)} '# ====' comments")
    allids = []
    for k, ((ln, c), (path, old, new)) in enumerate(zip(comments, subs)):
        ids = ids_in(c)
        allids += ids
        if "--ids" not in sys.argv:
            print(f"[{k:2}] {names.get(path, path)} line {ln} old {len(old)} new {len(new)} :: {c[:150]}")
            print(f"      ids: {', '.join(ids) if ids else '(none)'}")
    if "--ids" in sys.argv:
        from collections import Counter
        cnt = Counter(allids)
        for i in sorted(cnt, key=lambda s: (s.split()[0], s.split()[1], int(s.split()[2]) if s.split()[2].isdigit() else -1)):
            print(f"{i}: {cnt[i]}")


if __name__ == "__main__":
    main()
