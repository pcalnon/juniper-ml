# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/fi_dump.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
import json, sys
with open(sys.argv[1]) as fh:
    d = json.load(fh)
print('args', {k: v for k, v in d['args'].items() if k != 'leg'}, d['args'].get('leg'))
for leg in d['legs']:
    print('== leg', leg['label'], leg['served'], 'shim', leg.get('shim'), 'max_rtt_end', leg.get('max_rtt_ms_end'))
    reqs = leg['requests']
    print('   n requests', len(reqs), 'by lane', {l: sum(1 for r in reqs if r['lane'] == l) for l in ('metrics', 'status')})
    for inj in leg['injections']:
        print('  INJ', inj['lane'], inj['kind'], 'verdict', inj.get('verdict'), '| why', inj.get('why'))
        print('     max_rtt_before', inj.get('max_rtt_ms_before'), 'fail', inj.get('fail'))
        print('     next', inj.get('next'))
        aft = inj.get('after') or []
        print('     after n', len(aft), [(a.get('dt_s'), a.get('reason', a.get('n_intervals')), a.get('seq'), a.get('stale')) for a in aft[:8]])
        if 'fires_s' in inj:
            print('     fires_s', inj.get('fires_s'), 'lane_changes', inj.get('lane_changes'), inj.get('shim_error'))
