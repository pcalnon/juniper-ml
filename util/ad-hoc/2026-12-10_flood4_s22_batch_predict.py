#!/usr/bin/env python3
"""Session 22: run util/fleet_triage/predict_merge.py's per-PR simulation over the open PRs.

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 22)
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- written and run by session 22 from tmp/flood4/session22/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session22/STATE_S22.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md

predict_merge.py --batch asks GraphQL for mergeStateStatus on every open PR in one query; with 104
open PRs that query answers HTTP 502 every time (2026-12-10, three tries). This wrapper takes the PR
list from a JSON file written by `gh pr list` WITHOUT that field, fetches every head ref, and calls
the module's own simulate_merge / build_clusters / suggest_order / screen_coverage, so the verdicts
are the tool's, not this script's.

Usage: python3 batch_predict.py <repo_root> <open_prs_initial.json> <out.json> [--jobs N] [--only N,N,...]
"""
import argparse
import concurrent.futures as cf
import json
import subprocess
import sys
import time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("repo_root")
ap.add_argument("prs_json")
ap.add_argument("out")
ap.add_argument("--jobs", type=int, default=4)
ap.add_argument("--only", default="")
a = ap.parse_args()

repo = Path(a.repo_root).resolve()
sys.path.insert(0, str(repo / "util" / "fleet_triage"))
import predict_merge as pm  # noqa: E402

prs = json.loads(Path(a.prs_json).read_text())
if a.only:
    keep = {int(x) for x in a.only.split(",")}
    prs = [p for p in prs if p["number"] in keep]

# fetch every head ref (and main) into refs/remotes/origin/<head>
nums = sorted({p["number"] for p in prs})
specs = [f"+refs/pull/{n}/head:refs/remotes/origin/prhead/{n}" for n in nums] + ["+refs/heads/main:refs/remotes/origin/main"]
for i in range(0, len(specs), 40):
    cp = subprocess.run(["git", "-C", str(repo), "fetch", "--quiet", "origin", *specs[i:i + 40]], capture_output=True, text=True)
    if cp.returncode != 0:
        print("fetch failed:", cp.stderr.strip(), file=sys.stderr)
        sys.exit(2)


def one(p):
    t0 = time.time()
    try:
        v = pm.simulate_merge(repo, f"origin/prhead/{p['number']}", pr=p["number"], base_ref="origin/main")
        v["branch"] = f"origin/{p['headRefName']}"
    except pm.PredictMergeError as exc:
        v = {"pr": p["number"], "branch": f"origin/{p['headRefName']}", "verdict": "ERROR", "error": str(exc), "true_delta": [], "gates": {}}
    v["title"] = p.get("title", "")
    v["gh_mergeable"] = p.get("mergeable")
    v["base_branch"] = p.get("baseRefName")
    v["seconds"] = round(time.time() - t0, 1)
    print(f"#{p['number']} {v.get('verdict')} {v['seconds']}s", file=sys.stderr, flush=True)
    return v


with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
    verdicts = list(ex.map(one, prs))

clusters = pm.build_clusters(verdicts)
order = pm.suggest_order(verdicts, clusters)
report = {
    "base_ref": "origin/main",
    "base_sha": pm._rev(repo, "origin/main"),
    "open_pr_count": len(verdicts),
    "prs": verdicts,
    "clusters": clusters,
    "merge_order": order,
    "screen_coverage": pm.screen_coverage(verdicts),
}
Path(a.out).write_text(json.dumps(report, indent=2))
print("wrote", a.out, file=sys.stderr)
