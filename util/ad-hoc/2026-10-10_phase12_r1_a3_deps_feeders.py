# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/deps_feeders.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
import json, sys, glob, os
D = sys.argv[1]
for f in sorted(glob.glob(os.path.join(D, '*dash_dependencies*.json'))):
    with open(f) as fh:
        deps = json.load(fh)
    print('==', os.path.basename(f), 'n=', len(deps))
    for e in deps:
        o = str(e['output'])
        ins = [(d['id'], d['property']) for d in e['inputs']]
        st = [(d['id'], d['property']) for d in e.get('state', [])]
        hit = ('metrics-panel-metrics-store.data' in o) or ('top-status-display.children' in o)
        ref = any('top-status-display' in str(x) or 'metrics-panel-metrics-store' in str(x) for x in ins + st)
        if hit or ref:
            print('  OUT', o, '| IN', ins, '| ST', st, '| running', bool(e.get('running')), '| cs', (e.get('clientside_function') or {}).get('function_name', '')[:12] if e.get('clientside_function') else None)
