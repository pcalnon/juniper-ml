# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/episodes_by_writer.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Who opened and who closed each disabled episode in a census transcript: the guard (running=), the gate, or a fire."""
import importlib.util, json, sys
from pathlib import Path

ADHOC = Path(sys.argv[1])
d = json.loads(Path(sys.argv[2]).read_text())
spec = importlib.util.spec_from_file_location("rt", ADHOC / "2026-10-05_f058_census_v2_release_trace.py")
rt = importlib.util.module_from_spec(spec)
sys.modules["rt"] = rt
spec.loader.exec_module(rt)
raw = d["raw"]
gate_true = sorted(t for t, _b, v in raw["gate"] if v is True)
gate_false = sorted(t for t, _b, v in raw["gate"] if v is False)
fires = sorted(t for t, _b, _s in raw["fires"])


def near(ts, t, ms=2):
    return any(abs(x - t) <= ms for x in ts)

inner = sorted(((t, i, b, a) for i, (t, b, a, ty) in enumerate(raw["lane"]) if ty in ("", "SET_LAYOUT")), key=lambda x: (x[0], x[1]))
opens = [(t) for t, _i, b, a in inner if a is True and b is not True]
closes = [(t) for t, _i, b, a in inner if a is False and b is True]
o_gate = sum(1 for t in opens if near(gate_true, t))
c_gate = sum(1 for t in closes if near(gate_false, t))
c_fire = sum(1 for t in closes if near(fires, t))
print(f"episodes {len(rt.disabled_episodes(rt.lane_timeline(raw['lane'])))}; disables {len(opens)} (by the gate {o_gate}, so by the guard {len(opens) - o_gate}); enables {len(closes)} (by the gate {c_gate}, by a fire {c_fire}, so releases {len(closes) - c_gate - c_fire})")
