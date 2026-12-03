#!/usr/bin/env python3
"""
Re-cut ruling 53's pull request over a newer main: its three shared documents re-applied, its code copied as built.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 21)
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- re-cuts tmp/flood4/session20/fix/r53/final/ (built on a5a3bfce) over the main it will land on
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_flood4_s19_r50_recut.py (whose ``rebuild`` and REFERENCE.md renumbering this reuses);
         util/ad-hoc/2026-11-30_flood4_s19_ml_pr_checks.py (checks what this writes)

Why
---
Ruling 53's builder (session 20) wrote six files over ``a5a3bfce``. Since then main gained entries in ``CHANGELOG.md``,
``juniper-service-core/CHANGELOG.md`` and ``docs/REFERENCE.md`` (juniper-ml#2733 among them, which also stamped
REFERENCE.md 0.6.93, the number ruling 53's build had taken). Session 19's re-cut handles the root CHANGELOG and
REFERENCE.md; the service-core CHANGELOG moved too, so it goes through the same block re-application here. The three
code files have not moved on main and are copied unchanged; the script refuses if main's copy of any of them differs
from the build's base.

What it does
------------
``--build`` is the r53 build directory (``base/`` = a5a3bfce's copies of the edited files, ``final/`` = the change).
``--new-base-sha`` is main now. Exports main's copies of the six files into ``--out``/base, runs session 19's re-cut for
``docs/REFERENCE.md`` (the version becomes main's next patch, the history row moves after main's newest), then rebuilds
``CHANGELOG.md`` here with the same ``rebuild`` and renumbers the REFERENCE.md version only inside this change's own
entry (session 19's script renumbers every mention of the number, and main's entry for juniper-ml#2733 cites the same
0.6.93 this build took), re-applies the service-core CHANGELOG's blocks the same way, copies the three code files, and
writes everything to ``--out``/final. Prints what it did; exit 1 on any mismatch.

Usage
-----
    python3 util/ad-hoc/2026-12-03_flood4_s21_r53_recut.py --build DIR --new-base-sha SHA --out DIR --date YYYY-MM-DD
"""

from __future__ import annotations

import argparse
import importlib.util
import shutil
import subprocess  # nosec B404 - runs git show and session 19's re-cut with fixed argument lists
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECUT = ROOT / "util" / "ad-hoc" / "2026-11-30_flood4_s19_r50_recut.py"
DOCS = ("CHANGELOG.md", "docs/REFERENCE.md")
SC_CHANGELOG = "juniper-service-core/CHANGELOG.md"
ENTRY_HEAD = "- **`juniper-service-core`: a busy worker is refused a second task, and `cancel_round()` releases the workers that held"
CODE = (
    "juniper-service-core/juniper_service_core/workers/coordinator.py",
    "juniper-service-core/tests/test_coordinator_busy_refusal_and_cancel_release.py",
    "juniper-service-core/tests/test_worker_stream_edges.py",
)


