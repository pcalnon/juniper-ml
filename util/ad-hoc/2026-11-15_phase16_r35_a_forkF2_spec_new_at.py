# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/spec_new_at.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For a built spec, find where each EXACT block of a given FILECONST has its NEW text in a file, and print the line
range (1-based) or 'not found'.  Usage: python3 -B spec_new_at.py <spec> <FILECONST> <file>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import win_check as W  # noqa: E402

spec, const, path = sys.argv[1], sys.argv[2], sys.argv[3]
text = Path(path).read_text(encoding="utf-8")
for i, b in enumerate(W.parse_spec(Path(spec)), 1):
    if b["head"][1] != const or not b["new"]:
        continue
    s, n = W.find_line(text, b["new"])
    o, _ = W.find_line(text, b["old"])
    print(f"[{i}] new at {f'{s}-{s + len(b[chr(110) + chr(101) + chr(119)]) - 1}' if s else f'not found ({n})'}; old {'still present at ' + str(o) if o else 'absent'}")
