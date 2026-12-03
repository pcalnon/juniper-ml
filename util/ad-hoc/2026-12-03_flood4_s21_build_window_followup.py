#!/usr/bin/env python3
"""
Build the follow-up to juniper-ml#2733 (ruling 52's window refusal): its code lens's corrections, over main.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 21)
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- builder for the corrections W2-W7 of tmp/flood4/session20/val/small/ that #2733 merged without
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_flood4_s20_build_small_prs.py (built #2733; its window strings are left as they shipped);
         util/ad-hoc/2026-11-30_flood4_s19_ml_pr_checks.py (checks what this writes)

Why
---
Session 20's lens found #2733 "SHIP-WITH-FIXES": one blocker (W1, a conflict with main) and nine smaller corrections.
The Overtoad resolved the conflict and merged #2733 on 2026-12-01 (``c300ebf4``) before the corrections were applied,
so main carries the refusal with the texts as first built. This applies the corrections to main's merged copies, as
exact once-only replacements (each must occur exactly once, or nothing is written):

* W2  ``docs/REFERENCE.md``'s Duplicate window paragraph says the refusal is unreleased: PyPI's juniper-service-core
      0.7.2 accepts a window of 1 or 2 silently, and every other unreleased service-core behavior in the body says so.
* W3  the anomaly section's gate line names ``test_anomaly_detector_window_refusal.py``.
* W4  a ninth case pins that a negative window is still accepted and never flags, which five texts state and no test
      pinned (two guard mutants that also refuse negatives survived all 109 detector tests); the counts follow.
* W5  "all equal" becomes "all equal to six decimals" (the check compares ``f"{s:.6f}"`` strings).
* W6  "every result the worker has sent" becomes "every result recorded for the worker": the coordinator records only
      results with a score, and ``clear_worker`` drops the row; and a window of 3 or more keeps the LAST that many.
* W7  "no caller is affected" becomes "no consumer": juniper-ml's own retained probe builds a window of 2.

``docs/REFERENCE.md`` takes the next patch version and a Version History row; the merged 0.6.93 row stays as history.
The two CHANGELOG entries are under ``[Unreleased]``, so they are corrected in place.

What it does
------------
Exports main's copies of the six files at ``--base-sha`` (``git show``) into ``--work``/base, writes the corrected files
to ``--work``/final, and prints the version stamped and a unified diff per file.

Usage
-----
    python3 util/ad-hoc/2026-12-03_flood4_s21_build_window_followup.py --base-sha SHA --work DIR [--date YYYY-MM-DD]
"""

from __future__ import annotations

import argparse
import datetime
import difflib
import re
import subprocess  # nosec B404 - runs git show with fixed argument lists
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REC = "`notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`"
REF = "docs/REFERENCE.md"
SC_CHANGELOG = "juniper-service-core/CHANGELOG.md"
CHANGELOG = "CHANGELOG.md"
SECURITY = "juniper-service-core/juniper_service_core/workers/security.py"
TEST = "juniper-service-core/tests/test_anomaly_detector_window_refusal.py"
FILES = (REF, SC_CHANGELOG, CHANGELOG, SECURITY, TEST)


def git_show(rev: str, path: str) -> str:
    proc = subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{path}"], capture_output=True, text=True, check=False)  # nosec B603 B607
    if proc.returncode != 0:
        raise SystemExit(f"git show {rev}:{path}: {proc.stderr.strip()}")
    return proc.stdout


def replace_once(text: str, old: str, new: str, where: str) -> str:
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"{where}: anchor occurs {n} times: {old[:90]!r}")
    return text.replace(old, new, 1)


