#!/usr/bin/env python3
"""Write phase O5's second shadow round: round 1's shadowable tasks and new ones, categorized by the shape of the edit.

Project:     juniper-ml
Sub-Project: orchestrator (phase O5, shadow round 2)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-23
Status:      ad-hoc -- evidence for notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.7
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record

The Overtoad ruled no-go on all four (model, category) pairs of round 1 and asked for a second round with categories
drawn by edit shape (2026-12-23). Round 1's categories (docs, test-tooling) each mixed shapes a local model handled
very differently: 10 of 10 on dict entries, 0 of 10 on call insertions, and every two-line SEARCH failing. This writes
conf/orchestrator/decompositions/2026-12-23_o5-shadow-round2.yaml with four shape categories:

  dict-entry     add one entry to a mapping literal, after its last entry
  call-insert    add one call after the last of a run of like calls
  line-edit      replace a phrase inside one line
  wrapped-edit   replace a sentence that a line wrap splits across two lines

Round 1's tasks are copied from their decompositions with only the category changed, except three whose checks
admitted rework (§9.6): row 17's tasks 2 and 5 and row 22's task 19, tightened here. The new tasks are single facts
from the B-finding table of HANDOFF_2026-10-03_logging-arc-consolidated.md (B6, B7, B16, B18), on the roadmap as it
stood at round 1's base a3a34f0b6. Every task runs from that base: round 1's docs fixes have since merged.

Usage: python3 util/ad-hoc/2026-12-23_orch_o5_round2_build.py   (rewrites the decomposition; idempotent)
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "conf" / "orchestrator" / "decompositions"
OUT = D / "2026-12-23_o5-shadow-round2.yaml"
ROUND1_REFS = ROOT / "util" / "ad-hoc" / "2026-12-23_orch_o5_shadow_references.yaml"
REFS_OUT = ROOT / "util" / "ad-hoc" / "2026-12-23_orch_o5_round2_references.yaml"
BASE = "a3a34f0b6"
CONTROLS_OUT = ROOT / "util" / "ad-hoc" / "2026-12-23_orch_o5_round2_controls.yaml"
# Round-1 replies the tightened checks must judge as the lead did: (round-2 task title, attempt, want).
CONTROLS = [
    ("Record juniper-ml#2020's merge in the 09-11 banner's Authored list", 38, "fail"),  # dropped "this banner's PR"
    ("Record juniper-ml#2020's merge in the 09-11 banner's Authored list", 61, "pass"),  # approved
    ("Record the starlette probe's later reading in the 09-11 banner's note d comment", 40, "fail"),  # "1.6.0, 1.7.0"
    ("Record the starlette probe's later reading in the 09-11 banner's note d comment", 63, "fail"),  # "1.6.0 1.7.0"
    ("Withdraw the roadmap's claim that round 3 is not warranted", 77, "fail"),  # changes "in" §4
]
ROW17 = "2026-10-03_ci-tools-reevaluation.yaml"
ROW22 = "2026-10-03_logging-arc.yaml"
ROADMAP = "notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md"
DOC_GATES = {"timeout_seconds": 300}


def doc_check(*tests: str, path: str = ROADMAP) -> str:
    """The round-1 docs check shape: the task's own tests, then the structure check and the link check."""
    return f"F={path}; " + " && ".join([*tests, 'python3 util/ad-hoc/2026-09-05_markdown_structure_check.py "$F"', 'juniper-check-doc-links --exclude tmp --cross-repo skip "$F"'])


# A wrapped sentence is tested on the file with its line breaks folded to spaces.
FLAT = "tr '\\n' ' ' < \"$F\" | tr -s ' '"

