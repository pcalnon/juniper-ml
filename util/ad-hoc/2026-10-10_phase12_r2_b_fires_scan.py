# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12r2b.loIQUO/fires_scan.py
# Written by Lane 12-R2B (analysis review, adversarial, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Scan every JSON under the mirrored tree for watchdog-fire records and report the third field (clock start)."""
import json, os, sys
root = sys.argv[1]
def walk(o, path, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("fires", "all_fires") and isinstance(v, list):
                out.append((path + "/" + k, v))
            walk(v, path + "/" + k, out)
    elif isinstance(o, list):
        for i, v in enumerate(o[:50] if len(o) > 50 and not all(isinstance(x, (int, float, str, type(None), bool)) for x in o[:5]) else o):
            if isinstance(v, (dict, list)):
                walk(v, path + f"[{i}]", out)
census_v2 = []
for dp, dn, fn in os.walk(root):
    for f in fn:
        if not f.endswith(".json"):
            continue
        p = os.path.join(dp, f)
        try:
            with open(p) as fh:
                d = json.load(fh)
        except Exception as e:
            continue
        if isinstance(d, dict) and str(d.get("probe", "")).startswith("2026-10-04_f058_census_v2"):
            census_v2.append(p)
        out = []
        walk(d, "", out)
        for kp, v in out:
            if not v:
                print(os.path.relpath(p, root), kp, "EMPTY")
                continue
            thirds = []
            for x in v:
                if isinstance(x, list) and len(x) >= 3:
                    thirds.append(x[2])
                elif isinstance(x, dict):
                    thirds.append({k: x[k] for k in x if 'since' in k.lower() or 'clock' in k.lower()} or 'dict:' + ','.join(sorted(x.keys())))
                else:
                    thirds.append(('len', len(x) if isinstance(x, list) else type(x).__name__))
            nonnull = [t for t in thirds if t is not None]
            print(os.path.relpath(p, root), kp, "n=", len(v), "non-null third:", len(nonnull), (nonnull[:5] if nonnull else ""))
print("\nCENSUS v2 transcripts (probe field starts with 2026-10-04_f058_census_v2):", len(census_v2))
for p in sorted(census_v2):
    print("  ", os.path.relpath(p, root))