def bump_reference(text: str, date: str) -> tuple[str, str, str]:
    m = re.search(r"\*\*Version:\*\* (\d+)\.(\d+)\.(\d+)\n\*\*Status:\*\* Active\n\*\*Last Updated:\*\* (\d{4}-\d{2}-\d{2})", text)
    if not m:
        raise SystemExit("REFERENCE.md header stamps not found")
    old = f"{m.group(1)}.{m.group(2)}.{m.group(3)}"
    new = f"{m.group(1)}.{m.group(2)}.{int(m.group(3)) + 1}"
    old_date = m.group(4)
    text = replace_once(text, f"**Version:** {old}\n**Status:** Active\n**Last Updated:** {old_date}", f"**Version:** {new}\n**Status:** Active\n**Last Updated:** {date}", REF + " header")
    text = replace_once(text, f"**Last Updated:** {old_date}\n**Version:** {old}\n**Maintainer:**", f"**Last Updated:** {date}\n**Version:** {new}\n**Maintainer:**", REF + " footer")
    return text, old, new


def reflow(text: str, first: str, last: str, where: str, width: int = 120) -> str:
    """Refill the block of lines from the one starting with ``first`` to the one ending with ``last`` at ``width``.

    A correction that lengthens a line leaves it past the wrap its neighbors keep, so the paragraph it sits in is
    refilled, keeping the first line's indent. Both markers must match exactly one line.
    """
    lines = text.split("\n")
    starts = [i for i, line in enumerate(lines) if line.startswith(first)]
    ends = [i for i, line in enumerate(lines) if line.endswith(last)]
    if len(starts) != 1 or len(ends) != 1 or ends[0] < starts[0]:
        raise SystemExit(f"{where}: reflow markers matched {len(starts)} start and {len(ends)} end line(s)")
    block = lines[starts[0] : ends[0] + 1]
    indent = block[0][: len(block[0]) - len(block[0].lstrip(" "))]
    words = " ".join(line.strip() for line in block)
    filled = textwrap.wrap(words, width=width, initial_indent=indent, subsequent_indent=indent, break_long_words=False, break_on_hyphens=False)
    return "\n".join(lines[: starts[0]] + filled + lines[ends[0] + 1 :])


def add_history_row(text: str, old: str, new: str, date: str, body: str) -> str:
    lines = text.split("\n")
    idx = [i for i, line in enumerate(lines) if line.startswith(f"| {old} ") and line.count("|") >= 4]
    if len(idx) != 1:
        raise SystemExit(f"Version History row {old} found {len(idx)} times")
    lines.insert(idx[0] + 1, f"| {new}  | {date} | {body} |")
    return "\n".join(lines)