# (category, source decomposition, task number, overrides)
COPIED = [
    ("dict-entry", ROW22, 1, {}),
    ("dict-entry", ROW22, 2, {}),
    ("dict-entry", ROW22, 3, {}),
    ("call-insert", ROW22, 4, {}),
    ("call-insert", ROW22, 5, {}),
    ("call-insert", ROW22, 6, {}),
    ("call-insert", ROW22, 7, {}),
    ("call-insert", ROW22, 8, {}),
    ("call-insert", ROW22, 9, {}),
    ("call-insert", ROW22, 10, {}),
    ("line-edit", ROW17, 1, {}),
    # Attempt 38 dropped "It was this banner's PR", which the task says to keep; round 1's check did not look.
    ("line-edit", ROW17, 2, {"check": doc_check(
        "grep -q \"^  - juniper-ml#2020: merged, \\`b6580529\\`\\..*[Tt]his banner's PR\" \"$F\"",
        "grep -qF 'Expected output' \"$F\"",
        "grep -qF 'docs/QUICK_START.md' \"$F\"",
        path="prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md")}),
    ("line-edit", ROW17, 3, {}),
    # Attempts 40 and 63 wrote "prints 1.6.0, 1.7.0 on 2026-10-03", which does not say it printed 1.7.0.
    ("line-edit", ROW17, 5, {"check": doc_check(
        "grep -qE '^# note d: 6f stays blocked while this prints 1\\.6\\.0.*(printed|showed|read|gave) 1\\.7\\.0 on 2026-10-03' \"$F\"",
        path="prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md")}),
    ("line-edit", ROW22, 15, {}),
    ("line-edit", ROW22, 18, {}),
    # Attempt 77 put the changed numbers "in the consensus procedure's §4"; §4 is what requires the round. The task
    # now asks for that statement, and the check tests it.
    ("line-edit", ROW22, 19, {
        "description": "Finding B20. The roadmap's §14 ends \"disposition or action — the procedure's stopping condition. Round 3 is not warranted.\" in "
        f"{ROADMAP}. That is stale: round 2's findings B1, B2 and B6 each change a number or an action, and the consensus procedure's §4 requires another "
        "round when a finding does. Replace the sentence \"Round 3 is not warranted.\" with one that says round 3 is warranted, names B1, B2 and B6, and says "
        "the consensus procedure's §4 requires it. Change nothing else.",
        "check": doc_check(
            "! grep -qF 'Round 3 is not warranted' \"$F\"",
            f"{FLAT} | grep -qE 'Round 3 is warranted[^.]*B1, B2,? and B6[^.]*procedure.s §4 (says [^.]*)?requires'"),
    }),
    ("wrapped-edit", ROW17, 7, {}),
    ("wrapped-edit", ROW22, 22, {}),
]

