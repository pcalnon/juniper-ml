#!/usr/bin/env python3
"""Session 24: Compare a pushed PR branch's files (GitHub compare API, read-only) with a lane's scratch head blobs.

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 24)
Author: Paul Calnon
Created: 2026-12-13
Status: ad-hoc -- written and run by session 24 from tmp/flood4/session24/i2/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session24/STATE_S24.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-13_flood4-session24-all-27-cursor-prs-landed-rulings-s24-followups-next.md

Usage: python3 2026-12-13_flood4_s24_verify_pr_blobs.py PR_BRANCH BASE_SHA LANE_DIR
"""
import json
import os
import subprocess
import sys
from pathlib import Path

S = Path(str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast")
branch, base, lane = sys.argv[1], sys.argv[2], Path(sys.argv[3])
man = json.loads(Path(lane / "manifest.json").read_text())
env = dict(os.environ)
env["GIT_CEILING_DIRECTORIES"] = f"{S / 'tmp'}:{env.get('GIT_CEILING_DIRECTORIES', '')}".rstrip(":")
v = json.loads(subprocess.run(["gh", "api", f"repos/pcalnon/juniper-ml/compare/{base}...{branch}", "--jq",
                               "{ahead:.ahead_by,behind:.behind_by,verified:.commits[-1].commit.verification.verified,reason:.commits[-1].commit.verification.reason,files:[.files[]|{f:.filename,sha:.sha,status:.status}]}"],
                              capture_output=True, text=True, check=True).stdout)
ok = len(v["files"]) == len(man["files"])
for f in v["files"]:
    local = subprocess.run(["git", "-C", man["repo"], "rev-parse", f"{man['head']}:{f['f']}"], capture_output=True, text=True, env=env).stdout.strip()
    same = local == f["sha"]
    ok &= same
    print(("==" if same else "!="), f["status"][:3], f["f"])
print("ALL BLOBS EQUAL" if ok else "MISMATCH", f"| {len(v['files'])} files | ahead {v['ahead']} behind {v['behind']} | verified {v['verified']} {v['reason']}")
