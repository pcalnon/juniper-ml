#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p10_named_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p10: find citations of the form "<name> ... `:N`" where <name> is one of the seven files round 23
changed (ledger, h1025, parent, PR body draft, archive record, round-21 handoff, round-22 handoff), with each paragraph
joined, and report whether the paragraph dates the citation (an "at `<sha>`" or "`<sha>`'s" within 200 characters
after it). Prints doc:line, name, the citations that follow the name (up to the next sentence end), and the date found.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from p08_para_sweep import paragraphs  # noqa: E402

NAME = re.compile(
    r"(this ledger's|the ledger's|ledger|h1025's|h1025|the parent's|parent|archive record|probe_archive_runs\.md|"
    r"PR body draft|r21rp|r22rp|round-21 handoff|round-22 handoff|r23rp|h1103)"
)
CITE = re.compile(r"`:(\d{1,5})(?:-(\d{1,5}))?`")
DATE = re.compile(r"(at `[0-9a-f]{8}`|`[0-9a-f]{8}`'s|at [0-9a-f]{8}|are `[0-9a-f]{8}`)")


def main():
    for doc in sys.argv[1:]:
        dname = Path(doc).name
        for ln, para in paragraphs(Path(doc).read_text(errors="replace")):
            for m in NAME.finditer(para):
                seg_end = len(para)
                # cites until the next sentence end or 160 chars
                window = para[m.end(): min(seg_end, m.end() + 160)]
                cut = re.search(r"\.\s", window)
                if cut:
                    window = window[: cut.start()]
                cites = CITE.findall(window)
                if not cites:
                    continue
                after = para[m.end(): m.end() + 400]
                d = DATE.search(after)
                spans = ",".join(a + ("-" + b if b else "") for a, b in cites)
                print(f"{dname}:{ln}: [{m.group(1)}] :{spans} | date={d.group(1) if d else '-'} | {window[:120]}")


if __name__ == "__main__":
    main()
