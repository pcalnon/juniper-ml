#!/usr/bin/env python3
"""Session 24: File the three drafted juniper-cascor / juniper-cascor-worker issues (ruling S24-Q2) and cross-link them.

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 24)
Author: Paul Calnon
Created: 2026-12-13
Status: ad-hoc -- written and run by session 24 from tmp/flood4/session24/i2/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session24/STATE_S24.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-13_flood4-session24-all-27-cursor-prs-landed-rulings-s24-followups-next.md

Usage: python3 2026-12-13_flood4_s24_file_cascor_issues.py   (ran once, 2026-12-13: juniper-cascor#792, #793, juniper-cascor-worker#245)
"""
import json
import re
import subprocess
from pathlib import Path

S = Path(str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast")
L = S / "tmp/flood4/session24/val/cascor-issues"
OUT = S / "tmp/flood4/session24/land"
d = json.loads(Path(L / "issues.json").read_text())
filed = {}
for idx in (1, 3, 2):
    e = d[idx - 1]
    f = OUT / f"issue_{idx}.md"
    f.write_text(e["body"])
    r = subprocess.run(["gh", "issue", "create", "--repo", e["repo"], "--title", e["title"], "--body-file", str(f)], capture_output=True, text=True)
    url = r.stdout.strip().splitlines()[-1] if r.returncode == 0 and r.stdout.strip() else ""
    print(idx, "rc", r.returncode, url, r.stderr.strip()[:200])
    filed[idx] = url
(OUT / "cascor_issues_filed.json").write_text(json.dumps(filed, indent=1) + "\n")
n = {k: re.search(r"/issues/(\d+)$", v).group(1) for k, v in filed.items() if v}
if all(k in n for k in (1, 2, 3)):
    adds = {2: f"\n\n---\nRelated: pcalnon/juniper-cascor#{n[3]} (the late valid result that frees a worker's slot) and pcalnon/juniper-cascor#{n[1]} (the refused result requeued with no attempt limit).\n",
            3: f"\n\n---\nRelated: pcalnon/juniper-cascor-worker#{n[2]} (a heartbeat between a result's JSON and its tensor frames) and pcalnon/juniper-cascor#{n[1]} (the refused result requeued with no attempt limit).\n",
            1: f"\n\n---\nRelated: pcalnon/juniper-cascor-worker#{n[2]} and pcalnon/juniper-cascor#{n[3]}, found in the same measurement.\n"}
    for idx, extra in adds.items():
        e = d[idx - 1]
        f = OUT / f"issue_{idx}.md"
        f.write_text(e["body"].rstrip("\n") + extra)
        r = subprocess.run(["gh", "issue", "edit", n[idx], "--repo", e["repo"], "--body-file", str(f)], capture_output=True, text=True)
        print("edit", idx, "rc", r.returncode, r.stderr.strip()[:200])
