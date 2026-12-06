# Archived 2026-10-29: Phase 16 review, round 17, The orchestrator of round 17 (its assembly of the round-17 common brief and pass template, its run of the lane archive with its excludes, its count of the primaries' reflog entries, and its diagnosis of a pass window's wrap) (lane 'o').
# Its own probe, copied from the lane's scratch path 'g5_hand_edit_brief_builder.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Hand edit for gate G5 (decision D12) of round 17's archived common-brief builder: its line 23 (24 after the marker)
holds the cascor primary's path in a plain string, a form the rewrite tool refuses, so it becomes an f-string that
derives the home directory from Path.home(), and a header line after the archiver's three records the archived text,
with <home> for the home directory. Run once from the worktree root; it refuses if the file is not as archived."""

import sys
from pathlib import Path

f = Path("util/ad-hoc/2026-10-29_phase16_r17_o_r17_build_common_brief.py")
lines = f.read_text(encoding="utf-8").split("\n")
home = str(Path.home())
old = lines[22]
needle = "\"- **juniper-cascor and juniper-data**, the primaries at `" + home + "/Development/python/Juniper/juniper-cascor`"
if not old.lstrip().startswith(needle) or "{" in old or lines[3].startswith("# Edited"):
    sys.exit("not as archived")
new = old.replace("\"- **juniper-cascor", "f\"- **juniper-cascor", 1).replace("`" + home + "/", "`{Path.home()}/", 1)
archived = old.strip().replace(home, "<home>")
marker = (
    "# Edited 2026-10-29 by hand for gate G5 (decision D12): line 24's cascor primary path derives from Path.home() "
    "(the rewrite tool refuses a path inside a longer string); as archived it read " + archived
)
lines[22] = new
lines.insert(3, marker)
f.write_text("\n".join(lines), encoding="utf-8")
print("edited; line 24 now:", new[:120])
