#!/usr/bin/env python3
"""Session 22: summarize the predicted-merge triage of the open PRs by verdict, subject cluster and shared files.

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 22)
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- written and run by session 22 from tmp/flood4/session22/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session22/STATE_S22.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md

Usage: python3 summarize_triage.py <predict_batch.json> <open_prs_initial.json>
"""
import collections
import json
import re
import sys
from pathlib import Path

rep = json.loads(Path(sys.argv[1]).read_text())
meta = {p["number"]: p for p in json.loads(Path(sys.argv[2]).read_text())}
prs = {v["pr"]: v for v in rep["prs"]}
print("base", rep["base_sha"][:10], "PRs", rep["open_pr_count"])


def subject(n):
    t = meta[n]["title"]
    m = re.match(r"^(\w+)(?:\(([^)]*)\))?:", t)
    kind, scope = (m.group(1), m.group(2) or "") if m else ("?", "")
    if scope in ("doc-tools",):
        s = "doc-tools"
    elif scope in ("service-core",):
        s = "service-core"
    elif scope in ("ci-tools", "run-tests"):
        s = "ci-tools"
    elif scope in ("experiments",):
        s = "experiments"
    elif scope in ("spelling", "reference") or "spelling" in t:
        s = "spelling"
    elif scope in ("util", "hooks") and ("repair" in t or "local-main" in t or "hook" in t or "main" in t):
        s = "local-main"
    elif scope == "util":
        s = "util-other"
    elif scope == "canopy":
        s = "canopy-docs"
    elif "lowest" in t or "juniper name" in t:
        s = "env-floor"
    else:
        s = "other:" + (scope or kind)
    return s, kind


cursor = sorted(n for n in prs if meta[n]["author"]["login"] == "app/cursor")
by_cluster = collections.defaultdict(list)
for n in cursor:
    s, _kind = subject(n)
    by_cluster[s].append(n)

print("\n== verdict counts (Cursor PRs) ==")
print(collections.Counter(prs[n]["verdict"] for n in cursor))
print("\n== empty predicted delta (merge changes nothing: content already on main) ==")
print([n for n in cursor if not prs[n].get("true_delta") and prs[n]["verdict"] != "CONFLICT"])

for s in sorted(by_cluster):
    ns = by_cluster[s]
    print(f"\n== {s}: {len(ns)} PRs ==")
    for n in ns:
        v = prs[n]
        base = meta[n]["baseRefName"]
        stack = "" if base == "main" else " STACKED"
        g = v.get("gates", {})
        bad = [k for k, x in g.items() if isinstance(x, dict) and x.get("status") == "fail"] + [k for k, x in g.items() if x == "fail"]
        cf = v.get("conflicted_files") or []
        print(f"  #{n} {v['verdict']:<20} delta={len(v.get('true_delta') or [])} {('conflicts=' + ','.join(c.split('/')[-1] for c in cf)) if cf else ''}{(' FAILS=' + ','.join(bad)) if bad else ''}{stack} | {meta[n]['title'][:70]}")

others = sorted(n for n in prs if meta[n]["author"]["login"] != "app/cursor")
print("\n== non-Cursor ==")
for n in others:
    print(f"  #{n} {prs[n]['verdict']} {meta[n]['author']['login']} {meta[n]['title'][:70]}")

print("\n== screen coverage ==")
print(json.dumps(rep.get("screen_coverage", {}), indent=None)[:1500])
