#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p02_handoff_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2B probe 02: every file path or file name cited in a handoff, checked against the freeze tree.

Usage: p02_handoff_paths.py <handoff.md> [<more.md> ...]
Reads tree_486.txt (git ls-tree -r --name-only 486e05ba) from this directory. For each backticked token that
looks like a path or a file name (has a '/' or a known extension), reports FOUND (exact path), BASENAME (a
tree path ends with it), GLOB (it has * or { and matches), or MISSING.
"""
import fnmatch
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
tree = (HERE / "tree_486.txt").read_text().splitlines()
tree_set = set(tree)
by_base = {}
for p in tree:
    by_base.setdefault(p.rsplit("/", 1)[-1], []).append(p)

EXT = (".md", ".py", ".bash", ".sh", ".json", ".jsonl", ".txt", ".yaml", ".yml", ".toml")


def expand_braces(tok):
    m = re.search(r"\{([^}]*)\}", tok)
    if not m:
        return [tok]
    inner = m.group(1)
    if ".." in inner:
        a, b = inner.split("..", 1)
        try:
            opts = [str(i) for i in range(int(a), int(b) + 1)]
        except ValueError:
            opts = [inner]
    else:
        opts = inner.split(",")
    out = []
    for o in opts:
        out.extend(expand_braces(tok[: m.start()] + o + tok[m.end():]))
    return out


for arg in sys.argv[1:]:
    text = Path(arg).read_text()
    print(f"== {arg}")
    seen = set()
    for tok in re.findall(r"`([^`\n]+)`", text):
        tok = tok.strip()
        if " " in tok and not tok.startswith(("util/", "notes/", "reports/", "prompts/")):
            continue
        tok = tok.split(" ")[0]
        if tok in seen:
            continue
        seen.add(tok)
        if not ("/" in tok or tok.endswith(EXT)):
            continue
        if tok.startswith(("~", "/", "http", ":", "-")):
            continue
        t = tok.rstrip("/").replace("…", "*")
        if t.startswith(".claude/"):
            continue
        variants = expand_braces(t)
        statuses = []
        for v in variants:
            if v in tree_set:
                statuses.append("FOUND")
            elif any(ch in v for ch in "*?["):
                hits = [p for p in tree if fnmatch.fnmatch(p, v) or fnmatch.fnmatch(p, "*/" + v)]
                statuses.append(f"GLOB({len(hits)})")
            elif any(p.startswith(v + "/") for p in tree):
                statuses.append("DIR")
            elif v.rsplit("/", 1)[-1] in by_base:
                cands = [p for p in by_base[v.rsplit("/", 1)[-1]] if p.endswith(v)]
                statuses.append(f"BASENAME({len(cands)})" if cands else "BASENAME-MISMATCH")
            else:
                statuses.append("MISSING")
        print(f"   {','.join(sorted(set(statuses))):24s} {tok}")
