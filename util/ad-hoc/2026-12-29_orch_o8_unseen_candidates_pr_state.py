#!/usr/bin/env python3
"""List the lines of notes/ and docs/ that call a pull request or issue open, with its state on GitHub today.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-29
Status:      ad-hoc, single use
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§12.8, §9.20, §9.21)

Why: the line check in code (plan §12.8) is measured over units it has not seen, and every local task the
orchestrator holds is one of the edits its rules were fitted to. A line that calls a merged pull request open is a
stale fact with one verifiable correction, which is the kind of task the certified categories hold. This script
finds such lines; the lead reads each one before any becomes a task.

It reads tracked files only (`git grep`, so the gitignored tmp/ is out of scope by construction, and the pathspec
excludes it too), asks GitHub through `gh api`, and writes a TSV. It changes nothing.

Usage: python3 util/ad-hoc/2026-12-29_orch_o8_unseen_candidates_pr_state.py --out FILE.tsv
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys

OWNER = "pcalnon"
PATHS = ["notes/*.md", "docs/*.md", ":!tmp", ":!notes/releases", ":!notes/history", ":!notes/legacy", ":!notes/pull_requests", ":!notes/templates"]
REF = re.compile(r"\b(juniper-[a-z]+(?:-[a-z]+)*)#(\d{1,4})\b")
OPEN = re.compile(r"\b(open|unmerged|not yet merged|not merged|awaiting merge|pending merge|in review|draft)\b", re.IGNORECASE)
NEAR = 70  # characters after a reference, or 30 before it, in which the word must fall


def state(repo: str, number: str, cache: dict) -> dict:
    key = (repo, number)
    if key not in cache:
        found: dict = {"kind": "missing", "state": "", "merged_at": "", "sha": ""}
        pull = subprocess.run(["gh", "api", f"repos/{OWNER}/{repo}/pulls/{number}"], capture_output=True, text=True)
        if pull.returncode == 0:
            d = json.loads(pull.stdout)
            found = {"kind": "pr", "state": "merged" if d.get("merged") else d["state"], "merged_at": d.get("merged_at") or d.get("closed_at") or "", "sha": (d.get("merge_commit_sha") or "")[:8] if d.get("merged") else ""}
        else:
            issue = subprocess.run(["gh", "api", f"repos/{OWNER}/{repo}/issues/{number}"], capture_output=True, text=True)
            if issue.returncode == 0:
                d = json.loads(issue.stdout)
                found = {"kind": "issue", "state": d["state"], "merged_at": d.get("closed_at") or "", "sha": ""}
        cache[key] = found
    return cache[key]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True, help="the TSV to write, under the repo's tmp/")
    args = ap.parse_args()
    grep = subprocess.run(["git", "grep", "-n", "-I", "-E", r"juniper-[a-z-]+#[0-9]{1,4}", "--", *PATHS], capture_output=True, text=True, check=True)
    cache: dict = {}
    rows = []
    for line in grep.stdout.splitlines():
        path, number, text = line.split(":", 2)
        for ref in REF.finditer(text):
            window = text[max(0, ref.start() - 30) : ref.end() + NEAR]
            word = OPEN.search(window)
            if not word:
                continue
            found = state(ref.group(1), ref.group(2), cache)
            rows.append({"path": path, "line": number, "ref": ref.group(0), "word": word.group(0), **found, "text": text.strip()[:400]})
    stale = [r for r in rows if r["state"] in ("merged", "closed")]
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        out = csv.DictWriter(fh, fieldnames=["path", "line", "ref", "word", "kind", "state", "merged_at", "sha", "text"], delimiter="\t")
        out.writeheader()
        out.writerows(rows)
    print(f"{len(rows)} reference(s) called open in {len({r['path'] for r in rows})} file(s); {len(stale)} of them merged or closed on GitHub, in {len({r['path'] for r in stale})} file(s); {len(cache)} lookup(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
