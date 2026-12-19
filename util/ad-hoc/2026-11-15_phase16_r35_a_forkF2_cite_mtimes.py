# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/cite_mtimes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For a line range of a file, find every cited path under tmp/phase16-round34/ (full, or relative to orch/, o/,
pass_facts/ or fork_* when the text names them), expand {a,b} braces, and print each existing file's UTC mtime,
flagging those written after a given time and those not found.  Usage:
    python3 -B cite_mtimes.py <file> <first> <last> <after ISO e.g. 2026-11-13T00:20:12>"""
import datetime as dt
import itertools
import os
import re
import sys
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round34"
path, a, b, after = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
lines = Path(path).read_text(encoding="utf-8").split("\n")[a - 1:b]
text = " ".join(x.strip() for x in lines)
spans = re.findall(r"`([^`]+)`", text)


def expand(s):
    parts = re.split(r"(\{[^}]*\})", s)
    opts = [p[1:-1].split(",") if p.startswith("{") else [p] for p in parts]
    return ["".join(c) for c in itertools.product(*opts)]


seen = set()
for s in spans:
    if "/" not in s and not re.search(r"\.(txt|md|py|json|bash)$", s):
        continue
    if not re.search(r"\.(txt|md|py|json|bash)|/$", s):
        continue
    for e in expand(s):
        e = e.strip()
        cands = []
        if e.startswith("tmp/phase16-round34/"):
            cands = [ROOT / e[len("tmp/phase16-round34/"):]]
        elif e.startswith(("orch/", "o/", "pass_facts/", "fork_", "r34_", "g5_", "blobs/", "replay")):
            cands = [ROOT / e, ROOT / "orch" / e, ROOT / "orch/pass_facts" / e, ROOT / "o" / e]
        else:
            continue
        hit = next((c for c in cands if c.exists()), None)
        key = str(hit or e)
        if key in seen:
            continue
        seen.add(key)
        if hit is None:
            print(f"  NOT FOUND {e}")
            continue
        t = dt.datetime.fromtimestamp(os.stat(hit).st_mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
        flag = "  <-- AFTER" if t > after else ""
        if flag or "--all" in sys.argv:
            print(f"  {t} {hit.relative_to(ROOT)}{flag}")
print(f"{len(seen)} cited paths checked")
