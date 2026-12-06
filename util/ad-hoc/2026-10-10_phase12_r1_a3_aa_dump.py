# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/aa_dump.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/unused-import: an import nothing reads is gone; py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
import json, sys
with open(sys.argv[1]) as fh:
    d = json.load(fh)
print("args", d["args"], d["started_utc"], d["finished_utc"])
for leg in d["legs"]:
    print("== leg", leg["label"], leg["served"], "server_before_page", leg.get("server_before_page"), "start", leg.get("start"), "flag_on", leg.get("flag_on"), "stop", leg.get("stop"), "flag_off", leg.get("flag_off"), "page_open_utc", leg.get("page_open_utc"))
    print("   verdicts", leg["verdicts"])
    print("   round_trip_ms", leg["round_trip_ms"])
    rt = leg["status_bar_round_trips"]
    ends = [r["response_end_ms"] for r in rt]
    print("   rtts (s):", [round(e / 1000, 1) for e in ends])
    al = leg["allow_samples"]
    de = leg["deny_samples"]
    live = [s for s in al if s["is_running"] and s["flag"]]
    en = [s for s in al if s["button_disabled"] is False]
    print(f"   allow n={len(al)} live={len(live)} enabled={len(en)} first_enabled={en[0]['t_s'] if en else None} last_sample_enabled={al[-1]['button_disabled'] is False}")
    print("   enabled-run:", [s["t_s"] for s in en][:3], '...', [s["t_s"] for s in en][-3:], "any disabled after first enabled:", any(s["button_disabled"] is not False for s in al if en and s["t_s"] > en[0]["t_s"]))
    bar = [(s["t_s"], s["status_text"]) for s in al if s["status_text"] != "Stopped"]
    print("   first non-Stopped bar sample:", bar[:2])
    print("   deny n=", len(de), "first disabled", next((s["t_s"] for s in de if s["button_disabled"] is True), None), "texts", sorted({s["status_text"] for s in de}))
    print("   is_running at allow samples:", sum(1 for s in al if s["is_running"]), "flag:", sum(1 for s in al if s["flag"]))
    print("   first allow samples", al[:2])
