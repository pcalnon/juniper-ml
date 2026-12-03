#!/usr/bin/env python3
"""
Build the files of ruling 52's two small juniper-ml pull requests over whatever main is at landing time.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 20)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- builder for "Refuse window 1 or 2" and "Add the suite to macOS" (ruling 52 in section 8 of
        notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_flood4_s19_build_small_prs.py (session 19's version; this one corrects it, below);
         util/ad-hoc/2026-11-30_flood4_s19_fetch_at_sha.py (fetches the base copies this reads);
         util/ad-hoc/2026-11-30_flood4_s19_ml_pr_checks.py (checks what this writes)

Corrections to session 19's version (session 20, 2026-11-30)
------------------------------------------------------------
* ``macos``: ``ci.yml`` is no longer copied from ``--code``. Session 19's copy was built on main ``8e27da33`` and main's
  ``ci.yml`` has moved since, so copying it would revert other pull requests. The one-line edit is applied to main's own
  copy in ``--base`` instead, and ``--code`` holds only ``tests/test_ci_host_tooling_macos.py``.
* ``macos``: the CHANGELOG entry said the tests carrier added the suite "without asking" and that its manifest question
  went unanswered "until 2026-11-29". The manifest did ask; ruling 52 answered it on 2026-11-30.
* ``macos``: the second ``docs/REFERENCE.md`` mention cites the record in full, as the first does.
* ``macos``: the CHANGELOG entry said that with only one list changed "two of its tests fail". Measured on 2026-11-30:
  one fails when only ci.yml changes, two (one of them a subtest) when only ``SUITES`` does. It now says the gate fails.
* ``window``: the texts say what a negative window does (accepted; the trim empties the history after every result, so it
  never flags and ``total_results`` stays 0, measured 2026-11-30; the ruling covers 1 and 2 only), and
  the caller claim is the one ruling 50's census measured: no Juniper consumer imports ``juniper_service_core.workers``.

Why
---
Each of these pull requests edits ``CHANGELOG.md`` and ``docs/REFERENCE.md`` (its version, date and Version History),
as every juniper-ml pull request before and after it does, so they land one at a time and each is rebuilt over the main
it will land on. The edits are therefore kept here as exact, once-only replacements and insertions, and the version is
computed from the base rather than written down: the next patch of whatever ``docs/REFERENCE.md`` carries.

What it does
------------
``--pr`` is ``window`` or ``macos``. ``--base`` holds main's copies of the files the PR edits (``BASE_SHA`` beside them);
``--code`` holds the PR's code and test files, already built; ``--out`` receives the PR's final files (the code files
copied, the docs edited). ``--date`` is the UTC date stamped (default: today, UTC). Every replacement must match exactly
once, or the script stops before writing anything. Prints the version it stamped and the files it wrote.

Usage
-----
    python3 util/ad-hoc/2026-11-30_flood4_s20_build_small_prs.py --pr window --base DIR --code DIR --out DIR [--date YYYY-MM-DD]
"""

from __future__ import annotations

import argparse
import datetime
import re
import shutil
import sys
from pathlib import Path

REC = "`notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`"
REF = "docs/REFERENCE.md"


def bump_reference(text: str, date: str) -> tuple[str, str, str]:
    """Bump REFERENCE.md's header and footer stamps to the next patch; return (text, old, new)."""
    m = re.search(r"\*\*Version:\*\* (\d+)\.(\d+)\.(\d+)\n\*\*Status:\*\* Active\n\*\*Last Updated:\*\* (\d{4}-\d{2}-\d{2})", text)
    if not m:
        raise SystemExit("REFERENCE.md header stamps not found")
    old = f"{m.group(1)}.{m.group(2)}.{m.group(3)}"
    new = f"{m.group(1)}.{m.group(2)}.{int(m.group(3)) + 1}"
    old_date = m.group(4)
    pairs = [
        (f"**Version:** {old}\n**Status:** Active\n**Last Updated:** {old_date}", f"**Version:** {new}\n**Status:** Active\n**Last Updated:** {date}"),
        (f"**Last Updated:** {old_date}\n**Version:** {old}\n**Maintainer:**", f"**Last Updated:** {date}\n**Version:** {new}\n**Maintainer:**"),
    ]
    for a, b in pairs:
        if text.count(a) != 1:
            raise SystemExit(f"REFERENCE.md stamp occurs {text.count(a)} times: {a[:60]!r}")
        text = text.replace(a, b, 1)
    return text, old, new


