# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A1.zSMUqG/deps_diff.py
# Written by Lane 12-A1 (measurement re-creation, source-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Callback-set difference between two captured _dash-dependencies JSON files (read-only).

Usage: python3 -B deps_diff.py <a.json> <b.json>
Signature per callback: output, sorted inputs, sorted state, clientside flag, running keys.
Prints counts, and the callbacks only in A and only in B.
"""
import json
import sys


def load(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, dict):
        for key in ("dependencies", "callbacks", "data", "body"):
            if key in data and isinstance(data[key], list):
                return data[key]
        raise SystemExit(f"{path}: dict without a callback list; keys={sorted(data)[:10]}")
    return data


def dep(d):
    return f"{d.get('id')}.{d.get('property')}" if isinstance(d, dict) else str(d)


def sig(cb):
    return (
        cb.get("output"),
        tuple(sorted(dep(d) for d in cb.get("inputs", []))),
        tuple(sorted(dep(d) for d in cb.get("state", []))),
        bool(cb.get("clientside_function")),
        tuple(sorted((cb.get("running") or {}).keys())) if isinstance(cb.get("running"), dict) else bool(cb.get("running")),
    )


a, b = load(sys.argv[1]), load(sys.argv[2])
sa, sb = {}, {}
for cb in a:
    sa.setdefault(sig(cb), 0)
    sa[sig(cb)] += 1
for cb in b:
    sb.setdefault(sig(cb), 0)
    sb[sig(cb)] += 1
print(f"A={len(a)} callbacks, B={len(b)} callbacks")
only_a = [s for s in sa if s not in sb]
only_b = [s for s in sb if s not in sa]
print(f"only in A: {len(only_a)}")
for s in only_a:
    print("  -", s[0][:160], "| in:", s[1], "| clientside:", s[3], "| running:", s[4])
print(f"only in B: {len(only_b)}")
for s in only_b:
    print("  +", s[0][:160], "| in:", s[1], "| clientside:", s[3], "| running:", s[4])
ws = [cb.get("websocket") for cb in a + b if cb.get("websocket")]
print("callbacks with websocket flag set:", len(ws))
