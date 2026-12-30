#!/usr/bin/env python3
"""Write the second batch of line-edit tasks the line check has not seen: handoffs named by a path they no longer have.

Project:     juniper-ml
Sub-Project: orchestrator (phase O8e, unseen units)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-30
Status:      ad-hoc -- evidence for notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.23
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_build.py (its check validation and one-line test are reused);
             conf/orchestrator/decompositions/2026-12-30_unseen-units-batch2.yaml (written here)

The Overtoad, 2026-12-30: "let's run a larger batch first, and then start to gradually ramp up the edit shape
difficulty". The first batch's source, lines that call a merged pull request open, is nearly used up (plan §9.22).
This batch has another: the handoffs of August and September 2026 moved from
prompts/thread-handoff_automated-prompts/ into its monthly directories (HANDOFF_2026-08/, HANDOFF_2026-09/), and
lines of notes/ still name them, in backticks, by the old path. Each such line has one verifiable correction: the
old path is not a file at BASE, and the same file name is one under its month's directory.

A line becomes a task when it holds exactly one such stale path, once, and is at most MAX_LINE characters long (the
longer ones are kept for the harder batches). Two shapes:

  path   the line names the handoff in backticks only
  label  the line is a Markdown link whose target already has the new path; only the text in backticks is stale

Each task has the tightened line-edit form (plan §9.12): its description names its one line and quotes it. Its check
tests that the line no longer holds the old path and holds the new one, then compares the whole line with the lead's
reference line, so a stale word left beside the wanted text fails the gate (§9.22), then tests the file's Markdown
structure and links and that the diff against HEAD is one hunk replacing exactly that line. The whole-line test
compares SHA-256 digests: a context pack shows the model its task's check (context_pack.build), and a check that
quoted the reference line would hand the model its answer. The two path tests tell it only what the description does.

  (no option)      write the decomposition, the references and the candidate list from the files at BASE
  --validate DIR   in DIR, a scratch checkout at BASE, run every check four times, as the first batch's build does:
                   on the base (want fail), with the reference line (want pass), with the reference line plus a
                   change to the next line (want fail), and with the reference line plus one stray word (want fail).
                   Give --path the directory holding juniper-check-doc-links.

Usage: python3 util/ad-hoc/2026-12-30_orch_o8_unseen_batch2_build.py [--validate DIR --path BIN]
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import re
import shlex
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BASE = "578f884d"
OUT = ROOT / "conf" / "orchestrator" / "decompositions" / "2026-12-30_unseen-units-batch2.yaml"
REFS_OUT = ROOT / "util" / "ad-hoc" / "2026-12-30_orch_o8_unseen_batch2_references.yaml"
LIST_OUT = ROOT / "reports" / "orchestrator-o8-unseen-batch2-2026-12-30" / "candidates.tsv"
HANDOFFS = "prompts/thread-handoff_automated-prompts/"
STALE = re.compile(r"`(" + re.escape(HANDOFFS) + r"(HANDOFF_(\d{4}-\d{2})-\d{2}_[^`/]+\.md))`")
# The search reads tracked files of notes/ at BASE; the gitignored tmp/ is out of scope by construction, and the
# pathspec excludes it and the directories the doc-link check leaves out.
PATHS = ["notes/*.md", ":!tmp", ":!notes/releases", ":!notes/history", ":!notes/legacy", ":!notes/pull_requests", ":!notes/templates"]
MAX_LINE = 600

_spec = importlib.util.spec_from_file_location("batch1_build", ROOT / "util" / "ad-hoc" / "2026-12-29_orch_o8_unseen_batch1_build.py")
batch1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(batch1)


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout


def candidates() -> tuple[list[dict], list[dict]]:
    """(tasks' lines, lines left out with the reason), each {file, line, old, new, text, shape}, in file and line order."""
    tracked = set(git("ls-tree", "-r", "--name-only", BASE).splitlines())
    kept, left = [], []
    for hit in git("grep", "-n", "-I", "-F", "`" + HANDOFFS + "HANDOFF_", BASE, "--", *PATHS).splitlines():
        _, rel, n, text = hit.split(":", 3)
        stale = [(m[1], f"{HANDOFFS}HANDOFF_{m[3]}/{m[2]}") for m in STALE.finditer(text) if m[1] not in tracked]
        if not stale:
            continue
        row = {"file": rel, "line": int(n), "old": stale[0][0], "new": stale[0][1], "text": text, "shape": "label" if f"]({'../' + stale[0][1]})" in text else "path"}
        if len(stale) != 1 or text.count("`" + stale[0][0] + "`") != 1:
            left.append({**row, "why": f"{len(stale)} stale paths on the line"})
        elif stale[0][1] not in tracked:
            left.append({**row, "why": "no file of that name in its month's directory"})
        elif len(text) > MAX_LINE:
            left.append({**row, "why": f"{len(text)} characters, over {MAX_LINE}"})
        else:
            kept.append(row)
    return sorted(kept, key=lambda r: (r["file"], r["line"])), left


def build() -> tuple[list[dict], dict, list[tuple[str, int, str, str, list[str]]], list[dict], list[dict]]:
    kept, left = candidates()
    tasks, refs, lines = [], {}, []
    for k, row in enumerate(kept, 1):
        rel, n, old = row["file"], row["line"], row["text"]
        new = old.replace("`" + row["old"] + "`", "`" + row["new"] + "`")
        phrase = Path(rel).stem.split("_", 3)[-1]
        target = " The link's target on that line already has the new path; only the text in backticks is stale." if row["shape"] == "label" else ""
        say = f"line {n} names a handoff by a path it no longer has: `{row['old']}`. No file has that path now. The handoff moved into its month's directory and is `{row['new']}`.{target} Make the line name the handoff by its present path, and change nothing else."
        description = f"In {rel}, {say}\n\nThe one line to change is line {n} of {rel}, which reads exactly:\n\n{old}\n\nCopy that whole line, without its line number, as your SEARCH. The check fails any change to another line of the file."
        digest = hashlib.sha256((new + "\n").encode()).hexdigest()
        check = (
            f'F={rel}; L="$(sed -n {n}p "$F")"; ! printf \'%s\\n\' "$L" | grep -qF -- {shlex.quote("`" + row["old"] + "`")} && printf \'%s\\n\' "$L" | grep -qF -- {shlex.quote("`" + row["new"] + "`")}'
            f' && [ "$(printf \'%s\\n\' "$L" | sha256sum | cut -d\' \' -f1)" = {digest} ]'
            f' && python3 util/ad-hoc/2026-09-05_markdown_structure_check.py "$F" && juniper-check-doc-links --exclude tmp --cross-repo skip "$F" && {batch1.one_line_test(n)}'
        )
        tasks.append({"title": f"Name the moved handoff by its present path on line {n} of {phrase}", "description": description, "files": [rel], "category": "line-edit", "check": check, "gates": {"timeout_seconds": 300}})
        refs[f"{OUT.name}#{k}"] = f"FILE: {rel}\n<<<<<<< SEARCH\n{old}\n=======\n{new}\n>>>>>>> REPLACE\n"
        lines.append((rel, n, old, new, [new + " x"]))
    return tasks, refs, lines, kept, left


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--validate", help="a scratch checkout at BASE")
    ap.add_argument("--path", help="the directory holding juniper-check-doc-links")
    args = ap.parse_args()
    tasks, refs, lines, kept, left = build()
    if args.validate:
        return batch1.validate(Path(args.validate).resolve(), args.path or "", tasks, lines)
    header = (
        "# The second batch of line-edit tasks the line check in code has not seen (plan §12.8, §9.22): each corrects one line\n"
        "# of notes/ that names a handoff by the path it had before the handoffs moved into monthly directories.\n"
        "#\n# GENERATED by util/ad-hoc/2026-12-30_orch_o8_unseen_batch2_build.py; edit that script, not this file. Every task\n"
        f"# runs from base {BASE}. notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md\n"
        "# §9.23 describes it.\n"
    )
    OUT.write_text(header + yaml.safe_dump({"tasks": tasks}, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    REFS_OUT.write_text(
        '# The lead\'s reference answers for the second unseen-units batch, keyed "<decomposition>#<task number>".\n# GENERATED by util/ad-hoc/2026-12-30_orch_o8_unseen_batch2_build.py.\n'
        + yaml.safe_dump(refs, sort_keys=False, allow_unicode=True, width=120, default_style="|"),
        encoding="utf-8",
    )
    LIST_OUT.parent.mkdir(parents=True, exist_ok=True)
    rows = [f"{k}\t{r['shape']}\t{r['file']}\t{r['line']}\t{len(r['text'])}\t{r['old']}\t{r['new']}\t" for k, r in enumerate(kept, 1)]
    rows += [f"-\t{r['shape']}\t{r['file']}\t{r['line']}\t{len(r['text'])}\t{r['old']}\t{r['new']}\t{r['why']}" for r in left]
    LIST_OUT.write_text("task\tshape\tfile\tline\tline_chars\told\tnew\tleft_out\n" + "\n".join(rows) + "\n", encoding="utf-8")
    shapes = {s: sum(r["shape"] == s for r in kept) for s in ("path", "label")}
    print(f"{len(tasks)} tasks and references written ({shapes}); {len(left)} line(s) left out: {[(Path(r['file']).name[19:50], r['line'], r['why']) for r in left]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
