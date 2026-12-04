#!/usr/bin/env python3
"""Sweep every active repository for locks that rely on the `mkdir` BINARY being exclusive (juniper-ml#2752).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (the Overtoad's 2026-12-03 ruling: "sweep all active repos for this bug")
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/experiment_stack.bash (create_lockdir), juniper-ml#2752,
         util/ad-hoc/2026-12-02_experiment_stack_port_race_repro.bash

The bug: on a host whose /usr/bin/mkdir is uutils coreutils 0.10.0, `mkdir DIR` exits 0 when a concurrent creator wins
between its stat pre-check and its mkdir(2), so `mkdir "$lock" && ...` / `if mkdir "$lock"` admits two holders.
`os.mkdir` (the syscall) and bash's `set -o noclobber` / `flock` are not affected.

Scope (2026-10-26 counting-scripts rule, chosen deliberately): the TRACKED files at each repository's default-branch
head, fetched as a GitHub tarball into this checkout's tmp/. An untracked tmp/ can never be in a tarball, and a
top-level tmp/ is skipped as well, so the scope is "each repo with its tmp/ excluded". No other session's checkout is
read. "Active" = not archived and pushed within --days (default 90) of now; the list is printed.

    python3 util/ad-hoc/2026-12-03_mkdir_lock_sweep.py [--days 90] [--owner pcalnon] [--out tmp/r5/sweep]

Every `mkdir` invocation in a shell-like context is classified:
  LOCK-CANDIDATE    the exit status is consumed (if / while / until / ! / && / ||) and -p is absent: the idiom the bug breaks
  P-STATUS          the same with -p: never exclusive by design, so a lock built on it is broken everywhere
  PLAIN             created, status not consumed (a failure aborts under set -e, or is ignored): not the bug
  PY-SUBPROCESS     Python runs the mkdir binary (rare): read by hand
Lock-like `ln` / `mv` / `cp` lines (status consumed, "lock" in the line) are listed too, for a human to judge.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import shlex
import subprocess
import sys
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SHELL_SUFFIXES = {".sh", ".bash", ".zsh", ".ksh", ".mk", ".yml", ".yaml", ".service", ".timer", ".socket", ".bats", ".envrc"}
DOC_SUFFIXES = {".md", ".rst", ".txt", ".adoc"}
SHELL_NAMES = {"Makefile", "makefile", "GNUmakefile", "Dockerfile", "Justfile", "justfile"}
MKDIR = re.compile(r"(?<![\w./-])mkdir(?![\w-])")
# Matched against the text BEFORE `mkdir`. A mkdir inside an if / elif / while / until condition list (no `;` since the
# keyword) has its status consumed, as does a negated one. (The first version right-stripped this text and then required
# whitespace after the keyword, so it read every `if mkdir` / `elif mkdir` lock -- the #2752 one included -- as PLAIN; it
# also counted any mkdir right of `&&` as consumed. SELF_TEST pins both.)
CONTROL = re.compile(r"(^|[;&|({]|\bthen\b|\bdo\b|\belse\b)\s*(if|elif|while|until)\b[^;]*$|(^|[;&|({])\s*!\s*$")
AFTER = re.compile(r"^[^;#]*?(&&|\|\|)")
PY_MKDIR = re.compile(r"""(subprocess\.\w+|check_call|check_output|Popen|run)\s*\(\s*\[?\s*["']mkdir["']|os\.system\s*\(\s*f?["']mkdir\b|["']mkdir\s""")
OTHER_LOCK = re.compile(r"(?<![\w./-])(ln|mv|cp)\s[^#\n]*lock", re.IGNORECASE)


def gh(*args: str, binary: bool = False) -> "bytes | str":
    proc = subprocess.run(["gh", *args], capture_output=True, timeout=600)
    if proc.returncode != 0:
        raise SystemExit(f"gh {' '.join(args)} failed: {proc.stderr.decode(errors='replace')[:300]}")
    return proc.stdout if binary else proc.stdout.decode()


def active_repos(owner: str, days: int) -> "list[dict]":
    listing = json.loads(gh("repo", "list", owner, "--limit", "500", "--json", "name,isArchived,pushedAt,defaultBranchRef"))
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    out = []
    for repo in listing:
        pushed = dt.datetime.fromisoformat(repo["pushedAt"].replace("Z", "+00:00"))
        if repo["isArchived"] or pushed < cutoff:
            continue
        branch = (repo.get("defaultBranchRef") or {}).get("name") or "main"
        out.append({"name": repo["name"], "pushed": repo["pushedAt"], "branch": branch})
    return sorted(out, key=lambda r: r["name"])


def fetch(owner: str, repo: dict, out: Path) -> Path:
    sha = gh("api", f"repos/{owner}/{repo['name']}/commits/{repo['branch']}", "--jq", ".sha").strip()
    repo["sha"] = sha
    dest = out / "src" / f"{repo['name']}-{sha[:12]}"
    if dest.is_dir():
        return dest
    tarball = out / "tarballs" / f"{repo['name']}-{sha[:12]}.tar.gz"
    tarball.parent.mkdir(parents=True, exist_ok=True)
    if not tarball.exists():
        tarball.write_bytes(gh("api", f"repos/{owner}/{repo['name']}/tarball/{sha}", binary=True))
    staging = out / "src" / f".staging-{repo['name']}"
    staging.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tarball) as archive:
        archive.extractall(staging, filter="data")
    (top,) = list(staging.iterdir())
    top.rename(dest)
    staging.rmdir()
    return dest


def kind_of(path: Path) -> "str | None":
    if path.name in SHELL_NAMES or path.name.startswith("Dockerfile") or path.suffix in SHELL_SUFFIXES:
        return "shell"
    if path.suffix == ".py":
        return "python"
    if path.suffix in DOC_SUFFIXES:
        return "doc"
    try:
        with path.open("rb") as handle:
            first = handle.readline(200)
    except OSError:
        return None
    if first.startswith(b"#!") and re.search(rb"\b(ba|z|k|da)?sh\b", first):
        return "shell"
    return None


def has_parents_flag(rest: str) -> bool:
    try:
        tokens = shlex.split(rest, comments=True, posix=True)
    except ValueError:
        tokens = rest.split()
    skip_next = False
    for token in tokens:
        if skip_next:
            skip_next = False
            continue
        if token == "--":
            break
        if token in ("--parents",) or token.startswith("--parents"):
            return True
        if token in ("-m", "--mode", "-Z", "--context"):
            skip_next = token in ("-m", "--mode")
            continue
        if token.startswith("--"):
            continue
        if token.startswith("-") and len(token) > 1:
            cluster = token[1:]
            if "m" in cluster:
                cluster = cluster.split("m", 1)[0]
            if "p" in cluster:
                return True
            continue
        break
    return False


def classify(line: str, match: re.Match) -> str:
    before = line[: match.start()]
    rest = line[match.end():]
    parents = has_parents_flag(rest)
    consumed = bool(CONTROL.search(before)) or bool(AFTER.search(rest))
    if consumed:
        return "P-STATUS" if parents else "LOCK-CANDIDATE"
    return "PLAIN"


SELF_TEST = (
    ('        elif mkdir "${lockdir}" 2>/dev/null; then', "LOCK-CANDIDATE"),  # the #2752 lock, as main had it
    ('if mkdir "$lock" 2>/dev/null; then', "LOCK-CANDIDATE"),
    ('if ! mkdir "$d"; then', "LOCK-CANDIDATE"),
    ('until mkdir "$lock"; do sleep 1; done', "LOCK-CANDIDATE"),
    ('while ! mkdir "$lock" 2>/dev/null; do', "LOCK-CANDIDATE"),
    ('mkdir "$lock" && echo got', "LOCK-CANDIDATE"),
    ('mkdir "$out" || { echo REFUSED; exit 2; }', "LOCK-CANDIDATE"),
    ('mkdir -m 700 "$d" && touch "$d/x"', "LOCK-CANDIDATE"),
    ('mkdir -p "$d" || exit 1', "P-STATUS"),
    ('if mkdir -p "$d"; then', "P-STATUS"),
    ('mkdir -m 700 -p "$d" && x', "P-STATUS"),
    ('mkdir --parents "$d" || exit', "P-STATUS"),
    ('mkdir -pv "$d"', "PLAIN"),
    ('mkdir "$d"', "PLAIN"),
    ('cd "$x" && mkdir "$d"', "PLAIN"),
    ('if cd "$x" && mkdir "$lock"; then', "LOCK-CANDIDATE"),
    ('if [ -n "$x" ]; then mkdir "$d"; fi', "PLAIN"),
    ('! mkdir "$lock" 2>/dev/null', "LOCK-CANDIDATE"),
)


def self_test() -> None:
    """The classifier must find every lock idiom it is meant to; a sweep that cannot fail proves nothing."""
    bad = []
    for line, want in SELF_TEST:
        match = MKDIR.search(line)
        got = classify(line, match) if match else "NO-MATCH"
        if got != want:
            bad.append(f"{line!r}: want {want}, got {got}")
    if bad:
        raise SystemExit("classifier self-test FAILED:\n  " + "\n  ".join(bad))
    print(f"classifier self-test: {len(SELF_TEST)} of {len(SELF_TEST)} cases pass")


def scan(root: Path) -> "list[dict]":
    findings = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if not path.is_file() or path.is_symlink() or rel.parts[0] == "tmp" or ".git" in rel.parts:
            continue
        try:
            if path.stat().st_size > 5 * 1024 * 1024:
                continue
            data = path.read_bytes()
        except OSError:
            continue
        if b"\0" in data[:8192]:
            continue
        kind = kind_of(path)
        if kind is None:
            continue
        text = data.decode(errors="replace")
        for number, line in enumerate(text.splitlines(), 1):
            stripped = line.lstrip()
            if kind != "doc" and stripped.startswith("#") and not stripped.startswith("#!"):
                continue
            if kind == "python":
                if PY_MKDIR.search(line):
                    findings.append({"path": str(rel), "line": number, "kind": kind, "class": "PY-SUBPROCESS", "text": line.strip()[:240]})
                continue
            for match in MKDIR.finditer(line):
                findings.append({"path": str(rel), "line": number, "kind": kind, "class": classify(line, match), "text": line.strip()[:240]})
                break
            if OTHER_LOCK.search(line) and (CONTROL.search(line) or "&&" in line or "||" in line):
                findings.append({"path": str(rel), "line": number, "kind": kind, "class": "OTHER-LOCK-LIKE", "text": line.strip()[:240]})
    return findings


def main(argv: "list[str]") -> int:
    # The arguments are read by hand, so without this an unknown flag such as --help started a full sweep (2026-12-03).
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    days = int(argv[argv.index("--days") + 1]) if "--days" in argv else 90
    owner = argv[argv.index("--owner") + 1] if "--owner" in argv else "pcalnon"
    out = REPO / (argv[argv.index("--out") + 1] if "--out" in argv else "tmp/r5/sweep")
    out.mkdir(parents=True, exist_ok=True)
    self_test()
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    repos = active_repos(owner, days)
    print(f"measured_at={stamp} owner={owner} active = not archived, pushed within {days} days: {len(repos)} repos")
    report = {"measured_at": stamp, "days": days, "repos": []}
    for repo in repos:
        root = fetch(owner, repo, out)
        findings = scan(root)
        counts: "dict[str, int]" = {}
        for finding in findings:
            counts[finding["class"]] = counts.get(finding["class"], 0) + 1
        report["repos"].append({**repo, "findings": findings, "counts": counts})
        print(f"  {repo['name']}@{repo['sha'][:12]} ({repo['branch']}, pushed {repo['pushed'][:10]}): {counts or 'no mkdir lines'}")
    path = out / f"sweep-{stamp}.json"
    path.write_text(json.dumps(report, indent=1) + "\n")
    print(f"written: {path.relative_to(REPO)}")
    for repo in report["repos"]:
        for finding in repo["findings"]:
            if finding["class"] in ("LOCK-CANDIDATE", "P-STATUS", "PY-SUBPROCESS", "OTHER-LOCK-LIKE"):
                print(f"{finding['class']:16s} {repo['name']}:{finding['path']}:{finding['line']} [{finding['kind']}] {finding['text'][:160]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
