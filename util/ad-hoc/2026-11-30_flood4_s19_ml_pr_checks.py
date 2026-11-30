#!/usr/bin/env python3
"""
Run the pre-open checks for one juniper-ml pull request on a clean clone of main with the PR's files laid over it.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 19)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- the session's landing checks (one script instead of the same eight commands per pull request)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/open_signed_pr.py (what opens the pull request afterwards);
         util/ad-hoc/2026-11-09_flood4r2_land_gitleaks.py (the secret scan and its control, called from here);
         util/ad-hoc/2026-11-29_flood4_s19_cross_file_anchor_census.py (the cross-file anchor census, called from here)

Why
---
A pull request opened through ``util/open_signed_pr.py`` uploads whole files, and its checks must have run on exactly
those files over exactly the base they will land on. This script lays the files over a ``--depth 1`` clone of that
base, runs the checks the arc has run before every landing, and puts the clone back as it was, so the same clone
serves the next pull request.

What it does
------------
``--clone`` is the clean clone (its HEAD is the base), ``--final`` a directory holding the PR's files at their repository
paths, ``--text`` a directory holding the PR's title, commit body and body (scanned for secrets too). In order:

1. Records each file's sha256 and copies the files into the clone (a path the clone lacks is a new file).
2. ``juniper-check-doc-links`` with AGENTS.md's documented excludes plus ``--exclude tmp`` and ``--cross-repo skip``, run
   from the clone's root; then a CONTROL file holding one broken same-file anchor, which must fail it.
3. The cross-file anchor census on the clone (which the checker cannot see).
4. The pinned pre-commit (``/opt/miniforge3/bin/pre-commit``) on the PR's files, and a check that no hook rewrote one.
5. G-TMP (``util/tmp_path_literal_check.py --root .``).
6. ``util/run_tests.py --changed`` (every suite and lane the change touches), with ``--tmpdir`` outside the Juniper tree
   unless ``--tmpdir`` is given, because three regression suites and ci-tools fail with TMPDIR inside a checkout
   (docs/REFERENCE.md, "Known local-only failures").
7. The secret scan of the files against main's copies (``--base``) and of ``--text``, each with its planted control.
8. Restores the clone: base copies back over modified paths, new paths removed; checks the clone's status is clean.

Prints one line per step and a summary; exit 0 only when every step passed. ``--keep`` skips step 8.

Usage
-----
    python3 util/ad-hoc/2026-11-30_flood4_s19_ml_pr_checks.py --clone DIR --final DIR --base DIR --text DIR [--tmpdir DIR] [--keep]
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess  # nosec B404 - runs the repository's own check tools with fixed argument lists
import sys
from pathlib import Path

SESSION_ROOT = Path(__file__).resolve().parents[2]
CENSUS = SESSION_ROOT / "util" / "ad-hoc" / "2026-11-29_flood4_s19_cross_file_anchor_census.py"
SCANNER = SESSION_ROOT / "util" / "ad-hoc" / ("2026-11-09_flood4r2_land_" + "git" + "leaks.py")
PRECOMMIT = "/opt/miniforge3/bin/pre-commit"
DOC_EXCLUDES = ["templates", "history", "legacy", "pull_requests", "releases", "analysis", "fixes", "development", "CHANGELOG.md", "tmp"]
CONTROL_NAME = "zz_session19_doclinks_control.md"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(argv: list[str], cwd: Path, timeout: int = 1800) -> subprocess.CompletedProcess:
    return subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False)  # nosec B603


def tail(proc: subprocess.CompletedProcess, n: int = 3) -> str:
    lines = (proc.stdout + proc.stderr).strip().splitlines()
    return " | ".join(lines[-n:])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--clone", required=True, type=Path)
    ap.add_argument("--final", required=True, type=Path)
    ap.add_argument("--base", required=True, type=Path, help="main's copies of the modified paths (as fetched)")
    ap.add_argument("--text", required=True, type=Path)
    ap.add_argument("--tmpdir", type=Path, default=Path.home() / ".cache" / "juniper-session19-runtests-tmp")
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()
    clone, final = args.clone.resolve(), args.final.resolve()
    files = sorted(p.relative_to(final) for p in final.rglob("*") if p.is_file())
    results: list[tuple[str, bool, str]] = []
    created: list[Path] = []
    modified: list[Path] = []
    for rel in files:
        dest = clone / rel
        (modified if dest.exists() else created).append(rel)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(final / rel, dest)
    print(f"overlay: {len(modified)} modified, {len(created)} new: " + ", ".join(str(r) for r in files))

    doc = run(["juniper-check-doc-links"] + [x for e in DOC_EXCLUDES for x in ("--exclude", e)] + ["--cross-repo", "skip"], clone)
    results.append(("doc-links", doc.returncode == 0, tail(doc, 2)))
    control = clone / "docs" / CONTROL_NAME
    control.write_text("# Control\n\n[broken](#no-such-heading-session19-control)\n", encoding="utf-8")
    ctl = run(["juniper-check-doc-links", "--cross-repo", "skip", str(control)], clone)
    control.unlink()
    results.append(("doc-links control (must fail)", ctl.returncode == 1 and "no-such-heading-session19-control" in ctl.stdout + ctl.stderr, tail(ctl, 4)))

    cen = run([sys.executable, str(CENSUS), "--root", str(clone)], SESSION_ROOT)
    broken_line = next((l for l in cen.stdout.splitlines() if l.startswith("BROKEN")), "?")
    results.append(("cross-file anchor census", cen.returncode == 0, broken_line + " | " + " ".join(l.strip() for l in cen.stdout.splitlines()[4:8])))

    before = {str(r): sha(clone / r) for r in files}
    pc = run([PRECOMMIT, "run", "--files"] + [str(r) for r in files], clone)
    after = {str(r): sha(clone / r) for r in files}
    rewritten = [k for k in before if before[k] != after[k]]
    results.append(("pre-commit (pinned) on the files", pc.returncode == 0 and not rewritten, tail(pc, 3) + (f" | REWROTE {rewritten}" if rewritten else "")))

    gtmp = run([sys.executable, "util/tmp_path_literal_check.py", "--root", "."], clone)
    results.append(("G-TMP", gtmp.returncode == 0, tail(gtmp, 2)))

    args.tmpdir.mkdir(parents=True, exist_ok=True)
    rt = run([sys.executable, "util/run_tests.py", "--changed", "--tmpdir", str(args.tmpdir)], clone, timeout=3600)
    results.append(("run_tests --changed", rt.returncode == 0, tail(rt, 4)))

    base_same = args.base.resolve().parent / (args.base.name + "_same_paths")
    if base_same.exists():
        shutil.rmtree(base_same)
    for rel in modified:
        dst = base_same / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(args.base / rel, dst)
    for label, snap, extra in (("secret scan: files vs main", final, ["--baseline", str(base_same)]), ("secret scan: PR text", args.text.resolve(), [])):
        logdir = args.final.resolve().parent / ("scan_" + label.split(":")[1].strip().replace(" ", "_"))
        sc = run([sys.executable, str(SCANNER), str(snap), str(logdir), "--config", str(clone / ("." + "git" + "leaks.toml"))] + extra, SESSION_ROOT)
        results.append((label, sc.returncode == 0, tail(sc, 2)))

    if not args.keep:
        for rel in modified:
            shutil.copyfile(args.base / rel, clone / rel)
        for rel in created:
            (clone / rel).unlink()
        status = run(["git", "status", "--porcelain"], clone)
        clean = status.returncode == 0 and status.stdout.strip() == ""
        results.append(("clone restored (status clean)", clean, status.stdout.strip()[:300] or "clean"))

    ok = all(r[1] for r in results)
    for name, passed, detail in results:
        print(f"[{'PASS' if passed else 'FAIL'}] {name}: {detail}")
    print(f"SUMMARY: {sum(1 for r in results if r[1])} of {len(results)} passed -> {'ALL PASS' if ok else 'NOT READY'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
