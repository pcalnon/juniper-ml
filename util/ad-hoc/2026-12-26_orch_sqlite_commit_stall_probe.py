#!/usr/bin/env python3
"""Measure how long a SQLite WAL commit takes on the orchestrator database's filesystem while a checkout is written.

Project:     juniper-ml
Sub-Project: orchestrator (the first live line edits)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-26
Status:      ad-hoc, diagnostic
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.16

Queue job 213's worker raised "database is locked" on 2026-12-26 while another process was writing a juniper-ml
checkout to the same ext4 filesystem (`git worktree add`). The worker holds two connections, its own and the lease
keeper's, each with Python's default 5-second busy timeout, and the database commits with synchronous=FULL. If a
commit's fsync stalls behind the checkout's writes, the committing connection holds the write lock for the stall,
and the other connection's write gives up after 5 seconds.

This tests the first half: it commits a one-row update to a scratch WAL database every 0.2 s, first with the disk
idle and then while `git clone --shared --no-checkout` plus `git checkout` writes a juniper-ml tree beside it (what
sandbox.create does), and prints each phase's slowest commits. The scratch files live under the repo's tmp/ and
are deleted at the end.

Usage: python3 util/ad-hoc/2026-12-26_orch_sqlite_commit_stall_probe.py [--idle SECONDS] [--rounds N]
"""

import argparse
import shutil
import sqlite3
import subprocess
import threading
import time
from pathlib import Path

REPO = Path(subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True, check=True).stdout.strip()).parent
SCRATCH = REPO / "tmp" / "orch-commit-stall-probe"


def commits(path: Path, stop: threading.Event, out: list) -> None:
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=FULL")
    with conn:
        conn.execute("CREATE TABLE IF NOT EXISTS beat (id INTEGER PRIMARY KEY, n INTEGER)")
        conn.execute("INSERT OR IGNORE INTO beat VALUES (1, 0)")
    while not stop.is_set():
        started = time.monotonic()
        with conn:
            conn.execute("UPDATE beat SET n = n + 1 WHERE id = 1")
        out.append((started, time.monotonic() - started))
        stop.wait(0.2)
    conn.close()


def report(label: str, samples: list, start: float, end: float) -> None:
    took = sorted((d for s, d in samples if start <= s < end), reverse=True)
    if not took:
        print(f"{label}: no commit started in the phase")
        return
    print(f"{label}: {len(took)} commits in {end - start:.0f} s; slowest {', '.join(f'{d:.2f}' for d in took[:5])} s; over 1 s: {sum(d > 1 for d in took)}; over 5 s: {sum(d > 5 for d in took)}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--idle", type=float, default=15)
    parser.add_argument("--rounds", type=int, default=2)
    args = parser.parse_args()
    shutil.rmtree(SCRATCH, ignore_errors=True)
    SCRATCH.mkdir(parents=True)
    samples: list = []
    stop = threading.Event()
    thread = threading.Thread(target=commits, args=(SCRATCH / "probe.db", stop, samples))
    thread.start()
    try:
        t0 = time.monotonic()
        time.sleep(args.idle)
        t1 = time.monotonic()
        report("idle", samples, t0, t1)
        for n in range(1, args.rounds + 1):
            tree = SCRATCH / f"tree-{n}"
            started = time.monotonic()
            subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(REPO), str(tree)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(tree), "checkout", "-q", "--detach", "origin/main"], check=True, capture_output=True)
            time.sleep(3)  # a commit that began during the checkout ends here
            report(f"checkout {n}", samples, started, time.monotonic())
    finally:
        stop.set()
        thread.join()
        shutil.rmtree(SCRATCH, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
