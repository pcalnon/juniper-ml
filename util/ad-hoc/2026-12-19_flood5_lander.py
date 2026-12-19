"""Land the flood-5 carriers one at a time, and close the Cursor PRs each one carries.

Project: juniper-ml
Sub-Project: flood-5 disposition (the Cursor flood of 2026-12-18)
Author: Paul Calnon
Created: 2026-12-19
Status: ad-hoc (single arc)

Each step is either an open PR (wait for it) or a carrier commit in a lane's scratch repo (open it as a GitHub-signed
PR on main, then wait). Before opening, every file the carrier changes must have, on main, exactly the blob of the
carrier's parent: the PR uploads whole files, so a file that moved on main would be reverted. Any surprise stops the
run (exit 2) with a log line; nothing is retried blindly. Auto-merge is armed as squash with the carrier's own commit
body. A BEHIND, MERGEABLE PR is updated server-side; a DIRTY one stops the run.

Usage: python3 util/ad-hoc/2026-12-19_flood5_lander.py <step>...   (steps: pr:<N> or lane:<name>)
Log: tmp/flood5/session1/land/lander.log
"""

import datetime
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

S = Path(__file__).resolve().parents[2]
VAL = S / "tmp" / "flood5" / "session1" / "val"
LOG = S / "tmp" / "flood5" / "session1" / "land" / "lander.log"
REPO = "pcalnon/juniper-ml"
BRANCHES = {"orchtests": "test/orchestrator-bounds-flood5", "llm": "test/ollama-pins-flood5", "s24q4-r3": "test/list-runs-link-never-protects", "pool-guards-r2": "test/fork-drift-worker-pool-guards", "pool-migration": "docs/cascor-worker-pool-migration-plan", "record": "docs/flood5-record-and-handoff"}


def log(msg: str) -> None:
    line = f"[{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}] {msg}"
    with LOG.open("a") as fh:
        fh.write(line + "\n")
    print(line, flush=True)


def run(argv, cwd=None, check=True):
    env = dict(os.environ, GIT_CEILING_DIRECTORIES=f"{VAL}:{os.environ.get('GIT_CEILING_DIRECTORIES', '')}")
    r = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, env=env)
    if check and r.returncode != 0:
        log(f"STOP: {' '.join(map(str, argv))[:200]} -> rc {r.returncode}: {r.stderr.strip()[-400:]}")
        sys.exit(2)
    return r.stdout.strip()


def pr_state(n: int) -> dict:
    return json.loads(run(["gh", "pr", "view", str(n), "--repo", REPO, "--json", "state,mergeStateStatus,mergeable,mergeCommit,headRefOid"]))


def wait_merged(n: int) -> str:
    deadline = time.time() + 3 * 3600
    last = None
    while time.time() < deadline:
        st = pr_state(n)
        key = (st["state"], st["mergeStateStatus"])
        if key != last:
            log(f"#{n} {st['state']} {st['mergeStateStatus']} {st['mergeable']} head {st['headRefOid'][:8]}")
            last = key
        if st["state"] == "MERGED":
            return st["mergeCommit"]["oid"]
        if st["state"] == "CLOSED" or st["mergeStateStatus"] == "DIRTY":
            log(f"STOP: #{n} is {st['state']} / {st['mergeStateStatus']}")
            sys.exit(2)
        if st["mergeStateStatus"] == "BEHIND" and st["mergeable"] == "MERGEABLE":
            run(["gh", "api", "-X", "PUT", f"repos/{REPO}/pulls/{n}/update-branch"], check=False)
            log(f"#{n} update-branch requested")
            time.sleep(30)
        time.sleep(60)
    log(f"STOP: #{n} not merged within 3 h")
    sys.exit(2)


def close_carried(lane: str, n: int) -> None:
    for item in json.loads((VAL / lane / "close_comments.json").read_text()):
        body = re.sub(r"#?<CARRIER>", f"#{n}", item["body"])
        st = json.loads(run(["gh", "pr", "view", str(item["pr"]), "--repo", REPO, "--json", "state"]))["state"]
        if st != "OPEN":
            log(f"#{item['pr']} already {st}; not commented")
            continue
        r = subprocess.run(["gh", "pr", "close", str(item["pr"]), "--repo", REPO, "--comment", body], capture_output=True, text=True)
        log(f"closed #{item['pr']} naming #{n}: rc {r.returncode}")


def open_lane(lane: str) -> int:
    d = VAL / lane
    repo = d / "repo"
    run(["git", "-C", str(repo), "fetch", "-q", "https://github.com/pcalnon/juniper-ml.git", "main:refs/remotes/gh/main"])
    files = run(["git", "-C", str(repo), "diff", "--name-only", "HEAD~1", "HEAD"]).split()
    for f in files:
        parent = run(["git", "-C", str(repo), "rev-parse", "--verify", "--quiet", f"HEAD~1:{f}"], check=False) or "absent"
        on_main = run(["git", "-C", str(repo), "rev-parse", "--verify", "--quiet", f"gh/main:{f}"], check=False) or "absent"
        if parent != on_main:
            log(f"STOP: {lane}: {f} on main ({on_main[:8]}) is not the carrier's parent blob ({parent[:8]}); re-cut needed")
            sys.exit(2)
    out = d / "upload"
    args = []
    for f in files:
        p = out / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(subprocess.run(["git", "-C", str(repo), "show", f"HEAD:{f}"], capture_output=True, check=True).stdout)
        args += ["--add", f"{p}:{f}"]
    msg = (d / "commit_message.txt").read_text().split("\n")
    title = msg[0]
    body_file = d / "commit_body.txt"
    body_file.write_text("\n".join(msg[2:]))
    text = run(["python3", str(S / "util" / "open_signed_pr.py"), "--repo", "juniper-ml", "--base", "main", "--branch", BRANCHES[lane], *args, "--message", title, "--commit-body-file", str(body_file), "--title", title, "--body-file", str(d / "pr_body.md")])
    n = int(re.search(r"/pull/(\d+)", text).group(1))
    run(["git", "-C", str(repo), "fetch", "-q", "https://github.com/pcalnon/juniper-ml.git", f"pull/{n}/head:refs/remotes/gh/pr{n}"])
    if run(["git", "-C", str(repo), "diff", "--name-only", "HEAD", f"refs/remotes/gh/pr{n}", "--", *files]):
        log(f"STOP: #{n}'s files differ from {lane}'s carrier")
        sys.exit(2)
    sig = run(["gh", "api", f"repos/{REPO}/commits/{run(['git', '-C', str(repo), 'rev-parse', f'refs/remotes/gh/pr{n}'])}", "--jq", ".commit.verification.verified"])
    log(f"#{n} OPENED for {lane} ({BRANCHES[lane]}), files match the carrier, signature verified={sig}")
    run(["gh", "pr", "merge", str(n), "--repo", REPO, "--squash", "--auto", "--subject", f"{title} (#{n})", "--body-file", str(body_file)], check=False)
    log(f"#{n} auto-merge (squash) armed")
    return n


def main() -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    for step in sys.argv[1:]:
        kind, value = step.split(":", 1)
        if kind == "pr":
            n, lane = (int(x) if i == 0 else x for i, x in enumerate(value.split("=")))
        else:
            lane = value
            n = open_lane(lane)
        sha = wait_merged(n)
        log(f"#{n} MERGED as {sha[:8]}")
        close_carried(lane, n)
    log("lander done")


if __name__ == "__main__":
    main()
