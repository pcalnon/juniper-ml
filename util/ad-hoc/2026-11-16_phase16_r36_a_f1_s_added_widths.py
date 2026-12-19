# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/added_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: widths and backticks of every added line in a `git diff -U0` output, by an independent fence rule.

Usage: python3 -B added_widths.py <diff file> <tree root of the target commit>
Limits: 118 for the ledger, h1025 and the probe-archive record; 140 for the parent handoff; 512 for any file.
Odd backticks: an added line of a .md file that is not inside a fenced block (fences read from the target file
itself, so a code line inside a fence is exempt) and holds an odd count of backticks.
Prints counts, every line over a limit, the widest added line per Markdown file, and every odd-backtick line's
location (its first 80 characters). Writes nothing.
"""

import collections
import sys
from pathlib import Path

D = "prompts/thread-handoff_automated-prompts/"
W118 = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    D + "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
}
W140 = {D + "HANDOFF_2026-10-03_canopy-consolidated.md"}


def fenced(lines):
    inside, fence = set(), False
    for k, ln in enumerate(lines, 1):
        if ln.lstrip().startswith(("```", "~~~")):
            fence = not fence
            inside.add(k)
        elif fence:
            inside.add(k)
    return inside


def main():
    diff = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    root = Path(sys.argv[2])
    path, new_no, added, over, odd = None, 0, 0, [], []
    widest = collections.Counter()
    fences = {}
    per_file = collections.Counter()
    for ln in diff:
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else None
            if path and path.endswith(".md"):
                fences[path] = fenced((root / path).read_text(encoding="utf-8").split("\n"))
        elif ln.startswith("@@ "):
            plus = ln.split(" ")[2]
            new_no = int(plus[1:].split(",")[0])
        elif ln.startswith("+") and path is not None:
            text = ln[1:]
            added += 1
            per_file[path] += 1
            limit = 118 if path in W118 else 140 if path in W140 else 512
            if len(text) > limit or len(text) > 512:
                over.append((path, new_no, len(text), limit))
            if path.endswith(".md"):
                widest[path] = max(widest[path], len(text))
                if new_no not in fences[path] and text.count("`") % 2:
                    odd.append((path, new_no, text[:80]))
            new_no += 1
    print(f"added lines {added} in {len(per_file)} files; over a limit {len(over)}; odd backticks (fences aside) {len(odd)}")
    for o in over:
        print("  OVER", o)
    for o in odd:
        print("  ODD ", o)
    for p, w in sorted(widest.items()):
        print(f"  widest {w:5d}  {p}")


if __name__ == "__main__":
    main()