def build(base: dict[str, str], date: str) -> tuple[dict[str, str], str]:
    out = {}
    ref, old, new = bump_reference(base[REF], date)
    ref = replace_once(
        ref,
        "so such a window could never flag (accepted silently before; ruling 52 in section 8 of " + REC + ").",
        "so such a window could never flag (fixed on `main`, unreleased; first in the next juniper-service-core release, 0.8.0; 0.7.2 and earlier accept it silently; ruling 52 in section 8 of " + REC + ").",
        REF + " W2",
    )
    ref = replace_once(
        ref,
        "`test_submit_result_anomaly_accepts.py` (the missing-duration and zero-score submit paths).",
        "`test_submit_result_anomaly_accepts.py` (the missing-duration and zero-score submit paths); `test_anomaly_detector_window_refusal.py` (a window of 1 or 2 is refused; built past the refusal, it never flags; a negative window stays accepted and never flags).",
        REF + " W3",
    )
    ref = add_history_row(
        ref,
        old,
        new,
        date,
        "Corrections to the refusal of a `duplicate_window` of 1 or 2 (0.6.93), from the code lens of ruling 52 in section 8 of "
        + REC
        + ": the Duplicate window paragraph of § Worker Result Anomaly Detector says the refusal is unreleased (fixed on `main`; first in the next juniper-service-core release, 0.8.0; 0.7.2 and earlier accept such a window silently), and the section's gate line names `test_anomaly_detector_window_refusal.py`.",
    )
    out[REF] = ref

    sc = base[SC_CHANGELOG]
    sc = replace_once(sc, "holds three or more scores, all equal, and the history is\n  trimmed", "holds three or more scores, all equal to six decimals, and the\n  history is trimmed", SC_CHANGELOG + " W5")
    sc = replace_once(sc, "so no caller\n  is affected.", "so no consumer\n  is affected.", SC_CHANGELOG + " W7")
    sc = replace_once(
        sc,
        "(8 cases). Against the previous `security.py` the two\n    refusal cases fail; the other six pass: four controls (windows 0, 3 and 10, and the default), and two that pin why\n    the refusal exists (built past the guard, a window of 1 or 2 never flags).",
        "(9 cases). Against the previous `security.py` the two\n    refusal cases fail; the other seven pass: five controls (windows 0, 3 and 10, the default, and a negative window,\n    which stays accepted and never flags), and two that pin why the refusal exists (built past the guard, a window of 1\n    or 2 never flags).",
        SC_CHANGELOG + " W4",
    )
    sc = reflow(sc, "  duplicate-score check fires only when the worker's history", "is affected.", SC_CHANGELOG + " reflow")
    out[SC_CHANGELOG] = sc

    ch = base[CHANGELOG]
    ch = replace_once(ch, "`juniper-service-core/tests/test_anomaly_detector_window_refusal.py` (8 cases, 2 failing without this change).", "`juniper-service-core/tests/test_anomaly_detector_window_refusal.py` (9 cases, 2 failing without this change).", CHANGELOG + " W4")
    out[CHANGELOG] = ch

    out[SECURITY] = replace_once(
        base[SECURITY],
        "A window of 0 keeps every result the worker\n    has sent, and one of 3 or more keeps that many.",
        "A window of 0 keeps every result recorded for the\n    worker, and one of 3 or more keeps the last that many.",
        SECURITY + " W6",
    )

    t = base[TEST]
    t = replace_once(t, "and they are all\nequal, and the history is trimmed", "and they are all\nequal to six decimals, and the history is trimmed", TEST + " W5")
    t = replace_once(t, "every result the worker has sent is compared", "every result recorded for the worker is compared", TEST + " W6")
    t = replace_once(
        t,
        "behave as before. Against the previous ``security.py`` the two refusal cases fail and the other six pass: the controls,\nand the two cases of ``test_before_the_refusal_such_a_window_never_flagged``, which pin why the refusal exists.",
        "behave as before, and so does a negative window, which the ruling does not cover. Against the previous ``security.py``\nthe two refusal cases fail and the other seven pass: the controls, and the two cases of\n``test_before_the_refusal_such_a_window_never_flagged``, which pin why the refusal exists.",
        TEST + " W4 docstring",
    )
    t = replace_once(
        t,
        "def test_control_the_default_window_is_accepted() -> None:\n    assert _flags_after_three_identical(AnomalyDetector())\n",
        "def test_control_the_default_window_is_accepted() -> None:\n    assert _flags_after_three_identical(AnomalyDetector())\n\n\n"
        "def test_control_a_negative_window_is_still_accepted_and_never_flags() -> None:\n"
        '    """Outside the ruling, unchanged: a negative window is accepted, and the trim empties the history after every result."""\n'
        "    detector = AnomalyDetector(duplicate_window=-1)\n"
        "    assert not _flags_after_three_identical(detector)\n"
        '    assert detector.get_worker_stats("w1")["total_results"] == 0\n',
        TEST + " W4 case",
    )
    t = reflow(t, 'or 2"): the duplicate-score check fires', "which pin why the refusal exists.", TEST + " reflow")
    out[TEST] = t
    return out, new


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--base-sha", required=True)
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("--date", default=datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d"))
    args = ap.parse_args()
    base = {rel: git_show(args.base_sha, rel) for rel in FILES}
    out, version = build(base, args.date)
    for rel, text in base.items():
        dest = args.work / "base" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
    (args.work / "base" / "BASE_SHA").write_text(args.base_sha + "\n", encoding="utf-8")
    for rel, text in out.items():
        dest = args.work / "final" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
    print(f"window follow-up: {REF} -> {version} ({args.date}); wrote " + ", ".join(sorted(out)))
    for rel in FILES:
        sys.stdout.writelines(difflib.unified_diff(base[rel].splitlines(keepends=True), out[rel].splitlines(keepends=True), "base/" + rel, "final/" + rel, n=0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
