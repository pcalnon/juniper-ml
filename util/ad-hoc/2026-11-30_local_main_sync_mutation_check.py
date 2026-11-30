#!/usr/bin/env python3
"""
Prove tests/test_local_main_sync.py binds what util/local_main_sync.py and util/git_hooks/* do.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the local-main guard (notes/JUNIPER_2026-11-29_JUNIPER-ML_LOCAL-MAIN-DIVERGENCE-ROOT-CAUSE.md)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)

A green suite proves the tool and its suite agree; it does not prove the suite would notice the tool breaking. For the
control and for each mutant this copies the tool, its two hooks and the suite into a fresh tree under the checkout's
``tmp/local-main-sync-mutants/`` (the suite finds the sources relative to itself), makes one exact-once text
substitution, and runs the suite there. The control must pass; every mutant must fail at least one test. A pattern
that does not occur exactly once is reported BAD-MUTANT and counts as a survivor, so a stale list cannot pass.

The suite's children get ``TMPDIR`` under that directory, whatever the caller's is.

Usage:  python3 util/ad-hoc/2026-11-30_local_main_sync_mutation_check.py [--only SUBSTRING]
Exit 0 when the control passes and every mutant is killed; 1 otherwise.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess  # nosec B404 -- the suite in argv form, no shell
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tmp" / "local-main-sync-mutants"
FILES = ["util/local_main_sync.py", "util/git_hooks/prepare-commit-msg", "util/git_hooks/pre-rebase", "tests/test_local_main_sync.py"]

MUTANTS = [
    ("pcm: never refuse", "util/git_hooks/prepare-commit-msg", "EOF\nexit 1\n", "EOF\nexit 0\n"),
    ("pcm: guard any branch name but main", "util/git_hooks/prepare-commit-msg", '[ "$branch" = main ] || exit 0', '[ "$branch" = master ] || exit 0'),
    ("pcm: bypass always on", "util/git_hooks/prepare-commit-msg", '[ "${JUNIPER_ALLOW_COMMIT_ON_MAIN:-}" = 1 ] && exit 0', "exit 0"),
    ("pcm: refuse on detached HEAD too", "util/git_hooks/prepare-commit-msg", "2>/dev/null) || exit 0", "2>/dev/null) || exit 1"),
    ("pcm: always the in-place tool hint", "util/git_hooks/prepare-commit-msg", "[ -f util/local_main_sync.py ] || tool=", "true || tool="),
    ("pcm: never the in-place tool hint", "util/git_hooks/prepare-commit-msg", "[ -f util/local_main_sync.py ] || tool=", "false || tool="),
    ("pre-rebase: always the in-place tool hint", "util/git_hooks/pre-rebase", "[ -f util/local_main_sync.py ] || tool=", "true || tool="),
    ("pre-rebase: never the in-place tool hint", "util/git_hooks/pre-rebase", "[ -f util/local_main_sync.py ] || tool=", "false || tool="),
    ("pre-rebase: always allow", "util/git_hooks/pre-rebase", '[ "$ahead" = 0 ] && exit 0', "exit 0"),
    ("pre-rebase: refuse every main rebase", "util/git_hooks/pre-rebase", '[ "$ahead" = 0 ] && exit 0', "true"),
    ("pre-rebase: guard every branch", "util/git_hooks/pre-rebase", '[ "$branch" = main ] || exit 0', "true"),
    ("guard: no ff-only option", "util/local_main_sync.py", '("branch.main.mergeoptions", "--ff-only")', '("branch.main.mergeoptions", "--ff")'),
    ("guard: no rebase=false", "util/local_main_sync.py", '(("branch.main.rebase", "false"), ', "("),
    ("guard: foreign hook treated as ours", "util/local_main_sync.py", 'return "stale" if MARKER in content else "foreign"', 'return "stale"'),
    ("guard: installs non-executable", "util/local_main_sync.py", "staging.chmod(0o755)", "staging.chmod(0o644)"),
    ("guard: conflicts ignored", "util/local_main_sync.py", '        if notes:\n            print("REFUSED: nothing was changed.")', '        if False:\n            print("REFUSED: nothing was changed.")'),
    ("guard: remove ignores hook ownership", "util/local_main_sync.py", '            elif state == "foreign":\n                notes.append(f"hook {directory / name} is not one this tool installed; left alone")', '            elif state == "foreign":\n                actions.append((f"remove hook {directory / name}", partial((directory / name).unlink)))'),
    ("guard: remove unsets a setting it does not own", "util/local_main_sync.py", '            elif state != "unset":\n                notes.append(f"{key} is {state!r}, not {wanted!r}; left alone")', '            elif state != "unset":\n                actions.append((f"git config --unset {key}", partial(git.run, "config", "--local", "--unset", key)))'),
    ("guard: ignores core.hooksPath", "util/local_main_sync.py", 'git.out("rev-parse", "--path-format=absolute", "--git-path", "hooks")', 'git.out("rev-parse", "--path-format=absolute", "--git-common-dir") + "/hooks"'),
    ("status: exit 0 when diverged", "util/local_main_sync.py", "return 1 if snap.ahead else 0", "return 0"),
    ("status: no upstream attribution", "util/local_main_sync.py", 'last = git.out("log", "-1", "--format=%h %s", REMOTE_REF, "--", path) or None', "last = None"),
    ("status: no equal marks", "util/local_main_sync.py", 'if line.startswith("- ")}', 'if line.startswith("= ")}'),
    ("status: no merge marks", "util/local_main_sync.py", 'mark="M" if full in merges else', "mark="),
    ("status: no fetch", "util/local_main_sync.py", '        git.run("fetch", "--quiet", REMOTE, FETCH_REFSPEC)', "        pass"),
    ("status: add/delete swapped", "util/local_main_sync.py", '{"A": "add", "D": "delete"}', '{"A": "delete", "D": "add"}'),
    ("status: tree comparison instead of the landing merge", "util/local_main_sync.py", "    target = lines[0].strip() if merged else LOCAL_REF", "    target = LOCAL_REF"),
    ("status: conflicts not reported", "util/local_main_sync.py", "    conflicted = {line for line in lines[1:] if line.strip()} if merged and proc.returncode == 1 else set()", "    conflicted: set = set()"),
    ("repair: no backup", "util/local_main_sync.py", '            git.run("branch", backup, snap.local)', "            pass"),
    ("repair: --hard instead of --keep", "util/local_main_sync.py", 'git.run("reset", "--keep", REMOTE_REF, cwd=checkout)', 'git.run("reset", "--hard", REMOTE_REF, cwd=checkout)'),
    ("repair: refused run keeps its backup", "util/local_main_sync.py", '            git.run("update-ref", "-d", f"refs/heads/{backup}", snap.local, check=False)', "            pass"),
    ("repair: no in-progress check", "util/local_main_sync.py", "        if busy:\n", "        if False:\n"),
    ("repair: applies without --apply", "util/local_main_sync.py", '    if not args.apply:\n        print("Dry run: nothing was changed. Re-run with --apply to do it.")\n        return 0\n    try:', "    try:"),
    ("repair: runs in cwd, not the main checkout", "util/local_main_sync.py", 'git.run("reset", "--keep", REMOTE_REF, cwd=checkout)', 'git.run("reset", "--keep", REMOTE_REF)'),
    ("repair: unnumbered backup names", "util/local_main_sync.py", '        name, n = f"{base}-{n}", n + 1', "        break"),
    ("repair: no ff when behind", "util/local_main_sync.py", '            git.run("merge", "--ff-only", "--quiet", REMOTE_REF, cwd=checkout)', "            pass"),
]


def run_suite(tree: Path) -> subprocess.CompletedProcess:
    tmpdir = tree / "tmpdir"
    tmpdir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, TMPDIR=str(tmpdir))
    return subprocess.run([sys.executable, "-m", "unittest", "tests/test_local_main_sync.py"], cwd=tree, env=env, capture_output=True, text=True, timeout=900)  # nosec B603


def stage(name: str) -> Path:
    tree = OUT / name
    for rel in FILES:
        (tree / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, tree / rel)
    return tree


def main() -> int:
    parser = argparse.ArgumentParser(description="Prove tests/test_local_main_sync.py binds the local-main guard: every mutant must fail it.")
    parser.add_argument("--only", default="", help="run only the mutants whose label contains this text")
    args = parser.parse_args()
    shutil.rmtree(OUT, ignore_errors=True)
    control = run_suite(stage("control"))
    if control.returncode != 0:
        print("CONTROL FAILED: the unmutated suite does not pass, so no mutant result means anything")
        print(control.stderr[-2000:])
        return 1
    print("control  passes")
    chosen = [m for m in MUTANTS if args.only in m[0]]
    survivors = 0
    for n, (label, rel, old, new) in enumerate(chosen):
        tree = stage(f"m{n:02d}")
        target = tree / rel
        text = target.read_text()
        if text.count(old) != 1:
            print(f"BAD-MUTANT {label}: the pattern occurs {text.count(old)} times in {rel}")
            survivors += 1
            continue
        target.write_text(text.replace(old, new))
        proc = run_suite(tree)
        failing = [line for line in proc.stderr.splitlines() if line.startswith(("FAIL:", "ERROR:"))]
        verdict = "KILLED  " if proc.returncode != 0 else "SURVIVED"
        survivors += proc.returncode == 0
        print(f"{verdict} {label}  ({len(failing)} failing{': ' + failing[0][:90] if failing else ''})", flush=True)
    print(f"\n{len(chosen) - survivors}/{len(chosen)} killed")
    return 1 if survivors else 0


if __name__ == "__main__":
    sys.exit(main())
