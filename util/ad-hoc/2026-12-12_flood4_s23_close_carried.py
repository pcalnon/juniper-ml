#!/usr/bin/env python3
"""Session 23: close the PRs a merged carrier took, each with its lane's comment (`#CARRIER` -> the carrier number).

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 23)
Author: Paul Calnon
Created: 2026-12-12
Status: ad-hoc -- written and run by session 23 from tmp/flood4/session23/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session23/STATE_S23.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_flood4-session23-local-main-and-d11-landed-rulings-s23-builders-next.md

Usage: python3 close_carried.py CLOSE_COMMENTS_JSON CARRIER_PR [--execute]
Refuses unless the carrier PR is MERGED. Skips a PR that is not OPEN. Log: one line per PR on stdout.
"""
import json, subprocess, sys, time
from pathlib import Path
cc, carrier = Path(sys.argv[1]), sys.argv[2]
execute = "--execute" in sys.argv[3:]
def gh(*a):
    return subprocess.run(["gh", *a], capture_output=True, text=True)
st = gh("pr", "view", carrier, "--repo", "pcalnon/juniper-ml", "--json", "state,mergedAt", "--jq", ".state+\" \"+(.mergedAt//\"\")").stdout.strip()
print("carrier", carrier, st)
if not st.startswith("MERGED"):
    sys.exit("REFUSED: the carrier is not merged")
entries = json.loads(cc.read_text())
tmpd = Path(cc).parent / "close_bodies"; tmpd.mkdir(exist_ok=True)
for e in sorted(entries, key=lambda x: x["pr"]):
    n = str(e["pr"]); body = (e.get("comment") or e["body"]).replace("#CARRIER", f"#{carrier}")
    state = gh("pr", "view", n, "--repo", "pcalnon/juniper-ml", "--json", "state", "--jq", ".state").stdout.strip()
    if state != "OPEN":
        print(f"#{n} SKIP state={state}"); continue
    if not execute:
        print(f"#{n} WOULD comment+close ({len(body)} chars)"); continue
    f = tmpd / f"{n}.md"; f.write_text(body + "\n")
    c = gh("pr", "comment", n, "--repo", "pcalnon/juniper-ml", "--body-file", str(f))
    x = gh("pr", "close", n, "--repo", "pcalnon/juniper-ml") if c.returncode == 0 else None
    print(f"#{n} comment rc={c.returncode} close rc={x.returncode if x else 'skipped'} {(c.stderr or '').strip()[:100]} {((x.stderr if x else '') or '').strip()[:100]}")
    time.sleep(1)