def add_history_row(text: str, old: str, new: str, date: str, body: str) -> str:
    lines = text.split("\n")
    prefix = f"| {old}"
    idx = [i for i, line in enumerate(lines) if line.startswith(prefix + " ") and line.count("|") >= 4]
    if len(idx) != 1:
        raise SystemExit(f"Version History row {old} found {len(idx)} times")
    lines.insert(idx[0] + 1, f"| {new}  | {date} | {body} |")
    return "\n".join(lines)


def replace_once(text: str, old: str, new: str, where: str) -> str:
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"{where}: anchor occurs {n} times: {old[:80]!r}")
    return text.replace(old, new, 1)


def insert_before(text: str, anchor: str, block: str, where: str) -> str:
    return replace_once(text, anchor, block + anchor, where)


def build_window(base: Path, date: str) -> tuple[dict[str, str], str]:
    out = {}
    ref, old, new = bump_reference((base / REF).read_text(encoding="utf-8"), date)
    ref = replace_once(
        ref,
        "The flag can fire only with a window of 0 or of at least 3: with 1 or 2 the history never holds the three scores the flag needs, and with 0 it compares every result recorded for the worker.",
        "The constructor refuses a window of 1 or 2 with `ValueError`: the history could never hold the three scores the flag needs, so such a window could never flag (accepted silently before; ruling 52 in section 8 of " + REC + "). With 0 the flag compares every result recorded for the worker, and with 3 or more the last that many. A negative window is still accepted and never flags either: the trim empties the history after every result, so `total_results` stays 0 (the ruling covers 1 and 2 only).",
        REF,
    )
    ref = add_history_row(ref, old, new, date, "`AnomalyDetector` refuses a `duplicate_window` of 1 or 2 with `ValueError` (fixed on `main`, unreleased; first in the next juniper-service-core release, 0.8.0; ruling 52 in section 8 of " + REC + "): such a window could never flag duplicate scores. The duplicate-window paragraph of the anomaly section says so.")
    out[REF] = ref
    sc = (base / "juniper-service-core/CHANGELOG.md").read_text(encoding="utf-8")
    sc = insert_before(sc, "\n## [0.7.2] - 2026-11-08\n", "\n- **`AnomalyDetector` refuses a `duplicate_window` of 1 or 2** (ruling 52 in section 8 of\n  " + REC + ", \"Refuse window 1 or 2\"). The\n  duplicate-score check fires only when the worker's history holds three or more scores, all equal, and the history is\n  trimmed to the last `duplicate_window` records after each append, so a window of 1 or 2 could never flag; the\n  constructor accepted one silently. It now raises `ValueError` naming the window. A window of 0 (no trimming) and one\n  of 3 or more behave as before, and so does a negative window, which never flags either and which the ruling does not\n  cover. No Juniper consumer imports `juniper_service_core.workers` (juniper-cascor has its own detector), so no caller\n  is affected.\n  - **Tests**: `tests/test_anomaly_detector_window_refusal.py` (8 cases). Against the previous `security.py` the two\n    refusal cases fail; the other six pass: four controls (windows 0, 3 and 10, and the default), and two that pin why\n    the refusal exists (built past the guard, a window of 1 or 2 never flags).\n", "juniper-service-core/CHANGELOG.md")
    out["juniper-service-core/CHANGELOG.md"] = sc
    ch = (base / "CHANGELOG.md").read_text(encoding="utf-8")
    ch = insert_before(ch, "\n## [0.11.5] - 2026-11-13\n", "\n- **`juniper-service-core`: `AnomalyDetector` refuses a `duplicate_window` of 1 or 2** (ruling 52 in section 8 of\n  " + REC + ", \"Refuse window 1 or 2\"). Such a\n  window could never flag duplicate scores, since the check needs three scores in it; it was accepted silently. It now\n  raises `ValueError`; a window of 0 or of 3 or more behaves as before, and so does a negative one, which never flags\n  either and which the ruling does not cover. Pinned by\n  `juniper-service-core/tests/test_anomaly_detector_window_refusal.py` (8 cases, 2 failing without this change).\n  `docs/REFERENCE.md` (" + new + ") says so. Unreleased; first in the next juniper-service-core release, 0.8.0.\n", "CHANGELOG.md")
    out["CHANGELOG.md"] = ch
    return out, new


