# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_untouched/u_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork "untouched": line sweep of the artifact's living text at 1e5ac104 by claim class.

Reads only the extracted git objects under the lane's scratch (art_1e5a/ and f_untouched/art/), never the working
tree. For each class it prints file:line and the line (cut to 230 characters); a phrase broken over a line wrap is
found by a second search over each line joined with the next. The ledger is read only in its living ranges: the
hunks Phase 16's PR adds outside Phase 16, Phase 16 up to its Consensus record's first dated entry, and Phase 16
after that record ("Matrix effect and counts" to the end).

Usage: python3 -B u_sweep.py [class ...]   (run from anywhere; paths are absolute)
"""

import re
import sys
from pathlib import Path

LANE = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round34/lane16PR34B"
ART = LANE / "art_1e5a"
MY = LANE / "f_untouched" / "art"
OUT = LANE / "f_untouched" / "out"

LEDGER_RANGES = [(335, 347), (4640, 4648), (4856, 4865), (8571, 8584), (9488, 9505), (10613, 10615), (11105, 11112), (11639, 11647), (13369, 14343), (17847, 18289)]
FILES = [
    ("h1025", ART / "h1025.md", None),
    ("parent", ART / "parent.md", None),
    ("ledger", ART / "ledger.md", LEDGER_RANGES),
    ("prbody", ART / "prbody.md", None),
    ("archive", MY / "archive_record.md", None),
    ("INDEX", MY / "INDEX.md", None),
    ("ported_r11", MY / "ported_r11.md", None),
    ("ported_r8", MY / "ported_r8.md", None),
    ("h1021", MY / "h1021.md", None),
    ("port_README", MY / "port_README.md", None),
    ("pml_README", MY / "pml_README.md", None),
]

CLASSES = {
    "c01_2360": r"2360",
    "c02_eleven": r"eleven /tmp|eleven `/tmp`|\beleven\b|ten sibling|open on 2026-10-26|still uses|the ten\b",
    "c03_owed": r"follow-up 2|follow-up issue|\bowes\b|\bowed\b|\b23[0-9]\b|Last Updated|full ordered list|suite count",
    "c04_future_gate": r"will add|once it lands|when G-TMP|not yet on|#2360's checker|its checker|#2360's branch|#2360 moves|#2360 would|#2360 adds|`96c54b9f`|`0b256139`|`c77b7be5`|`9b1f4db7`|G-TMP",
    "c05_whopulls": r"who pulls|no actor|guarded session pull|2026-11-01|who made the pull|who may pull|who may move",
    "c06_repos": r"\bnine\b|\beleven\b|\btwelve\b|primaries|repositories directly under",
    "c07_handoffs": r"thirty-three|thirty-four|thirty-two|\b3[2-4] round handoffs|round handoffs?|relaunch handoff|SUPERSEDED",
    "c08_approval": r"[Mm]erge approval|approval granted|NOT carried|not carried|ask again|ask before the first merge|Ask the owner, then",
    "c09_mainhead": r"origin/main|`main` at `|`main` was|`main` is|commits and [0-9,]+ paths|none shared|`f823b0b7`|`c85c960c`|`15b5d9bb`|`187e3258`|`f85fbc8b`|`a03680c8`",
    "c10_primary": r"juniper-ml primary|primary checkout|this worktree|tmp/juniper-e2e|fixed run dir|stands on|stood on|stood at",
    "c11_triolegs": r"can go from|could have gone|2026-11-11|2026-11-06|still up|still listen|still log|canopy-<port>\.log|fd/1|aged out|ages out",
    "c12_round34": r"round 34|Round 34|lane16PR34|16P-R34|next round|latest freeze|Fable|Opus|opus|two lanes",
    "c13_1109": r"2026-11-09|final re-read|15:08:53Z|first re-read|14:06:32Z",
    "c14_openprs": r"open PRs?\b|\b4[0-3] open|PRs open|is open\b|still open|stays open|remains open|while it is open",
    "c15_armed": r"armed|auto-merge|auto_merge|DIRTY|BEHIND|re-arm|merges last|lands last|merge last|last, |before this PR|after this PR|once this PR|until this PR",
    "c16_baseline": r"baseline|update-baseline|regenerat|allow pragma|literal lines?|such lines",
    "c17_g5": r"\b107\b|\b123\b|\b115\b|fifteen|sixteen|eight hand|hand edits?|Path\.home\(\)|G5",
    "c18_noquestion": r"no question|none pending|no call\b|awaiting|unanswered|no answer|not answered",
}


def load(path, ranges):
    if not path.exists():
        return None
    lines = path.read_text(encoding="utf-8").split("\n")
    idx = range(1, len(lines) + 1)
    if ranges:
        idx = [i for i in idx if any(a <= i <= b for a, b in ranges)]
    return lines, list(idx)


def main():
    wanted = sys.argv[1:] or list(CLASSES)
    for name in wanted:
        rx = re.compile(CLASSES[name])
        out = []
        counts = []
        for label, path, ranges in FILES:
            got = load(path, ranges)
            if got is None:
                counts.append(f"{label} -")
                continue
            lines, idx = got
            n = 0
            for i in idx:
                ln = lines[i - 1]
                hit = bool(rx.search(ln))
                if not hit and i < len(lines):
                    joined = ln + " " + lines[i].lstrip()
                    for m in rx.finditer(joined):
                        if m.start() < len(ln) < m.end():
                            hit = True
                            break
                if hit:
                    n += 1
                    out.append(f"{label}:{i}: {ln[:230]}")
            counts.append(f"{label} {n}")
        (OUT / f"sweep_{name}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        print(f"{name}: " + ", ".join(counts) + f"  total {len(out)}")


if __name__ == "__main__":
    main()
