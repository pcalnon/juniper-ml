#!/usr/bin/env python3
"""
Shorten nine of MEMORY.md's longest index lines, after preserving each one VERBATIM in its own topic file.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- item 5 of prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_run-tests-rollout-cascor-client-and-worker-landed-engine-0-10-1-next.md
        ("compact MEMORY.md: 23.3 KB against its 20 KB target")
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-09-11_memory_index_preserve.py (the verbatim-preservation rule this follows);
         util/ad-hoc/2026-09-12_memory_index_linkset.py (the link-SET gate to run before and after);
         memory feedback_memory_index_target_is_20kb.md (retire entries or move hook detail; never strip a hazard)

What it does
------------
For each entry in REWRITES (keyed by the line's FIRST link target, its primary topic file):

1. finds the one index line whose first ``](file.md)`` target is that file (refuses zero or several);
2. refuses unless every link target of the old line is in the new line (the per-line link set is kept);
3. appends the old line verbatim to the topic file under ``## Index digest (moved from MEMORY.md, 2026-11-29)``,
   unless the topic file already holds it;
4. replaces the line in MEMORY.md.

The new lines keep every hazard the old ones named (NEVER / NO / REFUSED / traps); what moves out is status
narrative and lists the topic files hold. MEMORY.md is re-read just before it is written, and the write is refused if
it changed since this run read it (several sessions edit it concurrently). Dry run by default; ``--apply`` writes.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

MEM = Path.home() / ".claude" / "projects" / "-home-pcalnon-Development-python-Juniper-juniper-ml" / "memory"
INDEX = MEM / "MEMORY.md"
HEADING = "## Index digest (moved from MEMORY.md, 2026-11-29)"
LINK = re.compile(r"\]\(([^)\s]+\.md)\)")

REWRITES: dict[str, str] = {
    "project_canopy_e2e_validation_arc_2026-08-08.md": (
        "- [Canopy E2E arc](project_canopy_e2e_validation_arc_2026-08-08.md) — Phase 16 = LOCAL branch "
        "docs/canopy-e2e-phase16, its freezes live ONLY there; NEVER PR a round handoff to main; owner: update the doc "
        "BEFORE a round; the 4 legs GUARDED: check vs `ss` before any reaper run; an owner ruling can sit in ANOTHER "
        "session's AskUserQuestion: grep those before calling a question open; turing = Phase 17: announce phase/item "
        "numbers across hosts; status + every other arc trap: the topic file's 11-29 index digest; "
        "[a `running=` guard is released by EVICTED requests too](reference_running_guard_released_by_evicted_completion.md) "
        "— mid-flight re-enable CASCADES; dash priority INERT (FIFO); "
        "[Dash layout census proves store instances](reference_dash_layout_census_proves_store_instances.md); "
        "[Canopy browser driving: force-click](reference_canopy_browser_driving_force_click.md); "
        "[localStorage UI state is shared across pages](reference_localstorage_ui_state_is_shared_across_pages.md) — one "
        "browser CONTEXT per page; [dash-renderer 12-slot starvation](reference_dash_renderer_12_slot_starvation.md)"
    ),
    "project_backup_arc_hub.md": (
        "- [Backup arc HUB](project_backup_arc_hub.md) — **step A + redeploy NOT run (NO restart); D-14 stands, host "
        "UMask 0017 INTERIM: NEVER propose group-writable; a past-time UI save queues a run; `plan` assumes ALL-FULL "
        "filesets: use the replay; 11-26 status: the hub's 11-29 index digest; "
        "[python3 3.15 switch REVERTED](project_host_python3_switched_to_315_2026-11-14.md)**; "
        '[false "Backup FAILED" alerts = a TEST running the real notify-send](reference_test_fixture_with_usr_bin_on_path_reaches_the_real_tool.md) '
        "(ml#2559); [lpr's spool copy survives shred](reference_lpr_spool_copy_survives_shred.md); the hub also holds the "
        "/run NOEXEC, AC-14, .path-unit, `SETTINGS_ENCRYPTION_KEY`, Duplicati 2.4 and session-limit traps"
    ),
    "reference_verification_discipline_hub.md": (
        "- [Verification discipline HUB](reference_verification_discipline_hub.md) — 35 one-liners on how a check passes "
        "while the thing is wrong (a 100% mutation score binds tests to code, NOT code to intent); read it before writing "
        'any "verified"; [host `grep` is ugrep honouring .gitignore](reference_host_grep_is_ugrep_honouring_ignore_files.md) '
        "— a recursive grep SKIPS tmp/: `command grep`"
    ),
    "reference_ci_merge_mechanics_hub.md": (
        "- [CI/merge mechanics HUB](reference_ci_merge_mechanics_hub.md) — safe_merge.py (exit 0 ≠ merged: read the "
        "`MERGED` line; run it `python3 -u`; 3 BEHIND cycles → REFUSED: re-cut on main), merge queues UNAVAILABLE, "
        "`strict:true` + armed net on a BEHIND PR waits forever, gh 2.46 `pr edit` broken, sweeper/dependabot/rate-limit traps"
    ),
    "reference_codeql_unused_global_cascor.md": (
        "- [Unresolved CodeQL threads block merges](reference_codeql_unused_global_cascor.md) — PREDICT them first: "
        "`util/ad-hoc/2026-10-05_codeql_python_prescreen.py` (blind to taint); a PR's analysis sees only its DIFF "
        "(ml#2654); [implicit string concat in a LIST](reference_implicit_string_concat_in_list_blocks_merge.md) — "
        "restructure, never suppress"
    ),
    "reference_ci_parity_gitleaks_local_scan.md": (
        "- [CI-parity gitleaks scan, locally](reference_ci_parity_gitleaks_local_scan.md) — pre-commit's cached binary IS "
        "v8.24.3; main's .gitleaks.toml; prove non-vacuous; the pre-commit hook scans STAGED only (`gitleaks dir` for new "
        "files); [gitleaks-action scans a PR's OLDEST 30 commits only](reference_gitleaks_action_pr_scan_oldest_30.md)"
    ),
    "reference_sentry_sdk_3_is_a_redesign.md": (
        "- [sentry-sdk 3.0.0 is a REDESIGN](reference_sentry_sdk_3_is_a_redesign.md) — removed init options raise "
        "TypeError, EventScrubber DELETED, defaults collect everything (ml#2647); "
        "[a release can redden consumer CI that installs NEWEST](reference_library_release_breaks_consumer_ci_that_installs_newest.md) "
        "— test consumers vs the TestPyPI wheel BEFORE the gate (canopy#847)"
    ),
    "project_kaggle_mcp_venv_fix_2026-06-02.md": (
        "- [Kaggle MCP](project_kaggle_mcp_venv_fix_2026-06-02.md) — hosted `https://www.kaggle.com/mcp` + bearer "
        "`${KAGGLE_API_TOKEN:-}` (juniper-ml + Flocker; repointed 11-24)"
    ),
    "project_run_tests_rollout_2026-11-24.md": (
        "- [run_tests rollout](project_run_tests_rollout_2026-11-24.md) — 5 on 0.10.0; engine 0.10.1 + the 0.11.0 design "
        "next; propose.py skips ml's own pins; py3.11 unittest exits 0 on empty -k; Write refuses PRIMARY tmp/"
    ),
}


def first_target(line: str) -> str | None:
    match = LINK.search(line)
    return match.group(1) if match and line.startswith("- ") else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--apply", action="store_true", help="write the appends and the index (default: dry run)")
    args = parser.parse_args()
    original = INDEX.read_text(encoding="utf-8")
    digest = hashlib.sha256(original.encode("utf-8")).hexdigest()
    lines = original.split("\n")
    appends: dict[Path, str] = {}
    for target, new in REWRITES.items():
        hits = [i for i, line in enumerate(lines) if first_target(line) == target]
        if len(hits) != 1:
            raise SystemExit(f"REFUSED: {len(hits)} index lines have {target} as their first link")
        old = lines[hits[0]]
        lost = set(LINK.findall(old)) - set(LINK.findall(new))
        if lost:
            raise SystemExit(f"REFUSED: the new line for {target} drops links {sorted(lost)}")
        topic = MEM / target
        if not topic.is_file():
            raise SystemExit(f"REFUSED: no topic file {topic}")
        if old not in topic.read_text(encoding="utf-8"):
            appends[topic] = f"\n\n{HEADING}\n\nThe index line, verbatim, before it was shortened:\n\n{old}\n"
        print(f"{target}: line {hits[0] + 1}, {len(old.encode())} -> {len(new.encode())} bytes" + ("" if topic in appends else " (already preserved)"))
        lines[hits[0]] = new
    updated = "\n".join(lines)
    print(f"MEMORY.md: {len(original.encode())} -> {len(updated.encode())} bytes, {len(original)} -> {len(updated)} characters")
    if not args.apply:
        print("(dry run -- pass --apply to write)")
        return 0
    for topic, text in appends.items():
        with topic.open("a", encoding="utf-8") as fh:
            fh.write(text)
    if hashlib.sha256(INDEX.read_text(encoding="utf-8").encode("utf-8")).hexdigest() != digest:
        raise SystemExit("REFUSED: MEMORY.md changed while this ran; the topic-file appends are written, re-run to rewrite the index")
    INDEX.write_text(updated, encoding="utf-8")
    print(f"written: {len(appends)} topic file(s) appended, MEMORY.md rewritten")
    return 0


if __name__ == "__main__":
    sys.exit(main())
