# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R2A.LFK2b7/bin/inj_reader.py
# Written by Lane 12-R2A (measurement re-creation, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""My own reader of the failure-injection transcripts: gap from each failure to the next request of the same lane, and
(merge) to the next `tick`, read from each leg's `requests` list (not from the recorded gap_s fields)."""
import json
import sys

for path in sys.argv[1:]:
    with open(path) as fh:
        d = json.load(fh)
    print("==", path.rsplit("/", 1)[-1])
    for leg in d["legs"]:
        reqs = sorted(leg["requests"], key=lambda r: r["t"])
        print(" leg", leg["label"], leg["served"]["git_sha"][:8], "n requests", len(reqs), "max_rtt_end", leg.get("max_rtt_ms_end"))
        for inj in leg["injections"]:
            f = inj["fail"]
            lane = f["lane"]
            later = [r for r in reqs if r["lane"] == lane and r["t"] > f["t"] + 0.005]
            nxt = later[0] if later else None
            nxt_tick = next((r for r in later if r.get("reason") == "tick"), None)
            g = (nxt["t"] - f["t"]) if nxt else None
            gt = (nxt_tick["t"] - f["t"]) if nxt_tick else None
            reissue_to_tick = (nxt_tick["t"] - nxt["t"]) if (nxt and nxt_tick) else None
            # also check: is there any same-lane request between fail and next (there can't be by construction)
            print(
                f"  {lane:7s}/{inj['kind']:5s} seq={f.get("seq", f.get("n_intervals"))} bound={(min(120000, max(30000, 3 * inj['max_rtt_ms_before'])) / 1000 if inj.get('max_rtt_ms_before') else None)}"
                f" next: {g:.3f}s reason={nxt.get('reason') if nxt else None} stale={nxt.get('stale') if nxt else None}"
                f" | next tick: {gt if gt is None else round(gt, 3)}s (re-issue->tick {reissue_to_tick if reissue_to_tick is None else round(reissue_to_tick, 3)}s)"
                f" | recorded gap_s={inj.get('gap_s')} verdict={inj.get('verdict')} fires_s={inj.get('fires_s')}"
            )