NEW = [
    ("line-edit", {
        "title": "Correct the roadmap scope table's closure count",
        "edits": [('**seven** closures per record, not two', '**six** closures per emitted record plus **one per call**, not two')],
        "description": f"Finding B16. In {ROADMAP}, the scope-table row \"| 8 | design F-4a | Per-record closure construction — **seven** closures per record, "
        "not two (RECON §4 F-4a) |\" is stale: §5's P2.2 row counts six closures per emitted record plus one per call. Make the row say six per emitted "
        "record plus one per call, keeping \"not two\" and the RECON citation. Change nothing else.",
        "files": [ROADMAP],
        "check": doc_check(
            "! grep -qF '**seven** closures per record' \"$F\"",
            "grep -qE '^\\| 8 \\| design F-4a \\|.*\\b[Ss]ix\\b.*emitted.*one per call.*not two.*RECON §4 F-4a' \"$F\""),
    }),
    ("line-edit", {
        "title": "Correct the P0.5 row's conftest citation",
        "edits": [('| **P0.5** Characterize the stubbed emit path | `conftest.py:870-927` replaces', '| **P0.5** Characterize the stubbed emit path | `conftest.py:948` (the patch, inside the fixture at `:891-892`) replaces')],
        "description": f"Finding B16. In {ROADMAP}, the P0.5 row of the Phase 0 table begins \"| **P0.5** Characterize the stubbed emit path | `conftest.py:870-927` "
        "replaces `Logger._log_at_level` with a no-op\". Those lines moved: on cascor's main the patch is at line 948, inside the fixture at lines 891 to 892. "
        "Cite it as \"`conftest.py:948` (the patch, inside the fixture at `:891-892`)\" in that row. Change nothing else; the other `870-927` citations are "
        "other tasks.",
        "files": [ROADMAP],
        "check": doc_check(
            "grep -qF '| **P0.5** Characterize the stubbed emit path | `conftest.py:948` (the patch, inside the fixture at `:891-892`) replaces `Logger._log_at_level`' \"$F\"",
            "[ \"$(grep -cF '870-927' \"$F\")\" = 2 ]"),
    }),
    ("line-edit", {
        "title": "Correct the SWOT table's logger.py citation",
        "edits": [('replaces `logger.py:521-526` wholesale', 'replaces `logger.py:579-580` wholesale')],
        "description": f"Finding B16. In {ROADMAP}, Phase 2's SWOT table's Weaknesses row says P3.1 \"replaces `logger.py:521-526` wholesale\". Those lines "
        "moved: the closures P2.2 hoists are at `logger.py:579-580` on cascor's main. Change the citation to `logger.py:579-580`. Change nothing else.",
        "files": [ROADMAP],
        "check": doc_check(
            "! grep -qF 'logger.py:521-526' \"$F\"",
            "grep -qE '^\\| \\*\\*Weaknesses\\*\\* \\|.*replaces `logger\\.py:579-580` wholesale' \"$F\""),
    }),
    ("line-edit", {
        "title": "Correct decision 5's isEnabledFor line reference",
        "edits": [('**plus `isEnabledFor`** `:1026`', '**plus `isEnabledFor`** `:1085`')],
        "description": f"Finding B16. In {ROADMAP}, decision 5's RULED entry lists \"8 emit methods `logger.py:548-610` **plus `isEnabledFor`** `:1026`\". "
        "On cascor's main `isEnabledFor` is at line 1085. Change that `:1026` to `:1085`. Change nothing else; the `logger.py:1026` in §6 is another task.",
        "files": [ROADMAP],
        "check": doc_check(
            "! grep -qF '**plus `isEnabledFor`** `:1026`' \"$F\"",
            "grep -qF '**plus `isEnabledFor`** `:1085`' \"$F\"",
            "grep -qF 'logger.py:1026' \"$F\""),
    }),
    ("line-edit", {
        "title": "Correct P0.3's claim that Paths B and C need instrumentation",
        "edits": [('so a per-path split needs instrumentation or must be reported as a union', 'but they are separable by timestamp precision (Paths A and B write whole seconds, Path C writes `,mmm` milliseconds)')],
        "description": f"Finding B7. In {ROADMAP}, item (a) of the P0.3 row says \"B and C are byte-identical on disk (RECON §3), so a per-path split needs "
        "instrumentation or must be reported as a union\". They are separable: Paths A and B write timestamps in whole seconds and Path C writes `,mmm` "
        "milliseconds, so C's records can be told from B's by their timestamp precision. Replace \"so a per-path split needs instrumentation or must be "
        "reported as a union\" with a clause saying B and C are separable by timestamp precision. Change nothing else.",
        "files": [ROADMAP],
        "check": doc_check(
            "! grep -qF 'needs instrumentation or must be reported as a union' \"$F\"",
            "grep -qE '^\\| \\*\\*P0\\.3\\*\\* Volume census \\|.*byte-identical on disk.*timestamp precision' \"$F\""),
    }),
    ("wrapped-edit", {
        "title": "Correct the emission-claim conftest citation in §1",
        "edits": [('`conftest.py:870-927`\n   stubs `Logger._log_at_level`', '`conftest.py:891-892` (the fixture) and `:948` (the patch)\n   stub `Logger._log_at_level`')],
        "description": f"Finding B16. In {ROADMAP}, §1's item 4 says \"`conftest.py:870-927` stubs `Logger._log_at_level` to a no-op for the whole session\"; "
        "the citation ends one line and the verb begins the next. Those lines moved: on cascor's main the fixture is at lines 891 to 892 and the patch at "
        "948. Cite them as \"`conftest.py:891-892` (the fixture) and `:948` (the patch)\", and make the verb on the next line agree (\"stub\"). Change "
        "nothing else; the other `870-927` citations are other tasks.",
        "files": [ROADMAP],
        "check": doc_check(
            f"{FLAT} | grep -qF 'verifies anything about emission.** `conftest.py:891-892` (the fixture) and `:948` (the patch) stub `Logger._log_at_level` to a no-op for the whole session'",
            "[ \"$(grep -cF '870-927' \"$F\")\" = 2 ]"),
    }),
    ("wrapped-edit", {
        "title": "Correct Phase 2's acceptance measure",
        "edits": [("a re-measured delta\nagainst P0.1's corpus, reported even if nil.", 'an unprofiled wall-clock\nA/B against the parent commit, reported even if nil.')],
        "description": f"Finding B6. In {ROADMAP}, Phase 2's acceptance sentence asks for \"a re-measured delta against P0.1's corpus, reported even if nil\"; "
        "a line break splits that phrase. A delta against a profiled corpus is the wrong measure: it should be an unprofiled wall-clock A/B against the "
        "parent commit. Rewrite the phrase to ask for an unprofiled wall-clock A/B against the parent commit, reported even if nil. Change nothing else.",
        "files": [ROADMAP],
        "check": doc_check(
            f"! {FLAT} | grep -qF \"against P0.1's corpus\"",
            f"{FLAT} | grep -qE '\\*\\*Acceptance\\.\\*\\* P0\\.4 green; `test_logger_frame_resolution\\.py` green \\*\\*unmodified\\*\\*; [^.]*unprofiled wall-clock A/B against the parent commit, reported even if nil\\.'"),
    }),
    ("wrapped-edit", {
        "title": "Correct the frame-resolution correction's account of the lanes",
        "edits": [("Lanes B1 and B2 of the 2026-09-22 handoff's validation probed this\n>   independently: 6/6 pass in both variants.", "Only Lane B1 of the 2026-09-22 handoff's validation probed that variant, and its V4, a\n>   two-hop `_frame_info`, gave correct callers, so the suite also rejects a correct implementation.")],
        "description": f"Finding B18. In {ROADMAP}, the \"CORRECTION 2026-09-23\" block in §5 says \"Lanes B1 and B2 of the 2026-09-22 handoff's validation probed "
        "this independently: 6/6 pass in both variants.\"; a line break splits that sentence. It overstates the evidence: only Lane B1 probed the "
        "one-hop-too-many variant, and B1's V4, a two-hop `_frame_info`, gave correct callers, so the suite also rejects a correct implementation. Rewrite "
        "that sentence to say so. Keep every line of the block a `>` quote line. Change nothing else.",
        "files": [ROADMAP],
        "check": doc_check(
            f"! {FLAT} | grep -qE 'Lanes B1 and B2|6/6 pass in both variants'",
            f"{FLAT} | grep -qiE 'only (lane )?B1'",
            f"{FLAT} | grep -qE 'V4[^.]*correct'",
            "awk '/^> \\*\\*CORRECTION 2026-09-23 — the paragraph above is right/{b=1} b&&/^$/{exit} b&&!/^>/{bad=1} END{exit bad}' \"$F\""),
    }),
]

