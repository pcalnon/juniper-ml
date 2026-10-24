# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12B2.PE50ln/push_walk.py
# Written by Lane 12-B2 (analysis review, adversarial on universal claims and omissions), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Compare a push-order walk of a census transcript's lane records with the release trace's innermost selection.

Push order is the order the shim appended records to ``raw.lane``. The innermost selection keeps only thunk
('' types) and SET_LAYOUT records, sorted by entry time. Item 24 (Phase 11) asked for exactly this comparison.
"""
import json
import sys

for path in sys.argv[1:]:
    with open(path) as fh:
        d = json.load(fh)
    lane = d["raw"]["lane"]
    # push-order walk: every record, in append order; a change is a record whose before != after
    walk = []
    state = None
    breaks_push = 0
    for t, before, after, types in lane:
        if state is not None and before != state and before is not None:
            # record's before disagrees with the state the walk holds: a missing change upstream
            breaks_push += 1
        if before != after:
            if state != after:
                walk.append((t, after))
            state = after
    inner = sorted(((t, i, b, a) for i, (t, b, a, ty) in enumerate(lane) if ty in ("", "SET_LAYOUT")), key=lambda x: (x[0], x[1]))
    inner_changes = []
    st = None
    for t, _i, b, a in inner:
        if st != a:
            inner_changes.append((t, a))
        st = a
    seq_walk = [a for _t, a in walk]
    seq_inner = [a for _t, a in inner_changes]
    # pair them up by order; report first divergence
    div = None
    for k, (x, y) in enumerate(zip(seq_walk, seq_inner)):
        if x != y:
            div = k
            break
    print(path)
    print("  records", len(lane), "push-walk changes", len(walk), "innermost changes", len(inner_changes), "push-order before-mismatches", breaks_push)
    print("  same value sequence:", seq_walk == seq_inner, "first divergence index", div)
    if len(walk) == len(inner_changes):
        dts = [abs(a[0] - b[0]) for a, b in zip(walk, inner_changes)]
        print("  max |t_walk - t_inner| ms:", max(dts) if dts else None)
