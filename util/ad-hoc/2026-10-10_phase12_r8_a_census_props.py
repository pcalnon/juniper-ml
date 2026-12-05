#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 8 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R8A.KEhEbh/bin/census_props.py
# Written by Lane 12-R8A (measurement re-creation, on round 7's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R8A's own reader of the census transcripts' per-request records (data only).

The shim logs [t_ms, kind, id, props] per feeder request event; kind A = answer taken, X = evicted,
W = in flight, R = re-added. props = number of output ids the answer's executionResult.data carried.
On the merge the feeder has two outputs (the metrics store and the ack, the ack written on every path),
so props == 2 marks an answer that wrote the store. On the parent the feeder has one output.
Reports, per file: the served sha, answers by props count, and the time and id of each answer with
the maximal props count.
"""
import collections
import json
import sys


def main():
    for f in sys.argv[1:]:
        with open(f, encoding="utf-8") as fh:
            d = json.load(fh)
        raw = d.get("raw") or {}
        req = raw.get("req") or []
        ends = {}
        for t, kind, rid, props in req:
            if kind in ("A", "X"):
                ends[rid] = (kind, t, props)
        answers = [(rid, t, p) for rid, (k, t, p) in ends.items() if k == "A"]
        evicted = sum(1 for k, _t, _p in ends.values() if k == "X")
        by = collections.Counter(p for _r, _t, p in answers)
        mx = max(by) if by else None
        first_ts = sorted(t for _r, t, _p in answers)[:1]
        print(f"{f.rsplit('/', 1)[-1]}: sha={str(d.get('served_sha'))[:8]} answers={len(answers)} evicted={evicted} props={dict(sorted(by.items()))}")
        if mx is not None:
            hits = sorted((t, rid) for rid, t, p in answers if p == mx)
            print(f"   max props={mx}: {len(hits)} answers, first at t={hits[0][0]} ms (id {hits[0][1]}), last at t={hits[-1][0]} ms; first answer overall at t={first_ts[0]} ms")
            if len(hits) <= 6:
                print(f"   all max-props answers: {hits}")


if __name__ == "__main__":
    main()
