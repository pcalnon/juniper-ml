#!/usr/bin/env python3
"""Tally O8a's first-step probe: per reply shape, model and thinking level, defects found, false alarms, discards and cost.

Project:     juniper-ml
Sub-Project: orchestrator (O8a, the adversarial checker replayed)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-27
Status:      ad-hoc, analysis
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.17;
             juniper-orchestrator's util/ad-hoc/2026-12-27_o8a_checker_first_step.py, whose JSON rows it reads

"found" counts a kept finding on a defective unit, whatever it names; "flagged" a kept finding on a sound unit.

Usage: python3 util/ad-hoc/2026-12-27_orch_o8a_first_step_tally.py ROWS.jsonl ...
"""

import json, sys, collections
rows=[]
for f in sys.argv[1:]:
    with open(f, encoding="utf-8") as h:
        rows.extend(json.loads(l) for l in h)
t=collections.OrderedDict()
for r in rows:
    if "error" in r: continue
    k=(r.get("variant","findings"), r["model"], str(r["think"]))
    c=t.setdefault(k, collections.Counter())
    c["units"]+=1; c[r["label"]]+=1
    if r["verdict"]=="discarded": c["discarded"]+=1
    elif r["verdict"]=="finding": c["finding_"+r["label"]]+=1
    c["cut"]+=r["cut_off"]; c["dropped"]+=len(r["dropped"]); c["sec"]+=r["wall_s"]; c["maxtok"]=max(c["maxtok"], r["output_tokens"] or 0)
for k,c in t.items():
    print(f"{k[0]:8} {k[1]:17} think={k[2]:6} units {c['units']:2}  defective found {c['finding_defective']}/{c['defective']}  sound flagged {c['finding_sound']}/{c['sound']}  discarded {c['discarded']}  dropped {c['dropped']}  cut {c['cut']}  max out {c['maxtok']}  s/unit {c['sec']/c['units']:.1f}")
