# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/mut_release_trace.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Known-answer mutations of the release trace on a PACER transcript: would it report a release if one existed?"""
import copy, importlib.util, json, sys
from pathlib import Path

ADHOC = Path(sys.argv[1])
d = json.loads(Path(sys.argv[2]).read_text())
spec = importlib.util.spec_from_file_location("rt", ADHOC / "2026-10-05_f058_census_v2_release_trace.py")
rt = importlib.util.module_from_spec(spec)
sys.modules["rt"] = rt
spec.loader.exec_module(rt)


def summary(res):
    return {"releases": res["releases"], "own": len(res["own"]), "late": len(res["late"]), "unassigned": len(res["unassigned"]), "episodes": res["episodes"], "breaks": res["alternation_breaks"], "evicted": len(res["evictions"])}

base = rt.analyze(d)
print("base", summary(base))
raw = d["raw"]
# Requests in flight and answered, to place a mid-request release like a running= guard's runningOff.
req = {}
for t, k, rid, _p in raw["req"]:
    r = req.setdefault(rid, {"tW": None, "tEnd": None, "end": None})
    if k == "W" and r["tW"] is None:
        r["tW"] = t
    elif k in ("A", "X") and r["end"] is None:
        r["end"], r["tEnd"] = k, t
answered = sorted([(rid, r) for rid, r in req.items() if r["end"] == "A" and r["tW"] is not None], key=lambda x: x[1]["tW"])

# (1) a guarded lane in miniature: for 10 answered requests, disable at W (thunk) and release 40 ms before A (thunk).
m = copy.deepcopy(d)
for rid, r in answered[100:110]:
    m["raw"]["lane"].append([r["tW"], False, True, ""])
    m["raw"]["lane"].append([r["tEnd"] - 40, True, False, ""])
r1 = rt.analyze(m)
print("(1) 10 guard cycles added:", summary(r1), "-> expect releases 10, own 10")
# (2) one late release: an eviction (A->X) of request k, and a thunk release while k+1 is in flight, k+1 not answered within 100 ms
m = copy.deepcopy(d)
(k, rk), (k1, rk1) = answered[150], answered[151]
for rec in m["raw"]["req"]:
    if rec[2] == k and rec[1] == "A":
        rec[1] = "X"
        rec[0] = rk1["tW"]  # evicted when its successor entered watched
t_rel = rk1["tW"] + 0.5 * (rk1["tEnd"] - rk1["tW"])
m["raw"]["lane"].append([rk1["tW"] - 1, False, True, ""])
m["raw"]["lane"].append([t_rel, True, False, ""])
r2 = rt.analyze(m)
print("(2) one eviction + a late release under its successor:", summary(r2), "late", [(x["evicted"], x["under"]) for x in r2["late"]], "-> expect late 1 (", k, "under", k1, ")" if (rk1["tEnd"] - t_rel) > 100 else "(successor answers within own-ms)")
# (3) the gate's own True->False write moved 3 ms off its gate record: it becomes a 'release'
m = copy.deepcopy(d)
gate_false = [g[0] for g in m["raw"]["gate"] if g[1] is True and g[2] is False]
for rec in m["raw"]["lane"]:
    if rec[1] is True and rec[2] is False and rec[3] == "" and rec[0] in gate_false:
        rec[0] += 3
r3 = rt.analyze(m)
print("(3) gate's write logged 3 ms from its gate record:", summary(r3), "-> the 2 ms tolerance is what excludes it")
# (4) the gate record dropped (a lane written by something the reader does not know as the gate)
m = copy.deepcopy(d)
m["raw"]["gate"] = [g for g in m["raw"]["gate"] if not (g[1] is True and g[2] is False)]
r4 = rt.analyze(m)
print("(4) gate record of the release dropped:", summary(r4))
