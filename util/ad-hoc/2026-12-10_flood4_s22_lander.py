#!/usr/bin/env python3
"""Session 22 lander: land queued juniper-ml PRs ONE AT A TIME through util/safe_merge.py.

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 22)
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- written and run by session 22 from tmp/flood4/session22/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session22/STATE_S22.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md

Ruling S22-Q1 (2026-12-10, "Hybrid"): a clean PR is landed alone, after its test's mutation check, by update-branch and
its (armed) auto-merge. With strict required checks every merge puts every other PR BEHIND, so landing is serial: this
loop runs safe_merge.py --execute on the next queued PR, waits for it, records the outcome, and moves on.

It re-reads the queue file before each PR, so PRs can be appended while it runs. A PR already MERGED or CLOSED is
recorded and skipped; a CONFLICTING one is recorded as "conflict -> carrier" and skipped. It stops starting new PRs once
--budget seconds have passed (a background task cannot outlive its ~3600 s worker lease), and exits; rerun it to continue.
safe_merge.py arms a server-side net where needed, so a run killed mid-wait still merges on green.

Usage: python3 -u lander.py <repo_root> <queue.txt> <done.txt> <logdir> [--budget 2700]
"""
import argparse
import datetime as dt
import json
import subprocess
import time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("repo_root")
ap.add_argument("queue")
ap.add_argument("done")
ap.add_argument("logdir")
ap.add_argument("--budget", type=int, default=2700)
a = ap.parse_args()
repo = Path(a.repo_root).resolve()
logdir = Path(a.logdir)
logdir.mkdir(parents=True, exist_ok=True)
t0 = time.time()


def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def record(n, outcome):
    with open(a.done, "a") as f:
        f.write(f"{n} {now()} {outcome}\n")
    print(f"[{now()}] #{n} {outcome}", flush=True)


def done_set():
    p = Path(a.done)
    if not p.exists():
        return set()
    return {int(ln.split()[0]) for ln in p.read_text().splitlines() if ln.strip() and ln.split()[0].isdigit()}


def queue():
    out = []
    for ln in Path(a.queue).read_text().splitlines():
        ln = ln.split("#", 1)[0].strip()
        if ln.isdigit():
            out.append(int(ln))
    return out


def view(n):
    for attempt in range(4):
        cp = subprocess.run(["gh", "pr", "view", str(n), "--repo", "pcalnon/juniper-ml", "--json", "state,mergeable,mergeStateStatus,isDraft,headRefOid,mergeCommit"], capture_output=True, text=True)
        if cp.returncode == 0:
            return json.loads(cp.stdout)
        time.sleep(15 * (attempt + 1))
    return None


while True:
    pending = [n for n in queue() if n not in done_set()]
    if not pending:
        print(f"[{now()}] queue empty", flush=True)
        break
    if time.time() - t0 > a.budget:
        print(f"[{now()}] budget reached; {len(pending)} still queued: {pending[:10]}", flush=True)
        break
    n = pending[0]
    v = view(n)
    if v is None:
        print(f"[{now()}] #{n} gh view failed 4 times; stopping", flush=True)
        break
    if v["state"] == "MERGED":
        record(n, f"MERGED-ALREADY {((v.get('mergeCommit') or {}).get('oid') or '')[:8]}")
        continue
    if v["state"] == "CLOSED":
        record(n, "CLOSED")
        continue
    if v.get("isDraft"):
        record(n, "SKIP-DRAFT (mark it ready first)")
        continue
    if v.get("mergeable") == "CONFLICTING":
        record(n, "CONFLICT -> carrier")
        continue
    log = logdir / f"pr{n}.log"
    print(f"[{now()}] #{n} safe_merge --execute (head {v['headRefOid'][:8]}, {v.get('mergeStateStatus')})", flush=True)
    with open(log, "a") as f:
        f.write(f"\n===== {now()} safe_merge --pr {n} --execute\n")
        f.flush()
        cp = subprocess.run(["python3", "-u", str(repo / "util" / "safe_merge.py"), "--pr", str(n), "--execute"], cwd=repo, stdout=f, stderr=subprocess.STDOUT, timeout=3300)
    tail = [ln for ln in log.read_text().splitlines() if ln.strip()][-3:]
    time.sleep(5)
    v2 = view(n) or {}
    if v2.get("state") == "MERGED":
        record(n, f"MERGED {((v2.get('mergeCommit') or {}).get('oid') or '')[:8]} (safe_merge rc={cp.returncode})")
    else:
        record(n, f"NOT-MERGED rc={cp.returncode} state={v2.get('state')} mergeable={v2.get('mergeable')} | {' | '.join(tail)[:300]}")
