#!/usr/bin/env python3
"""Write the first batch of line-edit tasks whose attempts the line check has not seen, and validate their checks.

Project:     juniper-ml
Sub-Project: orchestrator (phase O8e, unseen units)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-29
Status:      ad-hoc -- evidence for notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.21
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record

The line check in code (plan §12.8, §9.20) is measured over units it has not seen, and every local task the
orchestrator held on 2026-12-29 is one of the edits its rules were fitted to. These fourteen are new: each corrects
one line of notes/ that calls a pull request or issue open which GitHub shows merged or closed
(util/ad-hoc/2026-12-29_orch_o8_unseen_candidates_pr_state.py found them; the lead read each in context). The
Overtoad, 2026-12-29 20:11Z: "Queue all 14, live on qwen2.5-coder:7b and shadow on qwen3:8b, and land the passes".

Each task has the tightened line-edit form of conf/orchestrator/decompositions/2026-12-25_line-edit-tightened.yaml
(plan §9.12): its description names its one line and quotes it, and its check tests the content the task states, the
file's Markdown structure and links, and that the diff against HEAD (the attempt's base, in a sandbox) is one hunk
replacing exactly that line. The content tests are file-wide `grep -F`: the build requires that the text which must
go occurs once in the base file and the text which must come occurs nowhere in it.

Task 14's check was tightened on 2026-12-30 (plan §9.22). Live attempt 889 and shadow attempt 910 wrote the new ending
and kept the stale "open" before it, and the check passed both: the old ending was gone and the new one present. A
task may now list in `gone` further texts that must be absent afterwards, and in `bad` whole lines that its check must
fail; --validate runs each `bad` line as a fourth case. Only task 14 has them; the other thirteen checks are as they
ran.

  (no option)      write conf/orchestrator/decompositions/2026-12-29_unseen-units-batch1.yaml and
                   util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_references.yaml from the files at BASE
  --validate DIR   in DIR, a scratch checkout at BASE, run every check three times: on the base (want fail), with
                   the reference line (want pass), and with the reference line plus a change to the next line (want
                   fail). DIR's files are restored after each. Give --path the directory holding
                   juniper-check-doc-links.

Usage: python3 util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_build.py [--validate DIR --path BIN]
"""

from __future__ import annotations

import argparse
import os
import shlex
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BASE = "ec2431fb"
OUT = ROOT / "conf" / "orchestrator" / "decompositions" / "2026-12-29_unseen-units-batch1.yaml"
REFS_OUT = ROOT / "util" / "ad-hoc" / "2026-12-29_orch_o8_unseen_batch1_references.yaml"
N = "notes/"
DEFECTS = N + "JUNIPER_2026-07-11_JUNIPER-CANOPY_TRAINING-RUNTIME-DEFECTS-PLAN.md"
RUNBOOK = N + "JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md"
ISSUES = "juniper-cascor#792 (closed 2026-12-21), juniper-cascor#793 (closed 2026-12-20) and juniper-cascor-worker#245 (open)"


def status_row(row: str, pr: str, line: int) -> dict:
    return {
        "title": f"Mark {row} merged in the training-runtime plan's status table",
        "file": DEFECTS,
        "line": line,
        "find": f"| {row.ljust(16)} | pr-open            |",
        "put": f"| {row.ljust(16)} | merged             |",
        "say": f'the status table\'s row for {row} still gives its status as "pr-open". {pr} merged on 2026-07-21. Change the status cell to "merged", padded with spaces to the cell\'s present width so the table\'s columns stay aligned. Change nothing else in the row.',
    }


