# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/mut_totals.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Mutation checks of 2026-10-10_pacer_census_totals.py (frozen copy): does it count what the page did?"""
import copy, importlib.util, json, sys, tempfile, os
from pathlib import Path

ADHOC = Path(sys.argv[1])
TRANSCRIPT = Path(sys.argv[2])


def load(name, fn):
    spec = importlib.util.spec_from_file_location(name, ADHOC / fn)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m

tot = load("pacer_census_totals", "2026-10-10_pacer_census_totals.py")
shim = load("f058_census_v2_shim", "2026-10-04_f058_census_v2_shim.py")
d = json.loads(TRANSCRIPT.read_text())
tmpdir = tempfile.mkdtemp(dir=os.environ.get("SCR"))

def run(dd):
    p = Path(tmpdir) / "m.json"
    p.write_text(json.dumps(dd))
    return tot.totals(p, shim)

base = run(d)
print("base whole", base["whole"], "windows", base["windows_sum"])
req = d["raw"]["req"]
# pick an A record of a request that entered W inside the idle window
lo, hi = d["idle_window_ms"]
recs = shim.classify(req)
in_idle = sorted([r for r in recs.values() if r["tW"] is not None and lo <= r["tW"] < hi and r["end"] == "A" and r["tEnd"] <= hi], key=lambda r: r["tW"])
target = in_idle[len(in_idle) // 2]["id"]
print("target request", target)

# (a) its A becomes X: whole answered -1, evicted +1; idle window evicted +1
m = copy.deepcopy(d)
for rec in m["raw"]["req"]:
    if rec[2] == target and rec[1] == "A":
        rec[1] = "X"
ra = run(m)
print("(a) A->X  whole", ra["whole"], "idle", ra["per_window"]["idle"], "windows", ra["windows_sum"])
ok_a = ra["whole"]["evicted"] == base["whole"]["evicted"] + 1 and ra["whole"]["answered"] == base["whole"]["answered"] - 1 and ra["per_window"]["idle"]["evicted"] == 1
# (b) its A dropped: open at close +1
m = copy.deepcopy(d)
m["raw"]["req"] = [rec for rec in m["raw"]["req"] if not (rec[2] == target and rec[1] == "A")]
rb = run(m)
print("(b) A dropped  whole", rb["whole"], "idle", rb["per_window"]["idle"])
ok_b = rb["whole"]["open_at_close"] == base["whole"]["open_at_close"] + 1 and rb["whole"]["answered"] == base["whole"]["answered"] - 1
# (c) an R record (pruned and re-added) inserted for it before its A: no change
m = copy.deepcopy(d)
idx = next(i for i, rec in enumerate(m["raw"]["req"]) if rec[2] == target and rec[1] == "A")
m["raw"]["req"].insert(idx, [m["raw"]["req"][idx][0] - 1, "R", target, 0])
rc = run(m)
ok_c = rc["whole"] == base["whole"] and rc["windows_sum"] == base["windows_sum"]
print("(c) R inserted  whole", rc["whole"], ok_c)
# (d) a second W for an existing request (re-added): no new request
m = copy.deepcopy(d)
m["raw"]["req"].insert(idx, [m["raw"]["req"][idx][0] - 2, "W", target, 0])
rd = run(m)
ok_d = rd["whole"] == base["whole"]
print("(d) duplicate W  whole", rd["whole"], ok_d)
# (e) an X before the A for the same request (evicted, then a stray A): first end wins -> evicted
m = copy.deepcopy(d)
m["raw"]["req"].insert(idx, [m["raw"]["req"][idx][0] - 1, "X", target, 0])
re_ = run(m)
print("(e) X then A  whole", re_["whole"])
print("RESULTS a,b,c,d:", ok_a, ok_b, ok_c, ok_d)
