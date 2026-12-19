# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_drafts_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 35 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 35's lane-o archive had run.
"""Round 35's check fork (session 74ae8526): compare each source the drafting fork drafted, as it stands in
``tmp/phase16-round35/orch/``, with its copy kept as returned in ``orch/fork_drafts/``, byte for byte, and print each
pair's state and both sha256s. Read-only. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_check/fc_drafts_cmp.py
"""

import hashlib
from pathlib import Path

ORCH = Path("tmp/phase16-round35/orch")
NAMES = ["r35_findings_rederived.md", "r35_src_h1025_tmpl.txt", "r35_src_ledger_tmpl.txt", "r35_src_rest_tmpl.txt",
         "r35_record_part1.txt", "r35_record_part2.txt", "r35_archive_src_tmpl.txt", "template_doc_src.txt",
         "banner_h1115f_src.txt", "banner_h1115r_src.txt", "r35_fill_values_pass1.json"]
same = 0
for name in NAMES:
    a, b = ORCH / name, ORCH / "fork_drafts" / name
    ha = hashlib.sha256(a.read_bytes()).hexdigest()[:12]
    hb = hashlib.sha256(b.read_bytes()).hexdigest()[:12]
    ok = a.read_bytes() == b.read_bytes()
    same += ok
    print(f"{'SAME' if ok else 'DIFF'}  {name}  {ha} {hb}")
print(f"TOTAL {same} of {len(NAMES)} equal to their kept drafts")
