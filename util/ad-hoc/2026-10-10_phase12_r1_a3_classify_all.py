# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/classify_all.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Known answers for classify / feeder_count on EVERY callback each leg registers, bodies shaped from the captures,
plus judge cases the repo's selftest lacks."""
import importlib.util, json, sys
from pathlib import Path

ADHOC = Path(sys.argv[1])
CAPS = sys.argv[2:]


def load(name, fn):
    spec = importlib.util.spec_from_file_location(name, ADHOC / fn)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m

fi = load("fi", "2026-10-10_pacer_failure_injection.py")
fm = load("fm", "2026-10-10_pacer_full_mode_cadence.py")


def value_for(dep):
    if dep["id"] in ("metrics-store-request", "status-bar-request"):
        return {"seq": 5, "issued_at": 1.0, "reason": "tick", "extra_key": None, "stale": False}
    if dep["property"] == "n_intervals":
        return 10
    return None


for cap in CAPS:
    with open(cap) as fh:
        deps = json.load(fh)
    hits = {"metrics": [], "status": []}
    fm_hits = []
    for e in deps:
        ins = [dict(id=d["id"], property=d["property"], value=value_for(d)) for d in e["inputs"]]
        body = json.dumps({"output": e["output"], "outputs": [], "inputs": ins, "state": [], "changedPropIds": [f"{ins[0]['id']}.{ins[0]['property']}"] if ins else []})
        lane, _detail = fi.classify(body)
        if lane:
            hits[lane].append(e["output"][:70])
        if fm.feeder_count(body) is not None:
            fm_hits.append(e["output"][:70])
    print(Path(cap).name, "| classify metrics:", hits["metrics"], "| status:", [h[:40] + "…" for h in hits["status"]], "| feeder_count:", fm_hits)

# judge cases the selftest lacks
cases = [
    ("pacer", {"lane": "status", "kind": "abort", "max_rtt_ms_before": None, "gap_s": 30.4, "next": {"stale": True, "reason": "stale"}, "after": [{"stale": True, "reason": "stale"}, {"reason": "tick"}]}, "AS-PREDICTED", "no maxRtt recorded -> 30 s floor"),
    ("pacer", {"lane": "metrics", "kind": "500", "max_rtt_ms_before": 4000, "gap_s": 28.9, "next": {"stale": True, "reason": "stale"}, "after": [{"stale": True}, {"reason": "tick"}]}, "DIFFERS", "gap 1.1 s under the bound"),
    ("pacer", {"lane": "metrics", "kind": "500", "max_rtt_ms_before": 60000, "gap_s": 121.0, "next": {"stale": True}, "after": [{"stale": True}, {"reason": "tick"}]}, "AS-PREDICTED", "bound capped at 120 s"),
    ("pacer", {"lane": "metrics", "kind": "500", "max_rtt_ms_before": 4000, "gap_s": 1.0, "next": {"n_intervals": 12}, "after": [{"n_intervals": 12}, {"n_intervals": 13}]}, "DIFFERS", "pacer label, leg served the parent"),
    ("parent", {"lane": "status", "kind": "500", "gap_s": 37.0}, "DIFFERS", "parent label, leg served the pacer (status/500)"),
    ("parent", {"lane": "metrics", "kind": "abort", "gap_s": 34.0}, "AS-PREDICTED", "parent label, leg served the pacer (metrics/abort): BLIND, as the docstring says"),
    ("parent", {"lane": "metrics", "kind": "abort", "gap_s": 41.5}, "DIFFERS", "parent metrics/abort too late"),
    ("parent", {"lane": "metrics", "kind": "abort", "gap_s": 29.9}, "DIFFERS", "parent metrics/abort too early"),
    ("parent", {"lane": "status", "kind": "abort", "gap_s": 3.0}, "DIFFERS", "parent status gap exactly 3.0"),
    ("pacer", {"lane": "metrics", "kind": "abort", "max_rtt_ms_before": 4000, "gap_s": 30.6, "next": {"stale": True, "reason": "extra"}, "after": [{"stale": True, "reason": "extra"}, {"reason": "tick"}]}, "AS-PREDICTED", "re-issue as 'extra' (mode changed) still stale"),
    ("pacer", {"lane": "metrics", "kind": "abort", "max_rtt_ms_before": 4000, "gap_s": 30.6, "next": {"stale": True, "reason": "stale"}, "after": [{"stale": True, "reason": "stale"}, {"stale": True, "reason": "stale"}]}, "DIFFERS", "re-issues keep failing, never a tick"),
]
ok = 0
for label, inj, want, why in cases:
    got = fi.judge(label, inj)[0]
    ok += got == want
    print(f"{'PASS' if got == want else 'FAIL'} judge {label} [{why}]: got {got}, want {want}")
print(f"{ok} of {len(cases)} extra judge cases as expected")
