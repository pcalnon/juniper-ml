# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/gate_check.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Known-answer check of 2026-10-10_pacer_full_mode_cadence.predicted_fetch against canopy's OWN handler gate.

Builds DashboardManager from <canopy src>, replaces ``requests.get`` in its module with a recorder, and calls
``_update_metrics_store_handler`` exactly as the live callback does for each request: on the merge (``label`` pacer)
with ``n=seq`` and ``trigger=_metrics_store_trigger(request)``; on the parent with ``n=n_intervals`` and
``trigger=changedPropIds[0]`` (``ctx.triggered[0]['prop_id']``). A request FETCHED iff requests.get was called.
"""
import importlib.util, json, sys

src, label, cadence_json, adhoc = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
sys.path.insert(0, src)
import frontend.dashboard_manager as dmmod  # noqa: E402
from frontend.dashboard_manager import DashboardManager  # noqa: E402

spec = importlib.util.spec_from_file_location("fm", adhoc + "/2026-10-10_pacer_full_mode_cadence.py")
fm = importlib.util.module_from_spec(spec)
sys.modules["fm"] = fm
spec.loader.exec_module(fm)

calls = []


class FakeResp:
    ok = True
    status_code = 200
    content = b"[]"

    def json(self):
        return [{"epoch": 1}]


def fake_get(url, *a, **k):
    calls.append(url)
    return FakeResp()

dmmod.requests.get = fake_get
dm = DashboardManager({"title": "t", "update_interval": 1000, "server": {"host": "localhost", "port": 8050}})
mode = {"mode": "full", "window_size": 500}


def actual(req_fields):
    n0 = len(calls)
    if label == "pacer":
        request = {"seq": req_fields.get("seq"), "reason": req_fields.get("reason"), "stale": req_fields.get("stale")}
        if req_fields.get("_no_reason"):
            request.pop("reason")
        dm._update_metrics_store_handler(n=request.get("seq"), display_mode_state=mode, current_metrics=[{"epoch": 0}], trigger=dm._metrics_store_trigger(request), ws_live=False)
    else:
        changed = req_fields.get("changed") or []
        trig = changed[0] if changed else ""
        dm._update_metrics_store_handler(n=req_fields.get("n_intervals"), display_mode_state=mode, current_metrics=[{"epoch": 0}], trigger=trig, ws_live=False)
    return len(calls) > n0

with open(cadence_json) as fh:
    d = json.load(fh)
leg = next(l for l in d["legs"] if l["label"] == label)
rows = [dict(r) for r in leg["requests"]]
# Synthetic edge cases the legs did not produce
if label == "pacer":
    rows += [
        {"seq": 0, "reason": "tick", "stale": False, "changed": [], "_tag": "seq 0 tick"},
        {"seq": 0, "_no_reason": True, "reason": None, "stale": None, "changed": [], "_tag": "layout seq-0 (no reason)"},
        {"seq": None, "reason": "tick", "stale": False, "changed": [], "_tag": "seq None tick"},
        {"seq": 20, "reason": "stale", "stale": True, "changed": [], "_tag": "stale seq 20"},
        {"seq": 21, "reason": "stale", "stale": True, "changed": [], "_tag": "stale seq 21"},
        {"seq": 23, "reason": "extra", "stale": True, "changed": [], "_tag": "extra stale seq 23"},
    ]
else:
    rows += [
        {"n_intervals": 0, "changed": ["metrics-store-interval.n_intervals"], "_tag": "n 0 tick"},
        {"n_intervals": 13, "changed": ["metrics-store-interval.n_intervals", "metrics-panel-display-mode-store.data"], "_tag": "tick+mode, tick first"},
        {"n_intervals": 13, "changed": ["metrics-panel-display-mode-store.data", "metrics-store-interval.n_intervals"], "_tag": "mode+tick, mode first"},
        {"n_intervals": 13, "changed": [], "_tag": "no changed (initial)"},
    ]
mismatch = 0
for r in rows:
    fields = {k: v for k, v in r.items() if k in ("seq", "reason", "stale", "n_intervals", "changed")}
    if label == "pacer":
        fields = {"seq": r.get("seq"), "reason": r.get("reason"), "stale": r.get("stale"), "changed": r.get("changed")}
    else:
        fields = {"n_intervals": r.get("n_intervals"), "changed": r.get("changed")}
    pred = fm.predicted_fetch(fields)
    act = actual(r)
    tag = r.get("_tag", "live")
    if pred != act:
        mismatch += 1
    if tag != "live" or pred != act:
        print(f"{label} {tag}: fields={ {k: v for k, v in fields.items() if k != 'changed'} } changed={fields.get('changed')} predicted={pred} handler={act} {'MATCH' if pred == act else 'MISMATCH'}")
live = [r for r in rows if "_tag" not in r]
print(f"{label}: live requests {len(live)}; mismatches overall {mismatch}")
