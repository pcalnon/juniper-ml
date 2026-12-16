#!/usr/bin/env python3
"""Decide whether a Juniper task may go to a local model (plan §6.3).

Project:     juniper-ml
Sub-Project: local LLM routing
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-16
Status:      permanent utility
Related:     notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§6.3);
             util/local_llm/mcp_server.py (enforces it); tests/test_local_llm.py

Tiers:
  L0  local only: a one-shot draft whose result a cloud agent reviews (route B, the MCP server)
  L1  local with cloud review: a small single-repo change with a mechanical check (route C)
  L2  cloud

The rules are deterministic and conservative. A hard exclusion -- the AGENTS.md hazards, where a
mistake destroys work -- forces L2 whatever else the task says, and anything the rules cannot place
is L2. Matching is on words in the task description and on the paths it names.

Usage:
  python3 util/local_llm/triage.py "Add a docstring to parse_env" [--file PATH ...] [--repo NAME ...] [--one-shot] [--mechanical-check]
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys

# (reason, description pattern). Word-bounded and case-insensitive.
EXCLUDED_TOPICS: list[tuple[str, str]] = [
    ("commit signing", r"\b(sign(ed|ing)?|gpg|gpgsign|no-gpg-sign|signature)\b"),
    ("release or publish", r"\b(release[sd]?|publish(es|ed|ing)?|pypi|testpypi|version bump|cut a tag)\b"),
    ("push, merge or history rewrite", r"\b(git push|push(es|ed|ing)? to|force[- ]push|merge (the|a|this|pr)|rebase|reset --hard)\b"),
    ("branch protection or required checks", r"\b(branch protection|ruleset|required (status )?checks?|ci[- ]skip|skip ci)\b"),
    ("secrets", r"\b(secrets?|sops|credentials?|passwords?|api[ _-]?keys?|private keys?|access tokens?|auth tokens?)\b|\.env\b"),
    ("CI workflows", r"\b(github actions|workflow files?|ci\.yml|\.github/workflows)\b"),
    ("orphan reaper or worker kill", r"\b(reap(er|ing)?|kill_workers|orphan)\b"),
    ("training epoch pair", r"\b(max_epochs|output_epochs)\b"),
    ("deployment or production data", r"\b(deploy(ment|ing|s)?|production|prod database)\b"),
]

EXCLUDED_PATHS: list[tuple[str, str]] = [
    ("CI workflows", ".github/workflows/*"),
    ("secrets", ".env*"),
    ("secrets", "*.env"),
    ("secrets", ".sops.yaml"),
    ("package metadata", "pyproject.toml"),
    ("package metadata", "*/pyproject.toml"),
    ("release tooling", "util/release_train/*"),
    ("commit signing", "util/open_signed_pr.py"),
    ("commit signing", "util/configure_commit_signing.py"),
    ("orphan reaper or worker kill", "util/reap_pytest_orphans.bash"),
    ("orphan reaper or worker kill", "util/juniper_chop_all.bash"),
]

# Drafting jobs a one-shot local draft suits (L0).
ONE_SHOT_TOPICS = r"\b(docstrings?|commit messages?|summari[sz]e|summary|explain|describe|draft|outline|rename|unit tests?|test cases?|regex|type hints?|comments?)\b"

L1_MAX_FILES = 3


def triage(description: str, files: list[str] | None = None, repos: list[str] | None = None, one_shot: bool = False, mechanical_check: bool = False) -> dict:
    files = [re.sub(r"^(\./)+", "", f) for f in (files or [])]
    repos = sorted(set(repos or []))
    text = description or ""
    reasons = []
    for reason, pattern in EXCLUDED_TOPICS:
        if re.search(pattern, text, flags=re.I):
            reasons.append(f"hard exclusion: {reason} (description)")
    for path in files:
        for reason, pattern in EXCLUDED_PATHS:
            if fnmatch.fnmatch(path, pattern):
                reasons.append(f"hard exclusion: {reason} ({path})")
    if reasons:
        return {"tier": "L2", "route": "cloud", "reasons": sorted(set(reasons))}
    if len(repos) > 1:
        return {"tier": "L2", "route": "cloud", "reasons": [f"spans {len(repos)} repositories"]}
    if not text.strip():
        return {"tier": "L2", "route": "cloud", "reasons": ["no description: unknown means cloud"]}
    if one_shot and re.search(ONE_SHOT_TOPICS, text, flags=re.I) and len(files) <= 1:
        return {"tier": "L0", "route": "local draft, cloud review", "reasons": ["one-shot drafting job"]}
    if mechanical_check and 0 < len(files) <= L1_MAX_FILES:
        return {"tier": "L1", "route": "local session, cloud review", "reasons": [f"{len(files)} file(s) in one repository with a mechanical check"]}
    return {"tier": "L2", "route": "cloud", "reasons": ["no local rule matched: unknown means cloud"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("description")
    parser.add_argument("--file", action="append", default=[])
    parser.add_argument("--repo", action="append", default=[])
    parser.add_argument("--one-shot", action="store_true")
    parser.add_argument("--mechanical-check", action="store_true")
    args = parser.parse_args()
    print(json.dumps(triage(args.description, args.file, args.repo, args.one_shot, args.mechanical_check), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
