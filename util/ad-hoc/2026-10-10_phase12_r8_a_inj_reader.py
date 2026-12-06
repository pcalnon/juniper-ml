#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 8 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R8A.KEhEbh/bin/inj_reader.py
# Written by Lane 12-R8A (measurement re-creation, on round 7's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-R8A's own reader of the two failure-injection transcripts (data only).

For each leg and injection: the lane, the failure kind, the gap from the failure to the next request on
that lane (the first `after` entry's dt_s), and that request's reason.
"""
import json
import sys


def main():
    for f in sys.argv[1:]:
        with open(f, encoding="utf-8") as fh:
            d = json.load(fh)
        print("==", f.rsplit("/", 1)[-1], d.get("started_utc"), d.get("finished_utc"))
        for leg in d["legs"]:
            print(" leg", leg.get("label"), leg.get("base"), (leg.get("served") or {}).get("git_sha", "")[:8])
            for inj in leg.get("injections", []):
                after = inj.get("after") or []
                first = after[0] if after else None
                keys = sorted(inj.keys())
                if first is not None:
                    print(f"   {inj.get('lane'):8s} {inj.get('kind'):6s} gap={first.get('dt_s')} reason={first.get('reason')} stale={first.get('stale')}")
                else:
                    print(f"   {inj.get('lane')} {inj.get('kind')} NO-AFTER keys={keys}")


if __name__ == "__main__":
    main()
