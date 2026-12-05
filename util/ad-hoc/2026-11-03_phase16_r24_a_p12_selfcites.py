# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_selfcites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: list citations of h1025's, the parent's and the ledger's own line numbers in the living
documents at da8a682d (h1025, the parent, the PR body draft, the archive record and the ledger's Phase 16 text),
with whether the citation is dated ("at `<sha>`" within 60 characters after it).

Usage: python3 p12_selfcites.py <tree root>
"""

import re
import sys
from pathlib import Path

D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "h1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "parent": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "pr": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "archive": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
}
RX = re.compile(r"(h1025|h1025's|this file's|the parent's|O13's|the ledger's|this ledger's)[^`]{0,40}`:(\d+)(?:-(\d+))?`")
DATED = re.compile(r"at `[0-9a-f]{8}`")


def main():
    root = Path(sys.argv[1])
    for key, rel in FILES.items():
        text = (root / rel).read_text(encoding="utf-8")
        joined = re.sub(r"\n\s*(?:> )?", " ", text)
        for m in RX.finditer(joined):
            after = joined[m.end():m.end() + 80]
            dated = bool(DATED.search(after))
            print(f"{key}: {m.group(0)[:90]!r} dated={dated} …{after[:70]!r}")


if __name__ == "__main__":
    main()
