#!/usr/bin/env python3
"""
Single-use census: what juniper-doc-tools 0.2.0 reports on every Juniper repo's ``origin/main``.

Project: juniper-ml
Sub-Project: ad-hoc tooling (juniper-doc-tools 0.2.0 release)
Author: Paul Calnon
Created: 2026-12-29
Status: ad-hoc -- one-off (pre-release measurement for juniper-doc-tools 0.2.0)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-doc-tools/CHANGELOG.md ([0.2.0]); tests/test_doc_tools_drift.py (the pin lint)

Written for the juniper-doc-tools 0.2.0 release (2026-12-29). 0.2.0 checks anchors into other markdown
files and follows GitHub's heading ids, so a link that passed 0.1.2 can fail it. Every consumer caps
``juniper-doc-tools<0.2.0``; this measures what each repo's doc-links lane would report once its pin
admits 0.2.0.

It copies each repo's ``origin/main`` (``git archive``) side by side under ``--workdir``, so the copies
form an ecosystem root, then runs two checker binaries (the released one and the candidate) over each
copy twice: with the repo's own CI arguments (``--cross-repo skip``) and with juniper-ml's weekly
arguments (``--cross-repo check``). It prints each run's exit code and the output lines only one of
the two binaries printed.

Scope (counting-script rule of 2026-10-26): it reads the ``git archive`` copies only, which hold
tracked files, so no repo's ``tmp/`` is read; every run also passes ``--exclude tmp``.

Usage::

    python3 util/ad-hoc/2026-12-29_doc_tools_0_2_0_consumer_census.py \
        --ecosystem-root /path/to/Juniper --workdir tmp/doc_tools_020_census \
        --old-bin <venv-0.1.2>/bin/juniper-check-doc-links --new-bin <venv-0.2.0>/bin/juniper-check-doc-links
"""

from __future__ import annotations

import argparse
import io
import subprocess
import sys
import tarfile
from pathlib import Path

STANDARD = ["templates", "history", "legacy", "pull_requests", "releases", "analysis", "fixes", "development", "CHANGELOG.md", "tmp"]
WEEKLY = ["templates", "history", "legacy", "tmp"]

# Each repo's own doc-links arguments, read from its workflows and pre-commit config on 2026-12-29.
OWN_EXCLUDES = {
    "juniper-ml": STANDARD,
    "juniper-cascor": STANDARD,
    "juniper-data": STANDARD,
    "juniper-data-client": STANDARD,
    "juniper-cascor-client": STANDARD,
    "juniper-cascor-worker": STANDARD,
    "juniper-canopy": STANDARD,
    "juniper-deploy": ["history", "legacy", "CHANGELOG.md", "tmp"],
    "juniper-recurrence": ["tmp"],
    "juniper-harcot": STANDARD,
    "juniper-cambium": STANDARD,
}


def _excludes(names: list[str]) -> list[str]:
    out: list[str] = []
    for name in names:
        out += ["--exclude", name]
    return out


def _copy_main(repo: Path, dest: Path) -> str:
    sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "origin/main"], check=True, capture_output=True, text=True).stdout.strip()
    data = subprocess.run(["git", "-C", str(repo), "archive", "--format=tar", sha], check=True, capture_output=True).stdout
    dest.mkdir(parents=True, exist_ok=False)
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(dest, filter="tar")
    return sha


def _run(binary: str, cwd: Path, args: list[str]) -> tuple[int, set[str]]:
    proc = subprocess.run([binary, *args], cwd=cwd, capture_output=True, text=True)
    lines = {line.rstrip() for line in (proc.stdout + proc.stderr).splitlines() if line.strip()}
    return proc.returncode, lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ecosystem-root", type=Path, required=True)
    parser.add_argument("--workdir", type=Path, required=True, help="a directory that does not exist yet; the copies go here")
    parser.add_argument("--old-bin", required=True)
    parser.add_argument("--new-bin", required=True)
    ns = parser.parse_args()

    eco = ns.workdir.resolve()
    eco.mkdir(parents=True, exist_ok=False)
    for repo in OWN_EXCLUDES:
        sha = _copy_main(ns.ecosystem_root / repo, eco / repo)
        print(f"copied {repo} origin/main {sha[:8]}")

    changed = 0
    for repo, own in OWN_EXCLUDES.items():
        for label, args in (("own+skip", [*_excludes(own), "--cross-repo", "skip"]), ("weekly+check", [*_excludes(WEEKLY), "--cross-repo", "check"])):
            old_rc, old_lines = _run(ns.old_bin, eco / repo, args)
            new_rc, new_lines = _run(ns.new_bin, eco / repo, args)
            only_new = sorted(line for line in new_lines - old_lines if "checked" not in line.lower() or "broken" in line.lower())
            only_old = sorted(line for line in old_lines - new_lines if "checked" not in line.lower() or "broken" in line.lower())
            verdict = "same" if old_rc == new_rc else "CHANGED"
            if old_rc != new_rc:
                changed += 1
            print(f"\n=== {repo} [{label}] exit old={old_rc} new={new_rc} ({verdict}); lines only-new={len(only_new)} only-old={len(only_old)}")
            for line in only_new[:40]:
                print(f"  + {line[:300]}")
            for line in only_old[:40]:
                print(f"  - {line[:300]}")
    print(f"\nruns whose exit code changed: {changed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
