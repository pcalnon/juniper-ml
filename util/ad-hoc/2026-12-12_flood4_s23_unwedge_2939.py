#!/usr/bin/env python3
"""Session 23: make #2939 mergeable with main without changing its final content.

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 23)
Author: Paul Calnon
Created: 2026-12-12
Status: ad-hoc -- written and run by session 23 from tmp/flood4/session23/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session23/STATE_S23.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_flood4-session23-local-main-and-d11-landed-rulings-s23-builders-next.md

Step 1: a signed commit (pinned to the current head) setting CHANGELOG.md and docs/REFERENCE.md to main's exact
versions, so both sides of GitHub's merge make identical changes there. Step 2: update-branch (GitHub's signed merge
commit). Step 3: a signed commit (pinned to that merge head) putting back the carrier's versions of both files.
Then: compare main...head must list exactly the carrier's 13 files with the staged blobs.
"""
import hashlib, json, subprocess, sys, time
from pathlib import Path
S = Path(str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast")
ST = S / "tmp/flood4/session23/open/localmain_r4"
BR = "fix/local-main-sync-registry-scan-flood4-s23"
PAIR = ["CHANGELOG.md", "docs/REFERENCE.md"]
TRAILERS = "Allow-Symbol-Loss: main_checkout\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_016H76AjX4f4aPuMLWb4E8Dx\n"

def sh(*a, check=True):
    r = subprocess.run(list(a), capture_output=True, text=True, cwd=str(S))
    if check and r.returncode: print(r.stdout[-1500:], r.stderr[-1500:]); sys.exit(f"FAILED: {a[:4]}")
    return r.stdout.strip()

def head(): return sh("gh", "pr", "view", "2939", "--repo", "pcalnon/juniper-ml", "--json", "headRefOid", "--jq", ".headRefOid")

main_sha = sh("gh", "api", "repos/pcalnon/juniper-ml/commits/main", "--jq", ".sha")
local_main = sh("git", "rev-parse", "refs/remotes/origin/main")
assert main_sha == local_main, f"main moved: GitHub {main_sha[:10]} vs local {local_main[:10]} -- fetch and re-check first"
mainv = ST / "main_versions"; mainv.mkdir(exist_ok=True)
for p in PAIR:
    dst = mainv / p; dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(subprocess.run(["git", "show", f"{main_sha}:{p}"], capture_output=True, cwd=str(S), check=True).stdout)
h0 = head(); print("head before", h0[:10], "main", main_sha[:10])
body1 = ST / "body1.txt"; body1.write_text("Sets CHANGELOG.md and docs/REFERENCE.md to main's versions (de98209f) for one\ncommit, so GitHub can merge main into this branch; the next commit puts the\ncarrier's entries back on top.\n\n" + TRAILERS)
args = sum([["--add", f"{mainv / p}:{p}"] for p in PAIR], [])
sh("python3", "util/push_signed_commit.py", "--repo", "juniper-ml", "--branch", BR, "--expected-head", h0, *args, "--message", "chore(util): take main's CHANGELOG.md and REFERENCE.md before merging main", "--commit-body-file", str(body1))
h1 = head(); print("step 1 head", h1[:10])
out = sh("gh", "api", "-X", "PUT", "repos/pcalnon/juniper-ml/pulls/2939/update-branch", "-f", f"expected_head_sha={h1}", "--jq", ".message", check=False)
print("update-branch:", out)
for _ in range(20):
    h2 = head()
    if h2 != h1: break
    time.sleep(3)
assert h2 != h1, "update-branch did not move the head"
parents = sh("gh", "api", f"repos/pcalnon/juniper-ml/commits/{h2}", "--jq", "[.parents[].sha]")
print("step 2 head", h2[:10], "parents", parents)
body3 = ST / "body3.txt"; body3.write_text("Puts back the carrier's CHANGELOG.md and docs/REFERENCE.md entries, now on\ntop of main (de98209f).\n\n" + TRAILERS)
args = sum([["--add", f"{ST / 'files' / p}:{p}"] for p in PAIR], [])
sh("python3", "util/push_signed_commit.py", "--repo", "juniper-ml", "--branch", BR, "--expected-head", h2, *args, "--message", "fix(util): the carrier's CHANGELOG.md and REFERENCE.md entries, on main", "--commit-body-file", str(body3))
h3 = head(); print("step 3 head", h3[:10])
cmp = json.loads(sh("gh", "api", f"repos/pcalnon/juniper-ml/compare/{main_sha}...{h3}"))
files = {f["filename"]: f["sha"] for f in cmp["files"]}
adds = json.loads((ST / "adds.json").read_text())
bad = 0
for p in adds:
    data = (ST / "files" / p).read_bytes(); blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    if files.get(p) != blob: bad += 1; print("DIFF", p)
extra = sorted(set(files) - set(adds))
print(f"compare main...head: {len(files)} files, carrier blobs mismatched {bad}, extra files {extra}, status {cmp['status']} ahead {cmp['ahead_by']} behind {cmp['behind_by']}")
