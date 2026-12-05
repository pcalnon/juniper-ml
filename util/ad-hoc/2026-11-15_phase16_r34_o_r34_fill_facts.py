# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_fill_facts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fill round 34's own figures into the record's and the archive section's sources from their placeholder templates
(``orch/r34_{record,archive}_src_tmpl.txt``), and into the spec's three sources from theirs
(``orch/r34_src_{h1025,ledger,rest}_tmpl.txt``), so that the facts re-read right before the final build, lane o's
archive figures, the landing's figures and the G-TMP count measured on the staged tree go in without a hand edit;
the builder's four figures (@@PRPATHS@@, @@LINKFILES@@, @@ONUM@@, @@OEXCL@@) are left for ``r34_build_pass.py``.
Every key given must occur in at least one template, and none of a template's own may be left. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_fill_facts.py KEY=value [KEY=value ...]

Edited after the move by the session that writes round 34's pass, which found, from its fork's return, that the
fork's drafts of the spec's three sources carry the final read's time, the landing's figures and the G-TMP count as
placeholders, which round 33's fill, reaching the record and the archive section only, would have left in the pass;
the drafts were renamed as those three templates, and this fill writes the sources the build tool reads. Its moved
form is ``orch/pre_hand/r34_fill_facts.py.moved.txt``.
"""

import re
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round34/orch")
BUILDER_KEYS = ("PRPATHS", "LINKFILES", "ONUM", "OEXCL")
# Every unfilled name, whatever stands before it (Lane 16P-R34A's NIT 21).
PLACEHOLDER = re.compile(r"@@([A-Z][A-Z0-9_]*)@@")
# Each template and the source it fills.
TEMPLATES = (
    ("r34_record_src_tmpl.txt", "r34_record_src.txt"),
    ("r34_archive_src_tmpl.txt", "r34_archive_src.txt"),
    ("r34_src_h1025_tmpl.txt", "r34_src_h1025.txt"),
    ("r34_src_ledger_tmpl.txt", "r34_src_ledger.txt"),
    ("r34_src_rest_tmpl.txt", "r34_src_rest.txt"),
)


def main():
    values = dict(arg.split("=", 1) for arg in sys.argv[1:])
    used = set()
    for tmpl, out in TEMPLATES:
        text = (ORCH / tmpl).read_text(encoding="utf-8")
        for key, val in values.items():
            if f"@@{key}@@" in text:
                used.add(key)
                text = text.replace(f"@@{key}@@", val)
        left = sorted(set(t for t in PLACEHOLDER.findall(text) if t not in BUILDER_KEYS))
        if left:
            sys.exit(f"{tmpl}: unfilled: {left}")
        (ORCH / out).write_text(text, encoding="utf-8")
    unused = sorted(set(values) - used)
    if unused:
        sys.exit(f"keys in no template: {unused}")
    print(f"filled {sorted(used)}")


if __name__ == "__main__":
    main()
