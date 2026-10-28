#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p16_wrap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 16: (1) the 16 over-long lines round 12's lanes flagged at 4dcd0cd7 -- are they gone at
cc2bd0ba? (2) the parent's and the PR draft's own wrap widths at 4dcd0cd7 (prose lines over 120, by band)."""

import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(tar):
    with tarfile.open(HERE / tar) as tf:
        return {m.name: tf.extractfile(m).read().decode("utf-8") for m in tf.getmembers() if m.isfile()}


old, new = load("r4d_8.tar"), load("cc2_8.tar")
L = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
H21 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md"
P = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
D = "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"
flagged = {L: [14969, 15005, 15012, 15026, 15052, 15098], H: [83, 101, 103, 114, 143, 210, 215, 216, 299], H21: [121]}
n = 0
for f, nums in flagged.items():
    ol = old[f].splitlines()
    nl = set(new[f].splitlines())
    for k in nums:
        n += 1
        t = ol[k - 1]
        print(f"{f.split('/')[-1][:30]}:{k} len {len(t)} still present verbatim at cc2bd0ba: {t in nl}")
print("flagged:", n)
for f in (L, H, H21):
    over = [(i + 1, len(x)) for i, x in enumerate(new[f].splitlines()) if len(x) > 120 and not x.lstrip().startswith(("|", "```"))]
    # restrict the ledger to Phase 16 (from its heading)
    if f == L:
        start = next(i for i, x in enumerate(new[f].splitlines()) if x.startswith("## Phase 16"))
        over = [o for o in over if o[0] > start]
    print(f"{f.split('/')[-1][:40]}: lines over 120 at cc2bd0ba (ledger: Phase 16 only; code fences not excluded): {len(over)} {over[:12]}")
for f in (P, D):
    ls = old[f].splitlines()
    bands = {"<=120": 0, "121-140": 0, "141-160": 0, ">160": 0}
    for x in ls:
        k = len(x)
        bands["<=120" if k <= 120 else "121-140" if k <= 140 else "141-160" if k <= 160 else ">160"] += 1
    print(f"{f.split('/')[-1][:40]} at 4dcd0cd7: lines by width {bands}")