def git_show(rev: str, path: str) -> str:
    proc = subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{path}"], capture_output=True, text=True, check=False)  # nosec B603 B607
    if proc.returncode != 0:
        raise SystemExit(f"git show {rev}:{path}: {proc.stderr.strip()}")
    return proc.stdout


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--build", required=True, type=Path)
    ap.add_argument("--new-base-sha", required=True)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--date", required=True)
    args = ap.parse_args()
    old_sha = (args.build / "BASE_SHA").read_text(encoding="utf-8").strip()
    new_base = args.out / "base"
    for rel in DOCS + (SC_CHANGELOG,) + CODE:
        if rel == CODE[1]:
            continue  # new in this change: main has no copy
        dest = new_base / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(git_show(args.new_base_sha, rel), encoding="utf-8")
    (new_base / "BASE_SHA").write_text(args.new_base_sha + "\n", encoding="utf-8")

    for rel in (CODE[0], CODE[2]):
        if git_show(old_sha, rel) != git_show(args.new_base_sha, rel):
            raise SystemExit(f"{rel} moved on main since {old_sha[:8]}: re-apply its edit instead of copying it")

    old_base = args.out / "old_base"
    for rel in DOCS + (SC_CHANGELOG,):
        dest = old_base / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(git_show(old_sha, rel), encoding="utf-8")

    final = args.out / "final"
    if final.exists():
        shutil.rmtree(final)
    proc = subprocess.run(  # nosec B603 - fixed argument list
        [sys.executable, str(RECUT), "--old-base", str(old_base), "--change", str(args.build / "final"), "--new-base", str(new_base), "--out", str(final), "--date", args.date],
        capture_output=True,
        text=True,
        check=False,
    )
    print(proc.stdout.strip())
    if proc.returncode != 0:
        print(proc.stderr.strip())
        return 1

    spec = importlib.util.spec_from_file_location("flood4_s19_r50_recut", RECUT)
    recut = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(recut)
    rd = lambda base, rel: (base / rel).read_text(encoding="utf-8").split("\n")  # noqa: E731

    # Session 19's re-cut renumbers EVERY "`docs/REFERENCE.md` (OLD)" mention in CHANGELOG.md. Main now holds another
    # entry citing the same number (juniper-ml#2733 stamped 0.6.93, the number this build took), so the root CHANGELOG
    # is rebuilt here instead, and only this change's own entry is renumbered.
    ref_text = (final / "docs/REFERENCE.md").read_text(encoding="utf-8")
    target = ref_text.split("**Version:** ", 1)[1].split("\n", 1)[0].strip()
    # Session 19's re-cut renumbers the history row but keeps the build's date in it; the row takes --date, as the
    # header and footer stamps do.
    rows = [line for line in ref_text.split("\n") if line.startswith(f"| {target}  | ")]
    if len(rows) != 1:
        raise SystemExit(f"docs/REFERENCE.md: this change's history row {target} found {len(rows)} times")
    cells = rows[0].split(" | ", 2)
    ref_text = ref_text.replace(rows[0], " | ".join([cells[0], args.date, cells[2]]), 1)
    (final / "docs/REFERENCE.md").write_text(ref_text, encoding="utf-8")
    old_ver = (args.build / "final" / "docs/REFERENCE.md").read_text(encoding="utf-8").split("**Version:** ", 1)[1].split("\n", 1)[0].strip()
    out, notes, _ = recut.rebuild(rd(old_base, "CHANGELOG.md"), rd(args.build / "final", "CHANGELOG.md"), rd(new_base, "CHANGELOG.md"), lambda line: False)
    text = "\n".join(out)
    if text.count(ENTRY_HEAD) != 1:
        raise SystemExit(f"CHANGELOG.md: this change's entry head occurs {text.count(ENTRY_HEAD)} times")
    start = text.index(ENTRY_HEAD)
    end = text.index("\n\n", start)
    entry = text[start:end]
    mention = f"`docs/REFERENCE.md` ({old_ver})"
    n = entry.count(mention)
    text = text[:start] + entry.replace(mention, f"`docs/REFERENCE.md` ({target})") + text[end:]
    (final / "CHANGELOG.md").write_text(text, encoding="utf-8")
    print(f"CHANGELOG.md (rebuilt here): " + "; ".join(notes) + f"; renumbered {n} mention(s) inside this change's own entry only ({old_ver} -> {target})")

    out, notes, _ = recut.rebuild(rd(old_base, SC_CHANGELOG), rd(args.build / "final", SC_CHANGELOG), rd(new_base, SC_CHANGELOG), lambda line: False)
    dest = final / SC_CHANGELOG
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(out), encoding="utf-8")
    print(f"{SC_CHANGELOG}: " + "; ".join(notes))

    for rel in CODE:
        dest = final / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(args.build / "final" / rel, dest)
    print("copied " + ", ".join(CODE))
    return 0


if __name__ == "__main__":
    sys.exit(main())
