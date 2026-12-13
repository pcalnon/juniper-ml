#!/usr/bin/env python3
"""Session 9 (third run): apply lane P9's pre-push fixes to the live files, with the arc's applier (--strict).

P9 (tmp/reeval/s9/prepush/fixes.json) ran while the Overtoad's dialogs 5 and 6 on line L5's questions were still open,
so its P9-1a, P9-1b and P9-1e name only L5D-Q1 to Q9 and Q11 to Q17 as answered; all 22 were answered before the push
(the running log's line of 2026-12-13T21:02:16Z gives each dialog's answer time). Their new texts are replaced below by
texts naming all 22, as P9-1 itself asks ("If dialogs 5 and 6 are answered before the push, extend the fix text").
Every other fix is P9's as written. P9-1b's fix is also applied to tmp/reeval/s9c/log_row_final.txt, the archived copy's
source. Each target is patched to a copy under tmp/reeval/s9c/prepush_apply/, then copied over the live file.
Writes tmp/reeval/s9c/prepush_fixes_applied.json (the fixes as applied). Usage (from the checkout root):
    python3 -B tmp/reeval/s9c/apply_prepush_fixes.py [--dry-run]
"""

from __future__ import annotations

import json
import shutil
import subprocess  # nosec B404 -- runs the arc's applier with an argument list
import sys
from pathlib import Path

ROOT = Path.cwd()
SRC = ROOT / "tmp" / "reeval" / "s9" / "prepush" / "fixes.json"
OUT = ROOT / "tmp" / "reeval" / "s9c" / "prepush_apply"
APPLIED = ROOT / "tmp" / "reeval" / "s9c" / "prepush_fixes_applied.json"
ROW_SOURCE = "tmp/reeval/s9c/log_row_final.txt"
ANSWERED = ("v1.5's text was fixed when it was installed (2026-12-13T12:37:03Z), before the Overtoad was first asked line"
            " L5's questions (12:39:36Z); the Overtoad answered all 22 of them (L5D-Q1 to Q9 and Q11 to Q23, in six dialogs"
            " answered at 12:54:27Z, 13:24:57Z, 20:29:18Z, 20:44:23Z, 20:52:17Z and 21:01:34Z: the arc's running log,"
            " `tmp/reeval/RUNNING_LOG.md`, its line of 2026-12-13T21:02:16Z) before this push: rulings for line L5's"
            " pre-registration (C3-16's among them, L5D-Q9), none of which changes v1.5's text or is a computed SESOI or PES"
            " value. |")
EXTENDED = {
    "P9-1a": "and none of them holds an L5 result or a computed SESOI or PES value. " + ANSWERED,
    "P9-1b": "and none of them holds an L5 result or a computed SESOI or PES value. " + ANSWERED,
    "P9-1e": ("The questions were asked after L5Q's fixes, from 2026-12-13T12:39:36Z, while this\n"
              "  pull request's checks ran (`tmp/reeval/RUNNING_LOG.md` at 2026-12-13T11:55:29Z), and before any SESOI or PES value was\n"
              "  computed; the Overtoad answered all 22 (L5D-Q1 to Q9 and Q11 to Q23) before this pull request was pushed (the\n"
              "  same log at 2026-12-13T21:02:16Z: six dialogs answered from 12:54:27Z to 21:01:34Z), rulings for line L5's\n"
              "  pre-registration that change no text of v1.5;"),
}


def main() -> int:
    dry = "--dry-run" in sys.argv[1:]
    fixes = json.loads(SRC.read_text(encoding="utf-8"))
    for f in fixes:
        if f["id"] in EXTENDED:
            f["new"] = EXTENDED[f["id"]]
    if sum(f["id"] in EXTENDED for f in fixes) != len(EXTENDED):
        sys.exit("an extended fix is missing from P9's list")
    targets: dict[str, list[dict]] = {}
    for f in fixes:
        targets.setdefault(f["file"], []).append(f)
    row = [f for f in fixes if f["id"] == "P9-1b"]
    targets[ROW_SOURCE] = [dict(row[0], file=ROW_SOURCE)]
    OUT.mkdir(parents=True, exist_ok=True)
    plan = []
    for k, (target, mine) in enumerate(sorted(targets.items())):
        fx = OUT / f"fixes_{k:02d}.json"
        fx.write_text(json.dumps(mine, indent=1) + "\n", encoding="utf-8")
        out = OUT / f"out_{k:02d}_{Path(target).name}"
        run = subprocess.run([sys.executable, "-B", "util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py", "--target", target,
                              "--out", str(out.relative_to(ROOT)), str(fx.relative_to(ROOT)), "--strict"],
                             capture_output=True, text=True, check=False)
        summary = [line for line in run.stdout.splitlines() if line.startswith("SUMMARY")]
        print(f"{target}: {[f['id'] for f in mine]} exit {run.returncode} {summary}")
        if run.returncode:
            sys.exit(run.stdout[-800:] + run.stderr[-800:])
        plan.append((out, ROOT / target))
    if not dry:
        for out, live in plan:
            shutil.copyfile(out, live)
        APPLIED.write_text(json.dumps(fixes, indent=1) + "\n", encoding="utf-8")
    print(f"{len(fixes)} fixes on {len(plan)} targets ({'dry run' if dry else 'copied over the live files'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