CONTROLS_HEADER = """\
# Round-1 shadow replies, each the last round's reply of the attempt named, that a round-2 check must judge as the lead
# did (want pass or fail). GENERATED by util/ad-hoc/2026-12-23_orch_o5_round2_build.py; run by
# util/ad-hoc/2026-12-23_orch_o5_shadow_check_validation.py --controls.
"""

REFS_HEADER = """\
# The lead's reference answers for phase O5's second shadow round, keyed "<decomposition>#<task number>".
#
# GENERATED by util/ad-hoc/2026-12-23_orch_o5_round2_build.py: round 1's answers
# (util/ad-hoc/2026-12-23_orch_o5_shadow_references.yaml) for the copied tasks, and for the new ones blocks built from
# the base file at a3a34f0b6. util/ad-hoc/2026-12-23_orch_o5_shadow_check_validation.py --references this file shows
# each task's check fails on the base and its gates pass on the answer.
"""

HEADER = """\
# Phase O5's second shadow round: categories by the shape of the edit (the Overtoad's ruling of 2026-12-23).
#
# GENERATED by util/ad-hoc/2026-12-23_orch_o5_round2_build.py, which says where each task comes from; edit that
# script, not this file. notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md
# §9.7 reports the round. Every task runs from round 1's base a3a34f0b6.
#
# Categories: dict-entry (one entry added to a mapping literal), call-insert (one call added after a run of like
# calls), line-edit (a phrase replaced inside one line), wrapped-edit (a sentence a line wrap splits).
"""