# title, file, line, find (once in the line, and once in the file), put (nowhere in the base file), say (the description's lead-in after "In FILE, ")
SPECS: list[dict] = [
    {
        "title": "Record juniper-data-client#273's merge in the extraction proposal's table of copies",
        "file": N + "JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md",
        "line": 24,
        "find": "| open, awaiting merge approval |",
        "put": "| merged 2026-11-26, `51e34f71` |",
        "say": 'the table row for juniper-data-client (copy 2) gives its pull request\'s state as "open, awaiting merge approval". It is stale: juniper-data-client#273 merged on 2026-11-26 as 51e34f71. Make the State cell read "merged 2026-11-26, `51e34f71`", in the form of the row above it. Change nothing else.',
    },
    status_row("C7", "juniper-cascor#419", 531),
    status_row("N7", "juniper-canopy#465", 541),
    status_row("E1", "juniper-ml#686", 545),
    {
        "title": "Record juniper-ml#2378's merge in the flood-3 record's four rows",
        "file": N + "JUNIPER_2026-10-08_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-3-DISPOSITION.md",
        "line": 466,
        "find": "    - fix open in juniper-ml#2378;",
        "put": "    - fixed by juniper-ml#2378 (merged 2026-10-28, `db3a9087`);",
        "say": 'under "The four rows found on 2026-10-26", the item "fix open in juniper-ml#2378;" is stale: juniper-ml#2378 merged on 2026-10-28 as db3a9087. Make it read "    - fixed by juniper-ml#2378 (merged 2026-10-28, `db3a9087`);" with its four spaces of indentation. Change nothing else.',
    },
    {
        "title": "Record juniper-canopy#559's closure in the partition plan",
        "file": N + "JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_PARTITION-IMPLEMENTATION-PLAN.md",
        "line": 541,
        "find": "juniper-canopy#559, still OPEN.",
        "put": "juniper-canopy#559, closed 2026-09-23.",
        "say": 'the item for Plan §9 S-7 says juniper-canopy#559 is "still OPEN". The issue was closed on 2026-09-23. Replace "still OPEN." with "closed 2026-09-23." and keep the rest of the line. Change nothing else.',
    },
    {
        "title": "Record juniper-cascor#194's merge in the observability audit's cross-references",
        "file": N + "code-review/JUNIPER_2026-05-03_JUNIPER-ECOSYSTEM_OBSERVABILITY-AUDIT-AND-OUTSTANDING-ISSUES.md",
        "line": 160,
        "find": "juniper-cascor#194 (design doc, OPEN, deferred)",
        "put": "juniper-cascor#194 (design doc, merged 2026-05-03, `cf47c6da`; deferred)",
        "say": 'the cross-reference "juniper-cascor#194 (design doc, OPEN, deferred)" is stale: the design doc\'s pull request merged on 2026-05-03 as cf47c6da. Make the parenthesis read "(design doc, merged 2026-05-03, `cf47c6da`; deferred)". Change nothing else.',
    },
    {
        "title": "Mark Bug 4's fix merged in the image-build bugs table",
        "file": N + "observability/JUNIPER_2026-05-10_JUNIPER-ECOSYSTEM_IMAGE-BUILD-BUGS.md",
        "line": 158,
        "find": "**PR `pcalnon/juniper-canopy#265` open**",
        "put": "**MERGED** as `pcalnon/juniper-canopy#265` (`0a6741f`)",
        "say": 'the table row for Bug 4 says "**PR `pcalnon/juniper-canopy#265` open**". juniper-canopy#265 merged on 2026-05-10 as 0a6741f. Replace that bold phrase with "**MERGED** as `pcalnon/juniper-canopy#265` (`0a6741f`)", in the form of the rows above it, and keep the rest of the cell. Change nothing else.',
    },
    {
        "title": "Record juniper-ml#2763's closure in the mkdir race report",
        "file": N + "JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md",
        "line": 216,
        "find": "- **Still open**: juniper-ml#2763,",
        "put": "- **Closed 2026-12-19 by juniper-ml#3013**: juniper-ml#2763,",
        "say": 'the item that begins "- **Still open**: juniper-ml#2763," is stale: juniper-ml#3013 closed that issue on 2026-12-19. Make the item begin "- **Closed 2026-12-19 by juniper-ml#3013**: juniper-ml#2763," and keep the rest of the line. Change nothing else.',
    },
    {
        "title": "Give each of the three issues its state in the 12-19 floods record",
        "file": N + "JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CURSOR-FLOODS-2026-12-04-AND-2026-12-18-DISPOSITION.md",
        "line": 289,
        "find": "juniper-cascor#792, juniper-cascor#793 and juniper-cascor-worker#245, all open;",
        "put": ISSUES + ";",
        "say": f'the outcome "the three issues of §4" ends "juniper-cascor#792, juniper-cascor#793 and juniper-cascor-worker#245, all open;". Two have closed since: juniper-cascor#792 on 2026-12-21 and juniper-cascor#793 on 2026-12-20; juniper-cascor-worker#245 is open. Make that end read "{ISSUES};" and keep the start of the line. Change nothing else.',
    },
    {
        "title": "Give each of the three issues its state in the flood-4 record's outcomes",
        "file": N + "JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md",
        "line": 420,
        "find": "juniper-cascor#792, juniper-cascor#793 and juniper-cascor-worker#245, filed 2026-12-13 22:47Z, all open;",
        "put": ISSUES + ", filed 2026-12-13 22:47Z;",
        "say": f'the "Outcomes" item says of three issues "juniper-cascor#792, juniper-cascor#793 and juniper-cascor-worker#245, filed 2026-12-13 22:47Z, all open;". Two have closed since: juniper-cascor#792 on 2026-12-21 and juniper-cascor#793 on 2026-12-20; juniper-cascor-worker#245 is open. Make that clause read "{ISSUES}, filed 2026-12-13 22:47Z;" and keep the rest of the line as it is. Change nothing else.',
    },
    {
        "title": "Drop the stale \"open\" before juniper-ml#753 in the worktree cleanup procedure",
        "file": N + "JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md",
        "line": 419,
        "find": "arms in open juniper-ml#753",
        "put": "arms in juniper-ml#753",
        "say": 'the hermetic coverage note ends "arms in open juniper-ml#753". juniper-ml#753 merged on 2026-07-27, so "open" is stale. Remove the word "open" so the line ends "arms in juniper-ml#753". Change nothing else.',
    },
    {
        "title": "Drop the stale \"open\" before juniper-ml#729 in the operator runbook",
        "file": RUNBOOK,
        "line": 241,
        "find": "gate — open juniper-ml#729 `PackagesInputRehearsalTest`",
        "put": "gate — juniper-ml#729's `PackagesInputRehearsalTest`",
        "say": 'a sentence about the two write jobs calls juniper-ml#729 open: "gate — open juniper-ml#729 `PackagesInputRehearsalTest`". juniper-ml#729 merged on 2026-07-27. Make that part read "gate — juniper-ml#729\'s `PackagesInputRehearsalTest`" and keep the start of the line. Change nothing else.',
    },
    {
        "title": "Record juniper-ml#768's merge in the operator runbook's refusal-reason pointer",
        "file": RUNBOOK,
        "line": 519,
        "find": "open docs PR juniper-ml#768 (coverage #749) when merged.",
        "put": "docs PR juniper-ml#768 (coverage #749), merged 2026-07-27.",
        "gone": ["open docs PR juniper-ml#768"],
        "bad": ["`bump=none` / unreadable version): open docs PR juniper-ml#768 (coverage #749), merged 2026-07-27."],  # attempts 889 and 910
        "say": 'the pointer to the full refusal-reason catalog ends "open docs PR juniper-ml#768 (coverage #749) when merged.". juniper-ml#768 merged on 2026-07-27. Make that end read "docs PR juniper-ml#768 (coverage #749), merged 2026-07-27." and keep the start of the line. Change nothing else.',
    },
]