def build_macos(base: Path, date: str) -> tuple[dict[str, str], str]:
    out = {}
    ref, old, new = bump_reference((base / REF).read_text(encoding="utf-8"), date)
    ref = replace_once(
        ref,
        "The agent guard's 8 other suites made it 20 (the Overtoad's ruling of 2026-11-12): `util/claude_agent_guard.py` is the hook the macOS host runs, so every `tests/test_claude_agent_guard*.py` on disk must be in the list, and the gate compares the two.",
        "The agent guard's 8 other suites made it 20 (the Overtoad's ruling of 2026-11-12): `util/claude_agent_guard.py` is the hook the macOS host runs, so every `tests/test_claude_agent_guard*.py` on disk must be in the list, and the gate compares the two. G1's bounds suite, `tests/test_host_state_gate_boundaries.py`, made it 21 (ruling 52 in section 8 of " + REC + "): it pins `util/host_state_check.py`'s two exact bounds, and like the 8 it starts no shell.",
        REF,
    )
    ref = replace_once(
        ref,
        "The list holds every agent-guard suite (`tests/test_claude_agent_guard*.py`, 9 files) beside the turing suites, by the Overtoad's ruling of 2026-11-12; the 8 beside `tests/test_claude_agent_guard.py` start no shell, and run here because the guard is the hook the macOS host runs.",
        "The list holds every agent-guard suite (`tests/test_claude_agent_guard*.py`, 9 files) beside the turing suites, by the Overtoad's ruling of 2026-11-12; the 8 beside `tests/test_claude_agent_guard.py` start no shell, and run here because the guard is the hook the macOS host runs. G1's `tests/test_host_state_gate_boundaries.py` runs here too (ruling 52 in section 8 of " + REC + "), beside `tests/test_host_state_check.py`.",
        REF,
    )
    ref = add_history_row(ref, old, new, date, "ci.yml's `host-tooling-macos` job runs `tests/test_host_state_gate_boundaries.py` too (ruling 52 in section 8 of " + REC + "): 21 suites. The Test Suite Reference entry for `tests/test_ci_host_tooling_macos.py` and the CI/CD Pipeline Reference's job entry say so.")
    out[REF] = ref
    ci_rel = "." + "github/workflows/ci.yml"
    ci = (base / ci_rel).read_text(encoding="utf-8")
    out[ci_rel] = replace_once(ci, "\n        host_state_probe host_state_check\n", "\n        host_state_probe host_state_check host_state_gate_boundaries\n", ci_rel)
    ch = (base / "CHANGELOG.md").read_text(encoding="utf-8")
    unreleased, sep, released = ch.partition("\n## [0.11.5] - 2026-11-13\n")
    if not sep:
        raise SystemExit("CHANGELOG.md: the [0.11.5] heading was not found")
    # The entry ends [Unreleased]'s ### Added, where juniper-ml#2581 put ruling 24's: before [Unreleased]'s ### Changed.
    ch = insert_before(unreleased, "\n### Changed\n", "\n- **ci.yml's `host-tooling-macos` job runs `tests/test_host_state_gate_boundaries.py` too** (ruling 52 in section 8 of\n  " + REC + ", \"Add the suite to macOS\"). The\n  suite pins `util/host_state_check.py`'s two exact bounds (G-TOOLS kubectl at exactly `max_minor_skew`, G-NET at\n  exactly `min_mbps`), and that script's own suite already ran on macOS; this one ran only in the Linux regression step.\n  The flood-4 tests carrier that landed it (juniper-ml#2517, carrying draft #2459) asked in its manifest whether a\n  follow-up should add it here (`open_questions[4]` of\n  `reports/2026-11-08_flood4-disposition/manifest_juniper-ml_tests.json`), and no ruling answered until this one.\n  `tests/test_ci_host_tooling_macos.py`'s `SUITES` gains it, so the gate still compares the two lists: with only one of\n  them changed, it fails. `docs/REFERENCE.md` (" + new + ") says so.\n", "CHANGELOG.md")
    out["CHANGELOG.md"] = ch + sep + released
    return out, new


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--pr", required=True, choices=("window", "macos"))
    ap.add_argument("--base", required=True, type=Path)
    ap.add_argument("--code", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--date", default=datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d"))
    args = ap.parse_args()
    docs, version = (build_window if args.pr == "window" else build_macos)(args.base, args.date)
    clash = sorted(str(p.relative_to(args.code)) for p in args.code.rglob("*") if p.is_file() and str(p.relative_to(args.code)) in docs)
    if clash:
        raise SystemExit(f"--code carries {clash}, which this script builds from --base; remove them from --code")
    if args.out.exists():
        shutil.rmtree(args.out)
    for rel, text in docs.items():
        dest = args.out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
    for src in sorted(p for p in args.code.rglob("*") if p.is_file()):
        rel = src.relative_to(args.code)
        dest = args.out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    print(f"{args.pr}: docs/REFERENCE.md -> {version} ({args.date}); wrote " + ", ".join(sorted(str(p.relative_to(args.out)) for p in args.out.rglob("*") if p.is_file())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
