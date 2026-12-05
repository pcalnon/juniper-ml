# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-B (adversarial: what the port adds, and how it fits main) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probe_fi_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-B probe: count the injections per leg in the failure-injection JSON files and print each
injection's lane, kind, verdict and gap to the next request, plus the shape of one injection record."""
import json
import sys

for p in sys.argv[1:]:
    print("=" * 20, p.rsplit("/", 1)[-1])
    with open(p) as f:
        d = json.load(f)
    print("args:", {k: v for k, v in d.get("args", {}).items() if k not in ("adhoc_dir",)})
    total = {}
    for leg in d["legs"]:
        inj = leg.get("injections", [])
        total[leg["label"]] = len(inj)
        print(f"-- leg {leg['label']} served {leg.get('served', {}).get('git_sha', '')[:8]} injections={len(inj)}")
        if inj:
            print("   keys of an injection:", sorted(inj[0].keys()))
        for i, r in enumerate(inj):
            summary = {}
            for k in ("lane", "kind", "failure", "target", "verdict", "gap_s", "gap_to_next_request_s", "next_reason", "next_request", "stale_bound_ms", "bound_ms"):
                if k in r:
                    summary[k] = r[k]
            # also print any key containing 'gap' or 'verdict' or 'reason'
            for k, v in r.items():
                if any(s in k for s in ("gap", "verdict", "reason", "kind", "lane", "fail")) and k not in summary:
                    if not isinstance(v, (list, dict)):
                        summary[k] = v
            print(f"   [{i}]", summary)
    print("TOTAL per leg:", total)