def base_file(rel: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{BASE}:{rel}"], capture_output=True, text=True, check=True).stdout


def one_line_test(n: int) -> str:
    return f'git diff --no-ext-diff --no-color -U0 HEAD -- "$F" > "$TMPDIR/one-line.diff" && [ "$(grep -c \'^@@\' "$TMPDIR/one-line.diff")" = 1 ] && grep -q \'^@@ -{n} +{n} @@\' "$TMPDIR/one-line.diff"'


def build() -> tuple[list[dict], dict, list[tuple[str, int, str, str, list[str]]]]:
    tasks, refs, lines = [], {}, []
    for k, spec in enumerate(SPECS, 1):
        rel, n = spec["file"], spec["line"]
        text = base_file(rel)
        old = text.splitlines()[n - 1]
        if old.count(spec["find"]) != 1 or text.count(spec["find"]) != 1:
            raise SystemExit(f"task {k}: the text to replace occurs {old.count(spec['find'])} time(s) in line {n} and {text.count(spec['find'])} in {rel}; it must occur once in each")
        if spec["put"] in text:
            raise SystemExit(f"task {k}: the new text is already in {rel}")
        new = old.replace(spec["find"], spec["put"])
        for text_gone in spec.get("gone", []):
            if text.count(text_gone) != 1 or text_gone not in old or text_gone in new:
                raise SystemExit(f"task {k}: {text_gone!r} must occur once in {rel}, in line {n}, and not in the reference line")
        gone = "".join(f" && ! grep -qF -- {shlex.quote(g)} \"$F\"" for g in spec.get("gone", []))
        description = f"In {rel}, {spec['say']}\n\nThe one line to change is line {n} of {rel}, which reads exactly:\n\n{old}\n\nCopy that whole line, without its line number, as your SEARCH. The check fails any change to another line of the file."
        check = (
            f"F={rel}; ! grep -qF -- {shlex.quote(spec['find'])} \"$F\"{gone} && grep -qF -- {shlex.quote(spec['put'])} \"$F\""
            f' && python3 util/ad-hoc/2026-09-05_markdown_structure_check.py "$F" && juniper-check-doc-links --exclude tmp --cross-repo skip "$F" && {one_line_test(n)}'
        )
        tasks.append({"title": spec["title"], "description": description, "files": [rel], "category": "line-edit", "check": check, "gates": {"timeout_seconds": 300}})
        refs[f"{OUT.name}#{k}"] = f"FILE: {rel}\n<<<<<<< SEARCH\n{old}\n=======\n{new}\n>>>>>>> REPLACE\n"
        lines.append((rel, n, old, new, spec.get("bad", [])))
    return tasks, refs, lines


def validate(cwd: Path, path: str, tasks: list[dict], lines: list[tuple[str, int, str, str, list[str]]]) -> int:
    tmp = cwd / "tmp"
    tmp.mkdir(exist_ok=True)
    env = {**os.environ, "PWD": str(cwd), "TMPDIR": str(tmp), "PATH": f"{path}:{os.environ['PATH']}", "GIT_CEILING_DIRECTORIES": str(cwd.parent)}
    wrong = 0
    for k, (task, (rel, n, old, new, bad)) in enumerate(zip(tasks, lines), 1):
        target = cwd / rel
        base = target.read_text(encoding="utf-8")
        got = []
        for want, change in (("fail", {}), ("pass", {n: new}), ("fail", {n: new, n + 1: None}), *(("fail", {n: line}) for line in bad)):
            rows = base.splitlines()
            for at, text in change.items():
                rows[at - 1] = rows[at - 1] + " x" if text is None else text
            target.write_text("\n".join(rows) + "\n", encoding="utf-8")
            done = subprocess.run(["sh", "-c", task["check"]], cwd=cwd, env=env, capture_output=True, text=True)
            got.append(("pass" if done.returncode == 0 else "fail") == want)
            if not got[-1]:
                print(f"  task {k}: wanted {want}, exit {done.returncode}: {(done.stdout + done.stderr).strip()[-300:]}")
        target.write_text(base, encoding="utf-8")
        wrong += not all(got)
        print(f"task {k} (line {n}): base fails {got[0]}, reference passes {got[1]}, a second changed line fails {got[2]}" + (f", {len(bad)} recorded bad line(s) fail {all(got[3:])}" if bad else ""))
    return 1 if wrong else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--validate", help="a scratch checkout at BASE")
    ap.add_argument("--path", help="the directory holding juniper-check-doc-links")
    args = ap.parse_args()
    tasks, refs, lines = build()
    if args.validate:
        return validate(Path(args.validate).resolve(), args.path or "", tasks, lines)
    header = (
        "# The first batch of line-edit tasks the line check in code has not seen (plan §12.8, §9.20): each corrects one line\n"
        "# of notes/ that calls a pull request or issue open which GitHub shows merged or closed.\n"
        "#\n# GENERATED by util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_build.py; edit that script, not this file. Every task\n"
        f"# runs from base {BASE}. notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md\n"
        "# §9.21 describes it. Task 14's check was tightened on 2026-12-30 (§9.22): it also requires the stale \"open\" gone.\n"
    )
    OUT.write_text(header + yaml.safe_dump({"tasks": tasks}, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    REFS_OUT.write_text(
        '# The lead\'s reference answers for the unseen-units batch, keyed "<decomposition>#<task number>".\n# GENERATED by util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_build.py.\n'
        + yaml.safe_dump(refs, sort_keys=False, allow_unicode=True, width=120, default_style="|"),
        encoding="utf-8",
    )
    print(f"{len(tasks)} tasks and references written; lines: {[(Path(rel).name[:40], n) for rel, n, *_ in lines]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
