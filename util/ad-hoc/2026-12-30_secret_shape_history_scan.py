#!/usr/bin/env python3
"""Count credential-shaped strings in each Juniper repo's tracked tree and full git history, without printing any value.

Project:     juniper-ml
Sub-Project: ad-hoc tooling
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-30
Status:      ad-hoc, investigation
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-30_JUNIPER-ECOSYSTEM_SECURITY-AUDIT.md (section 4.2, secrets)

A defensive check for the 2026-12-30 ecosystem security audit. gitleaks runs in CI on each repo, but it was not
installed on the audit host, so this script is the audit's own, reproducible measurement.

What it does, per repo:
- ``tree``: ``git grep`` over the tracked files of HEAD.
- ``history``: ``git log --all -p`` streamed through the same patterns, so a secret that was committed and later
  removed is still counted.

What it never does: print, log or store a matched value. For each match it records only the rule name, a short
SHA-256 prefix of the value (so the same value seen twice counts once), and whether the value is a known
documentation placeholder. The report is rule counts.

Scope (the counting-script ruling of 2026-10-26): git objects only. A repo's ``tmp/`` is gitignored, so it is in
neither the tracked tree nor the history, and is excluded by construction.

Usage:
    python3 util/ad-hoc/2026-12-30_secret_shape_history_scan.py --root /path/to/Juniper [--timeout 900] [--json out.json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

RULES: dict[str, str] = {
    "huggingface-token": r"hf_[A-Za-z0-9]{30,}",
    "github-pat-classic": r"ghp_[A-Za-z0-9]{36}",
    "github-pat-fine": r"github_pat_[A-Za-z0-9_]{60,}",
    "github-other-token": r"gh[ousr]_[A-Za-z0-9]{36}",
    "anthropic-key": r"sk-ant-[A-Za-z0-9_-]{40,}",
    "openai-style-key": r"sk-[A-Za-z0-9]{40,}",
    "aws-access-key-id": r"AKIA[0-9A-Z]{16}",
    "slack-token": r"xox[baprs]-[A-Za-z0-9-]{20,}",
    "slack-webhook": r"https://hooks\.slack\.com/services/T[A-Z0-9]+/B[A-Z0-9]+/[A-Za-z0-9]+",
    "private-key-block": r"-----BEGIN [A-Z ]*PRIVATE KEY-----\s*\\?n?[A-Za-z0-9+/=]{40,}",
    "age-secret-key": r"AGE-SECRET-KEY-1[0-9A-Z]{50,}",
    "pypi-token": r"pypi-AgE[A-Za-z0-9_-]{50,}",
    "sentry-dsn": r"https://[0-9a-f]{32}@o[0-9]+\.ingest\.[a-z.]*sentry\.io/[0-9]+",
    "kaggle-token": r"KGAT_[A-Za-z0-9]{20,}",
}

# Values that vendors publish as documentation examples. A match equal to one of these is reported as a placeholder.
PLACEHOLDERS = {"AKIAIOSFODNN7EXAMPLE"}

COMBINED = re.compile("|".join(f"(?P<r{i}>{pattern})" for i, pattern in enumerate(RULES.values())))
RULE_NAMES = list(RULES)

DEFAULT_REPOS = [
    "juniper-cascor",
    "juniper-data",
    "juniper-data-client",
    "juniper-cascor-client",
    "juniper-cascor-worker",
    "juniper-ml",
    "juniper-canopy",
    "juniper-deploy",
    "juniper-recurrence",
    "juniper-harcot",
    "juniper-cambium",
    "juniper-orchestrator",
    "juniper-k8s",
    "juniper-slacker",
]


def _looks_synthetic(value: str) -> bool:
    """A value made of very few distinct characters (``hf_xxxx...``, ``sk-ant-0000...``) is a redaction or a fixture."""
    body = re.sub(r"^[A-Za-z]+[_-]+", "", value)
    return len(set(body)) <= 6


def _scan_stream(stream) -> dict[str, dict[str, set[str]]]:
    """Return {rule: {"real": {digests}, "placeholder": {digests}}} for a text stream. No value leaves this function."""
    found: dict[str, dict[str, set[str]]] = {}
    for raw in stream:
        line = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
        if len(line) > 20000:  # a minified blob or a binary diff; the patterns above do not need it
            continue
        for match in COMBINED.finditer(line):
            rule = RULE_NAMES[int(match.lastgroup[1:])]
            value = match.group(0)
            digest = hashlib.sha256(value.encode("utf-8", "replace")).hexdigest()[:12]
            bucket = "placeholder" if (value in PLACEHOLDERS or _looks_synthetic(value)) else "real"
            found.setdefault(rule, {"real": set(), "placeholder": set()})[bucket].add(digest)
    return found


def _run(repo: Path, args: list[str], timeout: int) -> tuple[dict[str, dict[str, set[str]]], str]:
    proc = subprocess.Popen(["git", "-C", str(repo), *args], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        found = _scan_stream(proc.stdout or [])
        proc.wait(timeout=timeout)
        # git grep exits 1 when nothing matches; that is a clean result, not a failure.
        status = "ok" if proc.returncode in (0, 1) else f"git exited {proc.returncode}"
    except subprocess.TimeoutExpired:
        proc.kill()
        found, status = {}, "timeout"
    return found, status


def scan_repo(repo: Path, timeout: int) -> dict:
    tree, tree_status = _run(repo, ["grep", "-I", "-h", "-E", "|".join(RULES.values()), "--", "."], timeout)
    history, history_status = _run(repo, ["log", "--all", "-p", "--no-color", "--format=", "--no-textconv"], timeout)

    def summarize(found: dict[str, dict[str, set[str]]]) -> dict[str, dict[str, int]]:
        return {rule: {kind: len(digests) for kind, digests in kinds.items()} for rule, kinds in sorted(found.items())}

    commits = subprocess.run(["git", "-C", str(repo), "rev-list", "--all", "--count"], capture_output=True, text=True, check=False).stdout.strip()
    return {"repo": repo.name, "commits": commits, "tree_status": tree_status, "tree": summarize(tree), "history_status": history_status, "history": summarize(history)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, required=True, help="the Juniper ecosystem directory that holds the repos")
    parser.add_argument("--repo", action="append", help="repo directory name; repeatable (default: the 14 audited repos)")
    parser.add_argument("--timeout", type=int, default=900, help="seconds allowed per git command")
    parser.add_argument("--json", type=Path, help="also write the counts as JSON to this path")
    args = parser.parse_args()

    results = []
    for name in args.repo or DEFAULT_REPOS:
        repo = args.root / name
        if not (repo / ".git").exists():
            print(f"{name}: not a git checkout, skipped")
            continue
        result = scan_repo(repo, args.timeout)
        results.append(result)

        def fmt(found: dict[str, dict[str, int]]) -> str:
            parts = [f"{rule}(real={kinds['real']},placeholder={kinds['placeholder']})" for rule, kinds in found.items()]
            return ", ".join(parts) or "clean"

        print(f"{name} ({result['commits']} commits)")
        print(f"  tree    [{result['tree_status']}]: {fmt(result['tree'])}")
        print(f"  history [{result['history_status']}]: {fmt(result['history'])}", flush=True)

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(results, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