def main() -> None:
    plans = {name: yaml.safe_load((D / name).read_text(encoding="utf-8"))["tasks"] for name in (ROW17, ROW22)}
    refs = yaml.safe_load(ROUND1_REFS.read_text(encoding="utf-8"))
    tasks = []
    for category, plan, seq, overrides in COPIED:
        # The title stays round 1's: it is part of the pack, and round 2 compares like with like.
        tasks.append(({**plans[plan][seq - 1], **overrides, "category": category}, refs[f"{plan}#{seq}"]))
    base = {}
    for category, task in NEW:
        rel = task["files"][0]
        if rel not in base:
            base[rel] = subprocess.run(["git", "-C", str(ROOT), "show", f"{BASE}:{rel}"], capture_output=True, text=True, check=True).stdout
        edits = task.pop("edits")
        tasks.append(({**task, "category": category, "gates": DOC_GATES}, reference(rel, base[rel], edits)))
    order = ["dict-entry", "call-insert", "line-edit", "wrapped-edit"]
    tasks.sort(key=lambda tr: order.index(tr[0]["category"]))
    keys = ["title", "description", "files", "category", "check", "gates"]
    body = yaml.safe_dump({"tasks": [{k: t[k] for k in keys if k in t} for t, _ in tasks]}, sort_keys=False, allow_unicode=True, width=120)
    OUT.write_text(HEADER + body, encoding="utf-8")
    answers = {f"{OUT.name}#{i}": ref for i, (_, ref) in enumerate(tasks, 1)}
    REFS_OUT.write_text(REFS_HEADER + yaml.safe_dump(answers, sort_keys=False, allow_unicode=True, width=1000, default_style="|"), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(tasks)} tasks, " + ", ".join(f"{c} {sum(t['category'] == c for t, _ in tasks)}" for c in order))
    print(f"{REFS_OUT.relative_to(ROOT)}: {len(answers)} reference answers")
    primary = Path(subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True, check=True).stdout.strip()).parent
    seq = {t["title"]: i for i, (t, _) in enumerate(tasks, 1)}
    controls = []
    for title, attempt, want in CONTROLS:
        rounds = sorted((primary / "tmp" / "orchestrator" / "attempts" / str(attempt)).glob("round-*/reply.txt"))
        controls.append({"key": f"{OUT.name}#{seq[title]}", "attempt": attempt, "want": want, "reply": rounds[-1].read_text(encoding="utf-8")})
    CONTROLS_OUT.write_text(CONTROLS_HEADER + yaml.safe_dump(controls, sort_keys=False, allow_unicode=True, width=1000), encoding="utf-8")
    print(f"{CONTROLS_OUT.relative_to(ROOT)}: {len(controls)} controls")


def reference(rel: str, text: str, edits: list[tuple[str, str]]) -> str:
    """Edit blocks for (old, new) substitutions, each SEARCH the whole lines that hold one occurrence of old."""
    out = f"FILE: {rel}\n"
    for old, new in edits:
        if text.count(old) != 1:
            raise SystemExit(f"{rel}: {old!r} occurs {text.count(old)} times at {BASE}, want 1")
        start = text.rfind("\n", 0, text.index(old)) + 1
        end = text.index("\n", text.index(old) + len(old)) + 1
        lines = text[start:end]
        out += f"<<<<<<< SEARCH\n{lines}=======\n{lines.replace(old, new)}>>>>>>> REPLACE\n"
    return out


if __name__ == "__main__":
    main()
