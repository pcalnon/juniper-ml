#!/usr/bin/env python3
"""Build the Phase-1 pre-registration's v1.5 DRAFT from v1.4 by exact, listed replacements, and the plan's v0.11 changes.

Project: juniper-ml
Sub-Project: LMU skill-study reevaluation arc -- Phase-1 pre-registration v1.5 (draft), lane D5 (third run)
Application: scratch builder for the v1.5 drafter (tmp/reeval/v1_5/; not a util/ script)
Author: Paul Calnon
Version: 0.1.0
License: MIT License
Created: 2026-12-13
Status: DRAFT scratch, written under the brief tmp/reeval/briefs/PREREG_V1_5_DRAFT.md and its restart addenda
        tmp/reeval/briefs/PREREG_V1_5_DRAFT_RESTART.md and PREREG_V1_5_DRAFT_RESTART3.md
Retire when: RETAINED (the change list is the record of what v1.5 moves)
Related: tmp/reeval/v1_5/frozen/ (v1.4 03cfac65..., its log cd33c01e..., RULINGS_NEEDED.txt 7f08de91..., plan v0.10
         97bf112b...), tmp/reeval/v1_4/build_draft.py (the model), tmp/reeval/v1_5/script_constants.py,
         tmp/reeval/v1_5/version_mentions.py

Every change is (id, section, old, new, ruling, post hoc, notes). Each `old` must occur exactly once in the text it is
applied to; changes apply in order. The builder then undoes every change in reverse order and requires the result to
equal v1.4 byte for byte, which proves that no byte outside the listed spans moved (v1.4's British spellings outside
them included). It also checks, from the frozen RULINGS_NEEDED.txt and the log themselves, that each ruling's chosen
candidate text appears in the draft word for word up to the adaptations CHANGES.md records, attributed with its time
and absent from v1.4 (fidelity self-check), that the log's rows name the candidates carried and that S1's and S9's
items carry no text (choice check), and that no number of any changed span moves (numbers check). The plan's changes
are applied to the frozen plan v0.10 the same way.

Outputs (this directory), by stage (the writing order of PREREG_V1_5_DRAFT_RESTART3.md):
  1. preregistration_phase1_v1_5_DRAFT.md, v1_4_to_v1_5_DRAFT.diff, build_report.json (the inversion proof);
  2. CHANGES.md;  3. plan_v0_11.md, plan_v0_11_APPLIED.md;  4. log_row.txt;  7. new_text.txt.
A stage's writer runs only when its inputs exist (CHANGES.md's spelling line reads spelling_check.txt when present).

    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B tmp/reeval/v1_5/build_draft.py
"""

from __future__ import annotations

import collections
import difflib
import hashlib
import json
import re
import sys
import textwrap
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = HERE / "frozen"
V14 = FROZEN / "prereg_v1_4.md"
V14_SHA256 = "03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed"
V13_SHA256 = "05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b"
V12_SHA256 = "0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7"
V11_SHA256 = "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d"
V10_SHA256 = "8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba"
RULINGS = FROZEN / "RULINGS_NEEDED.txt"
RULINGS_SHA256 = "7f08de912a6b972db56a569cb89de1cb3bdaf5e59f7f73521f81dd7951a256a8"
LOG = FROZEN / "prereg_log.md"
LOG_SHA256 = "cd33c01ebb58e9ebf46328f736881c4a6e9a919d78ae4b60925ee4e26a5fae4a"
PLAN = FROZEN / "plan_v0_10.md"
PLAN_SHA256 = "97bf112b7639b8166078c7966b10b560e13022e51f47db94cf291f1940dcfc11"

OUT = HERE / "preregistration_phase1_v1_5_DRAFT.md"
DIFF = HERE / "v1_4_to_v1_5_DRAFT.diff"
REPORT = HERE / "build_report.json"

T = "2026-12-12T04:26:35Z"  # the rulings carried (S1 to S4 and S9 of RULINGS_NEEDED.txt)
T_V14 = "2026-12-11T22:32:51Z"  # R1 to R4 and A1 to A5, which v1.4 carries
T_V13 = "2026-12-10T22:53:54Z"  # Q1 to Q6 and S1 to S10, which v1.3 carries (the S-label collision)
T_R12 = "2026-12-08T04:30:09Z"
NBSP = "\u00a0"
REEVAL = "reports/2026-12-03_lmu-skill-reevaluation"
RULINGS_REL = REEVAL + "/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt"
LOG_REL = REEVAL + "/preregistration_phase1_log.md"
PLAN_REL = "notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md"
NOTE_L1 = "notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md"
PH = "post hoc: PR-0.5"


def att(label: str) -> str:
    """The attribution every carried ruling text ends with, as v1.4's "(ruling R1 of ..., post hoc: PR-0.5)"."""
    return f"(ruling {label} of {T}, {PH})"


PROTECT = re.compile(r"rulings? [A-Z]\d+(?: and [A-Z]\d+)? of 2026-12-1[012]T\d\d:\d\d:\d\dZ, post hoc: PR-0\.5")


def wrap(text: str, first: str, rest: str, width: int = 118) -> str:
    """Wrap one paragraph as v1.4 wraps (at most 118 columns), never inside a ruling's attribution."""
    protected = PROTECT.sub(lambda m: m.group(0).replace(" ", NBSP), text)
    lines = textwrap.wrap(protected, width=width, initial_indent=first, subsequent_indent=rest, break_long_words=False,
                          break_on_hyphens=False)
    return "\n".join(lines).replace(NBSP, " ")


# ---------------------------------------------------------------------------------------------------------------------
# The carried words: candidate A's Text of S2, S3 and S4 in the frozen RULINGS_NEEDED.txt, each without its locator
# ("PR-2.2: ") and its final period. derive_expected() derives each from the file itself and requires it in the draft.
# S1 and S9 carry no text ("Text: none needed").
# ---------------------------------------------------------------------------------------------------------------------
S2 = "a median over a source's specifications enters every kind any of them belongs to"
S3 = ("an index's own past is its own lagged returns or prices, or signals computed from its own prices or volume; a realized "
      "variance or volatility used as a risk predictor is not")
S4 = ("a statistic pooled over individual stocks and index funds, each member's own past its predictor, enters own-ticker and "
      "market-wide")

# PR-2.2's kinds, v1.4 lines 428 to 430 (the end of R1's sentence, "a specification enters every kind its predictors
# belong to" and the floors), rewrapped as one paragraph with S3 after R1's attribution, S2 after "its predictors belong
# to; " and S4 before "each kind's floor is". The rewrapped paragraph is cut into three adjacent pieces, one per change,
# at the starts of C05's and C06's old texts, so that each change's old text is v1.4's own bytes and no two overlap.
R1_ATT = f"(ruling R1 of {T_V14}, {PH})"
C04_OLD = "well " + R1_ATT + "; a specification enters every kind\n  "
C05_OLD = "its predictors belong to; "
C06_OLD = "each kind's floor is T1.2's single-ticker in-span arm, its pooled idiosyncratic arm and\n  its pooled common arm, in that order):"
KINDS_PARA = ("well " + R1_ATT + "; " + S3 + " " + att("S3") + "; a specification enters every kind its predictors belong to; " + S2 + " "
              + att("S2") + "; " + S4 + " " + att("S4") + "; each kind's floor is T1.2's single-ticker in-span arm, its pooled "
              "idiosyncratic arm and its pooled common arm, in that order):")


def kinds_pieces() -> tuple[str, str, str]:
    """C04's, C05's and C06's new texts: the rewrapped paragraph, its leading indentation dropped, cut at the old starts."""
    full = wrap(KINDS_PARA, "  ", "  ")
    if not full.startswith("  well "):
        raise SystemExit("the rewrapped kinds paragraph does not start with v1.4's '  well '")
    full = full[2:]
    i = full.index(C05_OLD.rstrip())
    j = full.index("a statistic pooled over")
    return full[:i], full[i:j], full[j:]


C04_NEW, C05_NEW, C06_NEW = kinds_pieces()

# Part 9: C3-16's question, as v1.2 carries it ("which value an own-ticker median takes ..."), also concerns a market-wide
# median once S4's text puts Feng et al.'s three mean cross-sectional rank ICs (the only such effects the market-wide kind
# holds in line L1's catalog as re-edited) into it. DERIVED (no candidate text): a sentence of its own after the v1.2
# paragraph, so that the paragraph "Carried by v1.2" stays v1.2's bytes.
C07_OLD = "(`notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`, Parts 6 and 11).\n\n---\n\n## 10."
WIDENED = ("Widened by v1.5, as a carry item and not a ruling: C3-16's question also concerns a market-wide median, which holds such "
           "effects, Feng et al.'s three mean cross-sectional rank ICs " + att("S4") + ".")
C07_NEW = ("(`notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`, Parts 6 and 11).\n\n"
           + wrap(WIDENED, "", "", 117) + "\n\n---\n\n## 10.")

ADAPT_PREFIX = "the locator prefix of the Text (\"PR-2.2: \": where to place it, not words to carry) dropped"

V14_LINE6 = (
    "**Version**: v1.4 -- the Phase-1 pre-registration of record: v1.3 (v1.2 (v1.1 (v1.0, after review round 1 (three lanes) and a second "
    "look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and 2026-12-05T10:01:10Z "
    "and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of 2026-12-08T04:30:09Z (R1 to R12, "
    "and PR-5.6's stopping rule scoped) and checked by a one-lane fidelity review, pushed 2026-12-10) amended by the Overtoad's rulings of "
    "2026-12-10T22:53:54Z (items Q1 to Q6 and S1 to S10 of the candidate texts ruled on, and line L1's next step) and checked by a "
    "one-lane fidelity review, pushed 2026-12-11) amended by the Overtoad's rulings of 2026-12-11T22:32:51Z (items R1 to R4 and A1 to A5 "
    "of the candidate texts ruled on), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push "
    "(PR-0.3, PR-0.5)."
)
V15_LINE6 = (
    "**Version**: v1.5 -- the Phase-1 pre-registration of record: v1.4 (v1.3 (v1.2 (v1.1 (v1.0, after review round 1 (three lanes) and a "
    "second look (two lanes), pushed 2026-12-03, amended by the Overtoad's rulings of 2026-12-04T01:35:00Z, 07:21:04Z and "
    "2026-12-05T10:01:10Z and checked by a one-lane fidelity review, pushed 2026-12-07) amended by the Overtoad's rulings of "
    "2026-12-08T04:30:09Z (R1 to R12, and PR-5.6's stopping rule scoped) and checked by a one-lane fidelity review, pushed 2026-12-10) "
    "amended by the Overtoad's rulings of 2026-12-10T22:53:54Z (items Q1 to Q6 and S1 to S10 of the candidate texts ruled on, and line "
    "L1's next step) and checked by a one-lane fidelity review, pushed 2026-12-11) amended by the Overtoad's rulings of "
    "2026-12-11T22:32:51Z (items R1 to R4 and A1 to A5 of the candidate texts ruled on) and checked by a one-lane fidelity review, pushed "
    "2026-12-12) amended by the Overtoad's rulings of " + T + " (items S2 to S4 of the candidate texts ruled on, and items S1 and S9 "
    "confirmed with no text), verbatim in the log (Part 10), and checked by a one-lane fidelity review; it binds from its push "
    "(PR-0.3, PR-0.5)."
)
OWNER_OLD = (
    "The rulings of 2026-12-04, 2026-12-05, 2026-12-08, 2026-12-10 and 2026-12-11 that this version carries are verbatim in the log, "
    "`preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z, 2026-12-10T22:53:54Z and "
    "2026-12-11T22:32:51Z, whose words it carries, in `" + REEVAL + "/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`, in `" + REEVAL
    + "/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` (its items Q1 to Q6 and S1 to S10, labels distinct from the plan's Part 13 "
    "questions and from PR-5.2's grades S1 to S5), with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`, and in `"
    + REEVAL + "/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt` (its items R1 to R4 and A1 to A5, labels distinct from the rulings R1 "
    "to R12 of 2026-12-08T04:30:09Z)."
)
OWNER_LABELS = "labels distinct from the items S1 to S10 of " + T_V13 + " and from PR-5.2's grades S1 to S5"  # the brief's words
OWNER_NEW = (
    "The rulings of 2026-12-04, 2026-12-05, 2026-12-08, 2026-12-10, 2026-12-11 and 2026-12-12 that this version carries are verbatim in the "
    "log, `preregistration_phase1_log.md` (Part 10), and the candidate texts ruled on at 2026-12-08T04:30:09Z, 2026-12-10T22:53:54Z, "
    "2026-12-11T22:32:51Z and " + T + ", whose words it carries, in `" + REEVAL + "/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt`, in `"
    + REEVAL + "/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt` (its items Q1 to Q6 and S1 to S10, labels distinct from the plan's Part "
    "13 questions and from PR-5.2's grades S1 to S5), with part 4's texts for S1 to S10 beside it in `proposed_prereg_note_part4.txt`, in `"
    + REEVAL + "/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt` (its items R1 to R4 and A1 to A5, labels distinct from the rulings R1 "
    "to R12 of 2026-12-08T04:30:09Z), and in `" + RULINGS_REL + "` (its items S1 to S4 and S9, " + OWNER_LABELS + ")."
)

# (id, section, old, new, ruling, post hoc, notes)
CHANGES: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "C01", "Header: version line", V14_LINE6, V15_LINE6,
        "Brief item 4 (the version line); PR-0.5 (a change after the push is a new version)", "no (records the version)",
        "v1.4's own description is nested as v1.4 nested v1.3's (v1.4 pushed 2026-12-12: the log's \"2026-12-12 (push)\" row; juniper-ml#2946, "
        "merged 2026-12-12T03:32:17Z: the session-8 handoff's Done table). \"items S2 to S4 of the candidate texts ruled on\" follows v1.4's "
        "\"items R1 to R4 and A1 to A5 of the candidate texts ruled on\"; \"and items S1 and S9 confirmed with no text\" follows v1.3's \"and "
        "line L1's next step\" (a ruling carried with no candidate text) and the brief's words. The time stamp and C03's clause tell these "
        "S1 to S4 and S9 from the items S1 to S10 of " + T_V13 + " named in the same line. The rest of the line (PR-1.3 ratified; each post "
        "hoc change labeled where made) stays true and is unchanged. One long header line, as v1.4 keeps it.",
    ),
    (
        "C02", "Header: sha256 line",
        "in the plan's v0.10 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `" + V10_SHA256 + "`, v1.1's `"
        + V11_SHA256 + "`, v1.2's `" + V12_SHA256 + "`, and v1.3's `" + V13_SHA256 + "`.",
        "in the plan's v0.11 and in the arc's running log (`tmp/reeval/RUNNING_LOG.md`). v1.0's sha256 was `" + V10_SHA256 + "`, v1.1's `"
        + V11_SHA256 + "`, v1.2's `" + V12_SHA256 + "`, v1.3's `" + V13_SHA256 + "`, and v1.4's `" + V14_SHA256 + "`.",
        "Brief item 4 (v1.5's own sha256 cannot appear in its bytes: where it is recorded, with the plan's v0.11; v1.4's beside v1.3's, v1.2's, "
        "v1.1's and v1.0's)", "no",
        "\"recorded outside them as v1.0's was\", the sidecar and \"this version's row of the log\" kept: still true. The running log must "
        "hold v1.5's full sha256 at the push (the pre-push lane P8's P8-3: v1.4's was held only as a prefix until a line was appended).",
    ),
    (
        "C03", "Header: owner rulings", OWNER_OLD, OWNER_NEW,
        "Brief item 4 (the owner-rulings line: 2026-12-12 added; the candidate texts, its items S1 to S4 and S9)", "no",
        "ADAPTATION: v1.4's last list member's \"and in\" becomes \"in\" and the new member takes \", and in\" (list joining only). DERIVED "
        "wording from the brief (\"labels distinct from the items S1 to S10 of " + T_V13 + " and from PR-5.2's grades S1 to S5\"), in v1.4's "
        "style (its clauses telling Q1 to Q6 and S1 to S10, and R1 to R4 and A1 to A5, from earlier labels). The S-labels collide twice: "
        "v1.4 carries \"ruling S1 of " + T_V13 + "\" (PR-5.1) and S2 to S10 of that time (PR-5.6), and PR-5.2 grades S1 to S5; every new "
        "citation carries its time (\"ruling S2 of " + T + "\"), as the brief and COMMON_RULES_S9.md's naming note ask. \"whose words it "
        "carries\" covers the file whose S2, S3 and S4 Texts v1.5 carries; S1 and S9 carry none (the version line, C01).",
    ),
    (
        "C04", "PR-2.2, the signal kinds (S3, after R1)", C04_OLD, C04_NEW,
        "S3 of " + T + " (\"Both as applied (Recommended)\"): candidate A's Text", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + "; the Text's final period becomes the attribution and the kinds' list's \"; \"; first letter kept "
        "lower case (mid-list). Placed right after R1's attribution, whose \"an index's own past\" it defines (brief item 1: \"S3 defines 'an "
        "index's own past'\"). The Text's own internal semicolon is kept: its second clause (\"a realized variance or volatility used as a "
        "risk predictor is not\") completes its first (\"is not\" an index's own past). Lines 428 to 430 of v1.4 (R1's attribution, \"a "
        "specification enters every kind its predictors belong to\" and the floors) are rewrapped as one paragraph with C05 and C06 (three "
        "adjacent pieces of v1.4's bytes, none overlapping); v1.4's words in them are unchanged and they hold no British form. No "
        "reconciliation: S3 narrows only what counts as an index's own past (R1's own-ticker route for it); a realized variance used as a "
        "risk predictor of an index's return keeps v1.4's market-wide kind (\"predictors of the market's or an index's return\"), so no route "
        "v1.4 keeps is removed. v1.4 never said a realized variance is an index's own past. Routes left as they are: R1's own-ticker kind for "
        "a stock's and a fund's own past (S3's words name an index only: AMBIGUITY 1), the market-wide kind, the cross-sectional kind, and "
        "PR-1.2c's U3 target (\"realised variance from daily returns\", a target, not a predictor; its British form untouched).",
    ),
    (
        "C05", "PR-2.2, the signal kinds (S2, after \"a specification enters every kind its predictors belong to\")", C05_OLD, C05_NEW,
        "S2 of " + T + " (\"Both as applied (Recommended)\"): candidate A's Text", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + "; final period replaced by the attribution and \"; \"; lower case mid-list. Placed beside its sibling, "
        "v1.4's \"a specification enters every kind its predictors belong to\" (brief item 1). No reconciliation, checked against: PR-2.2's "
        "\"One effect per source per (h, k): the source's headline out-of-sample specification, or the median over its reported "
        "specifications if it names no headline\" (the median is taken over the source's reported specifications, all of them, and S2 says "
        "which kinds it enters: the candidate B it rejected would have restricted it); \"A source's median over its reported specifications "
        "is taken over the specifications' R2 values, each mapped by PR-2.3 first, with its sign\" (ruling R5 of " + T_R12 + ": unchanged); "
        "the registered-hypotheses sentence (\"its registered hypotheses being the specifications that median is taken over (rulings R1 and "
        "R5)\": unchanged); and PR-5.2's S2-grade sentence (\"Where PR-2.2 counts the median over a source's reported specifications, S2 "
        "grades every specification the median is taken over\": the grade S2 still reads every specification the median is taken over, "
        "whatever kinds it enters). Routes left as they are: a headline specification counts as v1.4 says (S2's text concerns a median "
        "only); a specification's own kinds (v1.4's sentence beside it). Label: \"ruling S2 of " + T + "\" is neither PR-5.2's grade S2 nor "
        "ruling S2 of " + T_V13 + " (PR-5.6's never-stated horizon); the time stamp separates them.",
    ),
    (
        "C06", "PR-2.2, the signal kinds (S4, before \"each kind's floor is\")", C06_OLD, C06_NEW,
        "S4 of " + T + " (\"Market-wide as well (Recommended)\"): candidate A's Text", "yes (" + PH + ")",
        "ADAPTATION: " + ADAPT_PREFIX + "; final period replaced by the attribution and \"; \"; lower case mid-list. Placed after S2, with the "
        "other statements of which kinds a statistic enters, before the floors. No reconciliation: S4's \"enters own-ticker and market-wide\" "
        "carries no \"only\" (candidate B's text, rejected, had one), and v1.4's \"a specification enters every kind its predictors belong "
        "to\" stands beside it, so a pooled statistic that ranks its members against one another on a date keeps the cross-sectional kind "
        "(v1.4's definition: \"characteristics ranking stocks against one another on a date\"), as line L1's catalog codes Feng et al.'s three "
        "(cross-sectional, own-ticker and market-wide) and the Overtoad confirmed as applied. Checked against ruling Q1 of " + T_V13 + " (\"A "
        "statistic computed over a cross-section that mixes individual stocks with portfolios, funds or indexes takes the farthest class any "
        "of its members would take\"): no conflict; Q1 sets the class (the catalog codes Feng et al.'s universe \"portfolio\": class 2 within a "
        "factor 2, class 3 within 4), S4 the kinds. Routes left as they are: the cross-sectional kind (above), Q1's farthest class, R1's "
        "kinds, and PR-2.3's mapping of a mean of per-date cross-sectional ICs (\"(kind k cross-sectional)\", read as naming the target's "
        "kind, as v1.4's own-ticker cells already hold such R2s: Part 9's C3-16; AMBIGUITY 3).",
    ),
    (
        "C07", "Part 9 (C3-16 widened to a market-wide median; DERIVED from S4)", C07_OLD, C07_NEW,
        "DERIVED from S4 of " + T + " (brief item 5: \"check its carry items (C3-16 among them) against S2 to S4\")", "yes (" + PH + ")",
        "DERIVED (no candidate text; for the fidelity review). v1.2's carry item C3-16 asks \"which value an own-ticker median takes for an "
        "effect whose mapped R2 is that of the cross-sectionally demeaned target ... the value as mapped or that value multiplied by the "
        "target's idiosyncratic share\". S4's text puts Feng et al.'s three mean cross-sectional rank ICs (feng-ta-rankic-5d, -10d and -20d, "
        "each such an R2) into the market-wide kind, where line L1's catalog as re-edited holds no other such effect (a read-only check of "
        "catalogue.json: of the 35 effects whose mapping carries r2_raw_return_equivalent or whose metric is a hit rate on a demeaned target, "
        "19 are own-ticker and exactly these 3 market-wide). Left as worded, C3-16 would state the question narrower than the coding S4 "
        "confirms (lane V14's V14-2 class), and L5's pre-registration would meet it in market-wide cells without a carry item naming it. "
        "Fewest words: one sentence after the v1.2 paragraph (the paragraph \"Carried by v1.2\" keeps v1.2's bytes, as v1.4 kept them), "
        "attributed to S4 with its time. It changes no rule, moves no number and decides nothing (multiplying by a positive share moves no "
        "cell's state: C3-16's own clause). S2 and S3 add nothing to C3-16 (S2's twelve medians and S3's Guo and Savickas are R2s against "
        "the historical mean). If the review prefers Part 9 unchanged, drop C07: the question then stays implicit in PR-2.2's \"PES_h,k "
        "values\" that L5's pre-registration must fix.",
    ),
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace(NBSP, " ")).strip()


def item_block(text: str, label: str) -> str:
    """One item of RULINGS_NEEDED.txt (from "S2." to the next item or section rule)."""
    m = re.search(r"(?m)^" + re.escape(label) + r"\. ", text)
    if not m:
        raise SystemExit(f"item {label} not found")
    rest = text[m.end():]
    n = re.search(r"(?m)^(?:[SL]\d+\. |=+$)", rest)
    return text[m.start(): m.end() + (n.start() if n else len(rest))]


def candidate_text(rn: str, label: str, letter: str) -> str:
    """The chosen candidate's quoted Text (the first quoted text after "Text: " in the candidate's own block)."""
    block = item_block(rn, label)
    m = re.search(r"(?m)^ " + letter + r" ", block)
    if not m:
        raise SystemExit(f"{label}: candidate {letter} not found")
    sub = block[m.start():]
    nxt = re.search(r"(?m)^ [A-Z] ", sub[3:])
    sub = sub[: 3 + nxt.start()] if nxt else sub
    i = sub.find("Text: ")
    if i < 0:
        raise SystemExit(f"{label} {letter}: no Text")
    start = sub.find('"', i)
    end = sub.find('"', start + 1)
    if start < 0 or end < 0:
        raise SystemExit(f"{label} {letter}: no quoted Text")
    return norm(sub[start + 1:end])


def strip_prefix(text: str, prefix: str) -> str:
    if not text.startswith(prefix):
        raise SystemExit(f"Text does not start with {prefix!r}: {text[:70]!r}")
    return text[len(prefix):]


def derive_expected(rn: str) -> dict[str, str]:
    """Each ruling's words from the frozen RULINGS_NEEDED.txt, the locator and final period dropped (the only adaptations)."""
    out = {}
    for label in ("S2", "S3", "S4"):
        text = candidate_text(rn, label, "A")
        out[label] = strip_prefix(text, "PR-2.2: ").rstrip(".")
    # S1 and S9 carry no text: the chosen candidate A says so.
    s1 = item_block(rn, "S1")
    s9 = item_block(rn, "S9")
    if "Text: none needed (v1.4 as written)" not in norm(s1):
        raise SystemExit("S1: candidate A's 'Text: none needed (v1.4 as written)' not found")
    a9 = s9[s9.find(" A (recommended"):s9.find("\n B ")]
    if "Text: none needed." not in norm(a9):
        raise SystemExit("S9: candidate A's 'Text: none needed.' not found")
    return out


MINE = {"S2": S2, "S3": S3, "S4": S4}
ATTRIB = {k: "ruling " + k + " of " + T for k in MINE}

# The candidate each ruling chose, as the log's two rows of T name it.
CHOICES = [
    ("S1", "the Overtoad chose \"Every part (Recommended)\""),
    ("S2 and S3", "\"Both as applied (Recommended)\" for S2 and S3"),
    ("S4", "\"Market-wide as well (Recommended)\" for S4"),
    ("S9", "\"Both class 0 (Recommended)\" for S9"),
    ("S1 no text", "No text is needed."),
    ("S2 to S4 in v1.5, S9 none", "The texts of S2, S3 and S4 change in v1.5; S9 needs none."),
]


def numbers(text: str) -> collections.Counter:
    return collections.Counter(re.findall(r"\d+(?:\.\d+)?", text))


def apply_changes(base: str, changes: list[tuple], label: str) -> str:
    text = base
    for change in changes:
        cid, old, new = change[0], change[2], change[3]
        count = text.count(old)
        if count != 1:
            raise SystemExit(f"{label} {cid}: the old text occurs {count} times, not once: {old[:90]!r}")
        text = text.replace(old, new, 1)
    back = text
    for change in reversed(changes):
        cid, old, new = change[0], change[2], change[3]
        if back.count(new) != 1:
            raise SystemExit(f"{label} {cid}: the new text occurs {back.count(new)} times: cannot invert")
        back = back.replace(new, old, 1)
    if back != base:
        raise SystemExit(f"{label}: undoing the change list does not give the base back byte for byte")
    return text


def stage1() -> dict:
    """The draft, its diff and the build report (the inversion proof and the checks)."""
    for path, want in ((V14, V14_SHA256), (RULINGS, RULINGS_SHA256), (LOG, LOG_SHA256), (PLAN, PLAN_SHA256)):
        got = sha256_bytes(path.read_bytes())
        if got != want:
            raise SystemExit(f"{path} has sha256 {got}, not {want}: refusing")
    v14 = V14.read_text(encoding="utf-8")
    draft = apply_changes(v14, CHANGES, "pre-registration")

    # Choice check: the log's two rows of T name the candidates carried, and S1's and S9's items carry no text.
    log = LOG.read_text(encoding="utf-8")
    rows = [ln for ln in log.splitlines() if ln.startswith("| " + T + " | v1.4 |")]
    if len(rows) != 2:
        raise SystemExit(f"expected two log rows of {T}, found {len(rows)}")
    choice = {}
    for items, phrase in CHOICES:
        choice[items] = any(phrase in r for r in rows)
        if not choice[items]:
            raise SystemExit(f"the log's rows of {T} do not say {phrase!r}")

    # Fidelity self-check: every ruling's words, derived from the frozen file, are in the draft, attributed, and new.
    expected = derive_expected(RULINGS.read_text(encoding="utf-8"))
    for rid, mine in MINE.items():
        if norm(mine) != norm(expected[rid]):
            raise SystemExit(f"{rid}: the builder's constant differs from the Text derived from the frozen file: {mine!r} != {expected[rid]!r}")
    ndraft, nv14 = norm(draft), norm(v14)
    fidelity = {}
    for rid, words in expected.items():
        whole = norm(words + " (" + ATTRIB[rid] + ", " + PH + ")")
        fidelity[rid] = {"words": words, "in_draft": norm(words) in ndraft, "in_v1_4": norm(words) in nv14,
                         "attributed_with_time": norm(ATTRIB[rid]) in ndraft, "whole_with_attribution": whole in ndraft}
        if not (fidelity[rid]["in_draft"] and fidelity[rid]["attributed_with_time"] and fidelity[rid]["whole_with_attribution"]):
            raise SystemExit(f"fidelity self-check failed for {rid}: {fidelity[rid]}")
        if fidelity[rid]["in_v1_4"]:
            raise SystemExit(f"{rid}: the carried words are already in v1.4")
    # The order the brief asks for inside PR-2.2's kinds: R1, S3, the specification sentence, S2, S4, the floors.
    order = [ndraft.find(norm(x)) for x in (R1_ATT, S3, "a specification enters every kind its predictors belong to", S2, S4, "each kind's floor is")]
    if any(i < 0 for i in order) or order != sorted(order):
        raise SystemExit(f"PR-2.2's kinds are not in the order R1, S3, spec, S2, S4, floors: {order}")
    # The DERIVED Part 9 sentence: present once, attributed to S4 with its time, after the v1.2 paragraph and before Part 10.
    widened = {"in_draft": norm(WIDENED) in ndraft, "count": ndraft.count(norm(WIDENED)),
               "before_part_10": ndraft.find(norm(WIDENED)) < ndraft.find("## 10. Deviation and ratification log"),
               "after_carried_by_v1_2": ndraft.find("Carried by v1.2 for L5's pre-registration") < ndraft.find(norm(WIDENED))}
    if not all(v for k, v in widened.items() if k != "count") or widened["count"] != 1:
        raise SystemExit(f"Part 9's DERIVED sentence check failed: {widened}")

    # Numbers check: no number in any changed span moves; the version labels are bookkeeping and listed apart.
    bookkeeping = {"C01": {}, "C02": {"0.10": 1}}
    num_report, moved = {}, []
    for cid, _sec, old, new, *_ in CHANGES:
        n_old, n_new = numbers(old), numbers(new)
        lost = {k: v - n_new.get(k, 0) for k, v in n_old.items() if v > n_new.get(k, 0)}
        lost_unexplained = {k: v for k, v in lost.items() if k not in bookkeeping.get(cid, {})}
        added = {k: v - n_old.get(k, 0) for k, v in n_new.items() if v > n_old.get(k, 0)}
        num_report[cid] = {"lost": lost, "lost_unexplained": lost_unexplained, "added": dict(sorted(added.items()))}
        if lost_unexplained:
            moved.append(cid)
    if moved:
        raise SystemExit(f"a number moved in {moved}: {json.dumps({c: num_report[c] for c in moved})}")

    # A markdown table cell never contains a newline: every table row of the draft is one line.
    for i, line in enumerate(draft.splitlines(), 1):
        if line.startswith("|") and not line.rstrip().endswith("|"):
            raise SystemExit(f"draft line {i}: a table row does not end on its own line")
    # Parentheses balance inside every new span as in its old span.
    for cid, _sec, old, new, *_ in CHANGES:
        if (new.count("(") - new.count(")")) != (old.count("(") - old.count(")")):
            raise SystemExit(f"{cid}: the new span changes the parenthesis balance")
    # A body line the changes wrote longer than 120 columns (v1.4 keeps its header lines, 1 to 16, and table rows whole).
    v14_lines = set(v14.splitlines())
    header_end = draft.index("Rules are numbered (PR-x.y)")
    body = draft[header_end:]
    long_lines = [ln for ln in body.splitlines() if len(ln) > 120 and ln not in v14_lines and not ln.startswith(("**", "|", "#"))]
    if long_lines:
        raise SystemExit(f"new body lines over 120 columns: {long_lines}")
    new_lines = [ln for ln in body.splitlines() if ln not in v14_lines]
    max_new = max((len(ln) for ln in new_lines if not ln.startswith(("**", "|", "#"))), default=0)

    OUT.write_text(draft, encoding="utf-8")
    diff_lines = list(difflib.unified_diff(v14.splitlines(keepends=True), draft.splitlines(keepends=True),
                                           "preregistration_phase1.md (v1.4, sha256 03cfac65...)", "preregistration_phase1_v1_5_DRAFT.md", n=1))
    DIFF.write_text("".join(diff_lines), encoding="utf-8")
    draft_sha = sha256_bytes(OUT.read_bytes())
    report = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "script": {"path": "tmp/reeval/v1_5/build_draft.py", "sha256": sha256_bytes(Path(__file__).read_bytes())},
        "inputs": {"v1_4": V14_SHA256, "rulings_needed": RULINGS_SHA256, "log": LOG_SHA256, "plan_v0_10": PLAN_SHA256},
        "draft": {"path": "tmp/reeval/v1_5/preregistration_phase1_v1_5_DRAFT.md", "sha256": draft_sha, "lines": draft.count("\n"),
                  "note": "a DRAFT: v1.5's sha256 is fixed only after the fidelity review"},
        "changes": len(CHANGES),
        "inversion_gives_v1_4": True,
        "choice_check": choice,
        "fidelity_self_check": fidelity,
        "pr_2_2_order_r1_s3_spec_s2_s4_floors": True,
        "part9_derived_sentence": widened,
        "numbers_check": {"moved": moved, "bookkeeping_allowed": bookkeeping, "per_change": num_report},
        "long_body_lines": {"new_lines_over_120": long_lines, "longest_new_body_line": max_new},
        "diff_added_lines": sum(1 for ln in diff_lines if ln.startswith("+") and not ln.startswith("+++")),
        "diff_removed_lines": sum(1 for ln in diff_lines if ln.startswith("-") and not ln.startswith("---")),
        "python": sys.version,
    }
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"v14": v14, "draft": draft, "diff_lines": diff_lines, "report": report, "num_report": num_report, "fidelity": fidelity}


CHANGES_MD = HERE / "CHANGES.md"
SPELLING = HERE / "spelling_check.txt"

# The two rulings that carry no text (one row each in CHANGES.md: no text, and why).
NO_TEXT = [
    ("N1", "none (no text)", "S1 of " + T + " (\"Every part (Recommended)\"): candidate A, \"Text: none needed (v1.4 as written)\"",
     "already v1.4's words: the sentences carrying the rulings of " + T_V14 + " (PR-2.2's R1 and R4, PR-2.3's R3, PR-5.2's R2, PR-5.1's A2, "
     "PR-5.6's A1) hold no clause limiting them to the entries the candidate texts named or to part 5's, and a rule reaches every entry it "
     "describes (v1.4's log row: R4's \"candidate text carries no clause on like entries, a rule reaching every entry it describes\"); "
     "PR-0.5 labels each such use post hoc. No later part needs a statement: L5's pre-registration reads line L1's catalog as re-edited in "
     "every part (way (iv) of l1/determinability.json, rulings_s8_counts_four_ways), which already applies them so. S1's optional "
     "clarifying sentence was not chosen as text (the log's row: \"No text is needed\")."),
    ("N2", "none (no text)", "S9 of " + T + " with lane K8's K8-4 (\"Both class 0 (Recommended)\"): candidate A, \"Text: none needed.\"",
     "already v1.4's words: R4's sentence makes class 0's stocks \"a large-capitalization index's full membership over time or the broad "
     "universe's large-capitalization segment\", with no point-in-time condition (candidate B, rejected, would have added one), and moves "
     "only \"a chosen subset of them\" to class 2: Fons et al.'s universe (all S&P 500 constituents, about 500 a day over 1990 to 2018) is "
     "the index's membership over time as the source states it, and Martin and Wagner's option-data coverage gap is a gap in data, not a "
     "subset they chose; whether lists were point in time is survivorship, which PR-5.2's S3 grades (\"survivorship handled (a universe "
     "fixed ex ante, or delistings included)\"). No later part needs a statement: PR-5.4 reads classes 0 and 1 from the catalog's coding. "
     "protocol_part5.md's P5-1 (Q6 bullet: \"S&P 500 constituents point in time, or delistings included\") is part 5's coding rule, which "
     "yields to the pre-registration by its own line 18."),
]

DEPARTURES = [
    ("S1", "Part 6 (eligibility \"fixed before searching\"; the evidence matrix's setting-distance column); Part 14.9 (\"each ruling's text "
     "applied to like entries in every part\")",
     "no: the plan sets no scope for the pre-registration's rules, and its Part 14.9 already records the re-edit's scope, which S1 confirms."),
    ("S2", "Part 1.2 (\"the statistic taken over the RQ9-screened effects in the nearest setting (not their maximum ...)\"; \"Its values (on the "
     "pooled design, one per signal kind, cross-sectional and market-wide: Part 10)\")",
     "no: the plan fixes the statistic across sources; a source's median over its own specifications is PR-2.2's \"One effect per source "
     "per (h, k)\", and the third kind is PR-0.7 (5)'s. S2 says which kinds that median enters."),
    ("S3", "Part 1.2's E3 row (the study's information set: \"only the ticker's own price, volume and filing columns\"); Part 6's RQ4 and RQ5; "
     "Part 10's T3.2 (HAR and GARCH(1,1) volatility baselines)",
     "no: the plan defines no literature effect's \"own past\"; the E3 row and T3.2 concern the study's and L5's own inputs. PR-2.2's kinds "
     "are the pre-registration's (PR-0.7 (5))."),
    ("S4", "Part 1.2 (\"one per signal kind, cross-sectional and market-wide: Part 10\"); Part 10 (\"Each floor is compared with the SESOI of its "
     "own kind (cross-sectional or market-wide; Part 1.2)\"); Part 6 (\"no monthly or index-level result reaches the daily single-stock "
     "setting unmarked\")",
     "no: the kinds are the pre-registration's (PR-0.7 (5)); a pooled statistic keeps its setting class by ruling Q1 of " + T_V13 + " (class 2 "
     "or 3), so it is marked; the floor comparison is PR-0.7 (3)'s, and a PES set beside a pooled arm decides nothing (PR-3.8)."),
    ("S9", "Part 1.2's E5 row (\"next-day single-stock returns of large capitalization stocks\") and \"the setting-distance order\"; Part 6's "
     "screen item \"survivorship\"",
     "no: v1.4's R4 sentence already holds the stated universe at class 0 and the screen's S3 grades survivorship, as the plan's screen "
     "item asks; no class, screen or order changes."),
    ("All", "Part 6's stopping rule (aligned to PR-0.7 (21) and (22)); Part 10 (\"L5's own file is written in Phase 2, with those results in "
     "hand\"); Part 4.2's phases; Part 13; Part 5 (L0), searched for signal kinds and setting classes (it states neither)",
     "no: no ruling changes when L5's pre-registration is written, the stopping rule or the phases, and the plan states the kinds nowhere "
     "but Part 1.2's and Part 10's two-kind sentences (S4's row)."),
]

AMBIGUITIES = [
    "**S3 names an index only** (C04). R1 lists \"(a stock, an index, a fund)\"; S3's text defines \"an index's own past\", as its question "
    + "(an index's realized variance) asked. A fund's or a portfolio's own past, and a stock's own realized variance used as a risk "
    + "predictor, are not addressed by S3's words. Line L1's catalog as re-edited read a fund's and a portfolio's own past as S3 reads an "
    + "index's (the L1 note v0.13, Part 5: \"an index's, a fund's or a portfolio's own past (its own lagged returns or prices, its own series "
    + "fed to a model, or technical signals from its own prices or volume ...)\"), and the Overtoad confirmed \"as applied\". Adding \"a fund's\" "
    + "or \"a portfolio's\" would put words in the ruling (lane V14's disposition of the same question for R1); left as the Text has it.",
    "**S2's \"a median\" and combinations** (C05). The item's question names \"a median (or a combination) over specifications\"; the Text "
    + "names a median only. A forecast combination over a source's specifications (hollstein-comb-dev-r2hm-21d, pap-conv-sr-d among S2's "
    + "twelve) is itself a specification whose predictors are those of the specifications it combines, so v1.4's \"a specification enters "
    + "every kind its predictors belong to\" already gives it every kind any of them belongs to. No text added.",
    "**PR-2.3's \"(kind k cross-sectional)\" beside S4** (C06, C07). PR-2.3 maps a mean of per-date cross-sectional ICs \"as the R2 of the "
    + "cross-sectionally demeaned target (kind k cross-sectional)\"; S4 makes Feng et al.'s three such effects enter own-ticker and "
    + "market-wide. Read as an exclusive assignment of kind, the parenthetical would contradict S4, and v1.4's own coding too (own-ticker "
    + "cells already held such R2s, which v1.2's C3-16 carries); read as naming the kind of target the R2 is of, both hold. No "
    + "reconciliation written (it would change a sentence no ruling touches); C07 names the market-wide case for L5's pre-registration.",
    "**C07 is DERIVED** (Part 9). The review may prefer Part 9 unchanged (brief item 5: \"change it only where a ruling requires\"); then "
    + "drop C07, and the log row's and the plan's Part 14.10's clauses on it.",
    "**Labels** (C03 to C07). v1.5 holds \"ruling S2 of " + T_V13 + "\" (PR-5.6: a horizon never stated), \"ruling S3 of " + T_V13 + "\" "
    + "and \"ruling S4 of " + T_V13 + "\" (PR-5.6) beside \"ruling S2 of " + T + "\", \"ruling S3 of " + T + "\" and \"ruling S4 of " + T + "\" "
    + "(PR-2.2, Part 9), and PR-5.2's grade S2 in the sentence on a median's specifications (\"S2 grades every specification the median is "
    + "taken over\"), a few lines from PR-2.2's \"ruling S2 of " + T + "\" on the same medians. The time stamps separate the rulings; a grade "
    + "is never written \"ruling\"; C03's clause names the distinction.",
    "**S4's \"index funds\"** (C06). Feng et al.'s pool is 80 US stocks and 21 ETFs (the item's words), read as index funds. A pool that mixes "
    + "stocks with funds that track no index, or with portfolios that are neither (RULINGS_NEEDED.txt's limit L9), is not addressed by S4's "
    + "words; L9 stays a limit (\"needed for no count\").",
    "**protocol_part5.md's class-0 coding** (N2). P5-1's Q6 bullet codes `us_large_cap_stocks` for \"S&P 500 constituents point in time, or "
    + "delistings included\", narrower than v1.4's R4 sentence that S9 confirms; it binds part 5 under v1.3 and yields by its line 18 (\"where "
    + "it seems to differ from v1.3, v1.3 governs\"). No text; the review may want the L1 note to say so where it cites P5-1.",
]


def cell(text: str) -> str:
    """One markdown table cell: whitespace runs (newlines included) collapsed, pipes escaped."""
    return norm(text).replace("|", "\\|")


def spelling_line() -> str:
    lines = SPELLING.read_text(encoding="utf-8").splitlines() if SPELLING.is_file() else []
    at = [i for i, ln in enumerate(lines) if ln.startswith("GATED tmp/reeval/v1_5/new_text.txt")]
    if at and at[0] + 1 < len(lines):
        return ("The American-spelling check on `new_text.txt` (`spelling_check.txt`, with a control that finds four British forms) reports "
                + lines[at[0] + 1].strip() + " (gated; files that quote v1.4's British text are listed there, not gated).")
    return "The American-spelling check runs on `new_text.txt` after this build (`spelling_check.txt`)."


def write_changes_md(num_report: dict, fidelity: dict) -> None:
    lines = [
        "# Pre-registration v1.5 DRAFT -- every change from v1.4",
        "",
        "Written 2026-12-13 (UTC) by the v1.5 drafter, lane D5's third run (brief `tmp/reeval/briefs/PREREG_V1_5_DRAFT.md`, with",
        "`PREREG_V1_5_DRAFT_RESTART.md` and `PREREG_V1_5_DRAFT_RESTART3.md`). v1.4 is",
        f"`{REEVAL}/preregistration_phase1.md`, sha256 `{V14_SHA256}` (frozen copy:",
        "`tmp/reeval/v1_5/frozen/prereg_v1_4.md`). The draft is `tmp/reeval/v1_5/preregistration_phase1_v1_5_DRAFT.md`; its",
        "exact byte diff from v1.4 is `tmp/reeval/v1_5/v1_4_to_v1_5_DRAFT.diff`.",
        "",
        "**How the draft was made, and what proves it.** `tmp/reeval/v1_5/build_draft.py` holds every change below as data (old",
        "text, new text, ruling, post hoc label, notes), requires each old text to occur exactly once, applies them in order,",
        "then undoes them in reverse order and requires the result to equal v1.4 byte for byte: no byte outside the listed",
        "spans moved, so v1.4's British spellings outside them are untouched (`build_report.json`: `inversion_gives_v1_4`).",
        "It derives each carried ruling's words from the frozen `RULINGS_NEEDED.txt` itself (sha256 `" + RULINGS_SHA256[:16] + "...`: S2's,",
        "S3's and S4's candidate A), drops only each Text's locator and final period, and requires each in the draft whole with",
        "its attribution and time, and absent from v1.4 (`fidelity_self_check`: " + str(len(fidelity)) + " rulings, all found). It checks",
        "that the log's two rows of " + T + " name the candidates carried and say that S1 and S9 need no text",
        "(`choice_check`), that S1's and S9's chosen candidates read \"Text: none needed\", that PR-2.2's kinds read R1, S3,",
        "the specification sentence, S2, S4 and the floors in that order, and that every number of every old span survives in",
        "its new span (`numbers_check`). The plan's changes are applied to the frozen plan v0.10 the same way (`plan_v0_11.md`).",
        spelling_line(),
        "",
        "**Rulings carried** (verbatim in `" + LOG_REL + "`, the two rows of " + T + "; the words",
        "from `" + RULINGS_REL + "`): S1 (\"Every part (Recommended)\"), S2 and S3 (\"Both as applied",
        "(Recommended)\"), S4 (\"Market-wide as well (Recommended)\") and S9 with lane K8's K8-4 (\"Both class 0 (Recommended)\").",
        "Each confirms line L1's re-edit as applied, so the catalog does not change. All post hoc (PR-0.5): asked at 04:21:13Z",
        "(the log's row) after line L1's catalog as re-edited (juniper-ml#2949) and its counts four ways had been read. These",
        "S1 to S4 and S9 are neither the items S1 to S10 of " + T_V13 + " that v1.3 and v1.4 carry (in PR-5.1 and",
        "PR-5.6) nor PR-5.2's grades S1 to S5 (COMMON_RULES_S9.md's naming note); each is cited with its time. v1.5 carries the texts",
        "of S2, S3 and S4 (candidate A of each) in PR-2.2 and nothing else that changes a rule: the header's bookkeeping (C01 to",
        "C03) is what the brief asks for, and C07 is a DERIVED carry item in Part 9 (below).",
        "",
        "**Documents cited below by role** (each role names one file):",
        "",
        "- \"the log\": `" + LOG_REL + "`; \"RULINGS_NEEDED.txt\": `" + RULINGS_REL + "`;",
        "- \"the plan\": `" + PLAN_REL + "` (v0.10, sha256 `" + PLAN_SHA256[:16] + "...`; its changes: `tmp/reeval/v1_5/plan_v0_11.md`);",
        "- \"the L1 note\": `" + NOTE_L1 + "` (v0.13);",
        "- \"protocol.md\" (section 1, the kinds and classes) and \"protocol_part5.md\" (P5-1): `" + REEVAL + "/l1/protocol.md`,",
        "  `" + REEVAL + "/l1/protocol_part5.md`;",
        "- \"lane K8\" (K8-n): `" + REEVAL + "/validation/l1-reedit-s8/lane-K8/findings.txt`;",
        "- \"lane V14\" (V14-n): `" + REEVAL + "/validation/prereg-v1_4-review/lane-V14/findings.txt`;",
        "- \"the catalog\": `" + REEVAL + "/l1/catalogue.json` (read-only: ids, kinds, metrics; no value);",
        "- \"the handoff\": `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_lmu-reeval-s8-prereg-v1-4-and-catalog-reedit-landed-rulings-confirmed-prereg-v1-5-and-l5-prereg-next.md`.",
        "",
        "## Changes by section and ruling",
        "",
        "| Section | Changes | Count | What |",
        "| --- | --- | --- | --- |",
        "| Header | C01, C02, C03 | 3 | version bookkeeping (brief item 4) |",
        "| PR-0.7 | none | 0 | unchanged: no ruling departs from the plan v0.10 (brief item 3; the departures table below) |",
        "| PR-2.2 | C04, C05, C06 | 3 | S3 (an index's own past), S2 (a median's kinds), S4 (a pooled statistic's kinds) |",
        "| Part 9 | C07 | 1 | C3-16's question widened to a market-wide median (DERIVED from S4; brief item 5) |",
        "| All | C01 to C07 | " + str(len(CHANGES)) + " | S2, S3 and S4 each carried once; S1 and S9 none (no text: rows N1 and N2); bookkeeping 3; DERIVED 1 |",
        "",
        "By ruling: S2 C05; S3 C04; S4 C06 (and C07, DERIVED); S1 and S9 none (N1, N2); bookkeeping C01 to C03.",
        "",
        "## The change table",
        "",
        "| Id | Section | Old text (v1.4) | New text (v1.5 draft) | Ruling | Post hoc | Adaptation, reconciliation or DERIVED notes |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for cid, section, old, new, ruling, post_hoc, notes in CHANGES:
        lines.append(f"| {cid} | {cell(section)} | {cell(old)} | {cell(new)} | {cell(ruling)} | {cell(post_hoc)} | {cell(notes)} |")
    for nid, section, ruling, why in NO_TEXT:
        lines.append(f"| {nid} | {cell(section)} | none | none | {cell(ruling)} | yes (confirmed; no text) | {cell(why)} |")
    lines += [
        "",
        "## Adaptations (every one; each only what joining needs)",
        "",
        "- **Locator prefixes dropped** (C04 to C06): each Text opens with where it goes (\"PR-2.2: \"); the prefix is placement, not",
        "  words to carry (lane D4 did the same for R1 to R4's texts: `tmp/reeval/v1_4/CHANGES.md`, its Adaptations).",
        "- **Final periods replaced** by each placement's attribution, \"(ruling Sn of " + T + ", post hoc: PR-0.5)\", then the kinds'",
        "  list's \"; \" separator. First letters kept lower case: each text joins the kinds' parenthesis mid-list, as R1's does.",
        "- **S3's internal semicolon kept** (C04): its second clause completes its first inside the list (\"... is not\").",
        "- **Placement** (C04 to C06): S3 after R1's attribution (it defines R1's \"an index's own past\"); S2 after v1.4's \"a",
        "  specification enters every kind its predictors belong to\" (its sibling); S4 after S2 (both say which kinds a statistic",
        "  enters), before the floors. v1.4's lines 428 to 430 are rewrapped as one paragraph (at most 118 columns, no attribution",
        "  broken), cut into three adjacent pieces so that each change's old text is v1.4's own bytes and no two overlap; they",
        "  hold no British form.",
        "- **C03's list join**: v1.4's last member's \"and in\" becomes \"in\" and the new member takes \", and in\".",
        "- **C07's placement**: a sentence of its own after Part 9's v1.2 paragraph, so that the paragraph \"Carried by v1.2\" keeps",
        "  its bytes and the widening's provenance (v1.5, after S4) is its own.",
        "",
        "## Reconciliations",
        "",
        "None was needed: no carried text contradicts a v1.4 sentence, so the texts are verbatim but for the adaptations above.",
        "Each was checked against every v1.4 sentence it touches (brief item 1), and none removes a route v1.4 keeps (lane V14's",
        "V14-1 lesson):",
        "",
        "1. **S3** against R1's own-ticker and market-wide sentence: S3 says what \"an index's own past\" is; it narrows R1's",
        "   own-ticker route for an index to its own lagged returns or prices and signals from its own prices or volume. A",
        "   realized variance used as a risk predictor of an index's return keeps v1.4's market-wide kind (\"predictors of the",
        "   market's or an index's return\"). v1.4 never said a realized variance is an index's own past. Routes left: the",
        "   market-wide kind, the cross-sectional kind, R1's own-ticker kind for a stock's and a fund's own past.",
        "2. **S2** against PR-2.2's \"One effect per source per (h, k): ... the median over its reported specifications if it",
        "   names no headline\", \"A source's median over its reported specifications is taken over the specifications' R2",
        "   values\" (ruling R5 of " + T_R12 + "), the registered-hypotheses sentence and PR-5.2's grade-S2 sentence (\"S2 grades",
        "   every specification the median is taken over\"): the median is still taken over all of the source's reported",
        "   specifications and graded on each; S2 says which kinds it enters. Routes left: a headline specification's counting,",
        "   a specification's own kinds.",
        "3. **S4** against the cross-sectional kind's definition (\"characteristics ranking stocks against one another on a",
        "   date\") and ruling Q1 of " + T_V13 + "'s farthest-class sentence: S4's \"enters own-ticker and market-wide\" carries no",
        "   \"only\" (candidate B's text had one), and v1.4's \"a specification enters every kind its predictors belong to\" stands",
        "   beside it, so a pooled statistic that ranks its members keeps the cross-sectional kind, as the catalog codes Feng et",
        "   al.'s three (all three kinds); Q1 still gives its class (farthest member: class 2 within a factor 2, 3 within 4).",
        "   Routes left: the cross-sectional kind, Q1's class, R1's kinds.",
        "",
        "## DERIVED texts (no candidate text; for the fidelity review)",
        "",
        "1. **C07** (Part 9): \"" + WIDENED + "\" The reason and the alternative are in C07's row: S4's",
        "   text puts the only market-wide effects whose mapped R2 is that of the cross-sectionally demeaned target (Feng et",
        "   al.'s three; the catalog, read-only) into market-wide medians, the question C3-16 carries for own-ticker medians.",
        "2. **C03's clause** \"" + OWNER_LABELS + "\" (header only), in the brief's words.",
        "",
        "No rule text is DERIVED: S1 and S9 need none (rows N1 and N2; the next section).",
        "",
        "## S1 and S9: no text (brief: \"check whether v1.4's words already say what each confirms ... Expect none\")",
        "",
    ]
    for nid, _sec, ruling, why in NO_TEXT:
        lines += [f"- **{nid}, {ruling}**: {why}", ""]
    lines += [
        "## Part 9 (brief item 5)",
        "",
        "Its carry items checked against S2 to S4. C3-16 (\"which value an own-ticker median takes for an effect whose mapped",
        "R2 is that of the cross-sectionally demeaned target, Wong et al.'s and Wolff and Echterling's among them, the value as",
        "mapped or that value multiplied by the target's idiosyncratic share ...; no cell's state moves through it\") stays true",
        "(own-ticker cells still hold such values: 19 effects in the catalog carry own-ticker and such a mapping) and is widened",
        "by C07 to the market-wide median, which S4 makes hold Feng et al.'s three. S2's twelve medians and combinations and S3's",
        "Guo and Savickas are R2s against the historical mean (no cross-sectional IC), so neither touches C3-16; S2 and S3 ask",
        "Part 9 for nothing else. Its T1.1 item (line L4) and the v1.1 paragraph (NF_h; J6's arm; P4 both ways) are untouched.",
        "No ruling asks Part 9 for a new item.",
        "",
        "## Ambiguities the rulings leave (for the fidelity review)",
        "",
    ]
    for i, text in enumerate(AMBIGUITIES, 1):
        lines.append(f"{i}. {text}")
    lines += [
        "",
        "## Departures from the plan (PR-0.7), checked ruling by ruling against plan v0.10 (brief item 3)",
        "",
        "| Ruling | Plan text checked | Departs? |",
        "| --- | --- | --- |",
    ]
    for rid, plan_text, verdict in DEPARTURES:
        lines.append(f"| {rid} | {cell(plan_text)} | {cell(verdict)} |")
    lines += [
        "",
        "None departs; PR-0.7 keeps (1) to (22), and the plan's Part 6 needs no alignment.",
        "",
        "## Numbers (brief item 6)",
        "",
        "No ruling moves a number. `build_draft.py` requires every number of each old span to survive in its new span; the only",
        "number an old span loses is C02's plan version (v0.10 to v0.11, bookkeeping). Numbers the new spans add are the ruling",
        "time (" + T + "), rule and item numbers (PR-0.5, S1 to S4, S9), version numbers and v1.4's sha256; the carried texts",
        "hold no digit. None restates or changes a v1.4 value. (`build_report.json`, `numbers_check`.)",
        "",
        "## Considered and left unchanged",
        "",
        "- Every sentence of v1.4 naming a version (searched: \"v1.\", \"v0.\", \"this version\", \"current version\", \"of record\"):",
        "  lines 6, 7 and 13 change (C01 to C03); line 8 (\"Plan of record ... (v0.5)\") and line 14 (\"Review record\": round 1)",
        "  stay as v1.1 to v1.4 left them; every other hit names v1.0, v1.1, v1.2 or v0.1 as history (PR-0.3, PR-0.4, PR-1.3's",
        "  v1.0 statistic, Part 9's \"Added by v1.1\" and \"Carried by v1.2\"). v1.4 holds no \"current version\" sentence.",
        "- PR-0.7: no new departure (above). PR-0.3's and PR-8.1's \"the sha256 of the version it was written against\": untouched.",
        "- PR-2.3 (the cross-sectional IC mapping, \"(kind k cross-sectional)\"): unchanged (AMBIGUITY 3).",
        "- PR-3.8's arms (\"the idiosyncratic arm for cross-sectional effects, the common arm for market-wide ones, each arm's floor",
        "  also reported against the PES_h,k of its kind, which decides nothing\"): unchanged; S4 adds effects to the market-wide",
        "  PES, which still decides nothing there.",
        "- PR-5.2 and PR-5.4: unchanged; S9 confirms, with no text, the coding PR-5.4 reads (the catalog keeps Fons et al. and",
        "  Martin and Wagner at class 0).",
        "- PR-1.2c's \"realised variance\" (a U3 target): untouched, its British form kept; S3's \"realized variance\" is a predictor.",
        "",
        "## Landing collateral (P8-2's lesson: present-tense statements the prefix finders miss)",
        "",
        "- The scripts: `tmp/reeval/v1_5/script_constants.txt` (the 14 that hold v1.4's sha256, their PREREG_SHA256 and",
        "  PREREG_VERSION lines and every line naming v1.4 or v1.3 as the version they check; the dated line-L1 scripts and the",
        "  build, each line naming v1.4 classified HISTORICAL or PRESENT).",
        "- The notes and the evidence directory: `tmp/reeval/v1_5/version_mentions.txt` (every line naming v1.4, or \"the",
        "  pre-registration's current version\", classified PRESENT or HISTORICAL with new text for each PRESENT line, and the",
        "  statements the rulings of " + T + " make stale, with the L1 note's v0.14 status and its landing entry).",
        "",
        "## Per-ruling fidelity records",
        "",
        "`build_report.json` holds, per change, the numbers lost (none but C02's v0.10) and added, and, per ruling, its words",
        "with whether they are in the draft, whole with their attribution and time, and absent from v1.4:",
        "",
        "| Ruling | In the draft | Whole with attribution and time | Absent from v1.4 |",
        "| --- | --- | --- | --- |",
    ]
    for rid, rec in fidelity.items():
        lines.append(f"| {rid} | {'yes' if rec['in_draft'] else 'NO'} | {'yes' if rec['whole_with_attribution'] else 'NO'} | "
                     f"{'yes' if not rec['in_v1_4'] else 'NO'} |")
    lost = {c: v["lost"] for c, v in num_report.items() if v["lost"]}
    lines += ["", f"Numbers lost per change: {json.dumps(lost)}.", ""]
    CHANGES_MD.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------------------------------------------------
# The plan's v0.11 changes forced by v1.5 and by juniper-ml#2949: (id, section, old, new, reason). Fill-ins the
# orchestrator makes at landing (tmp/reeval/s9/apply_plan_v0_11.py fills exactly these three, P01 to P05).
# ---------------------------------------------------------------------------------------------------------------------
PLAN_MD = HERE / "plan_v0_11.md"
PLAN_APPLIED = HERE / "plan_v0_11_APPLIED.md"
FILL_DATE = "{DATE}"
FILL_SHA = "{V1_5_SHA256}"
FILL_RECORD = "{V1_5_RECORD}"
PART_14_10 = (
    "### 14.10 The Phase-1 pre-registration v1.5 (v0.11, " + FILL_DATE + ")\n\n"
    + wrap(
        "`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.5, sha256 `" + FILL_SHA + "`, after a one-lane "
        "fidelity review (`" + FILL_RECORD + "`), replaces v1.4 (sha256 `" + V14_SHA256 + "`, Part 14.9), frozen as "
        "`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_4.md`. It carries the Overtoad's rulings of "
        + T + " logged in `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, asked after line L1's "
        "catalog had been re-edited to the rulings of " + T_V14 + " and checked by one lane (landed by juniper-ml#2949), with "
        "the candidate texts whose words it carries (`" + RULINGS_REL + "`, its items S1 to S4 and S9, not the "
        "pre-registration's rulings S1 to S10 of " + T_V13 + " nor PR-5.2's grades S1 to S5), each confirming the re-edit as "
        "applied: before any PES value, the sentences carrying the rulings of " + T_V14 + " reaching every catalog entry they "
        "describe, whatever part of line L1 cataloged it (S1), a median over a source's specifications entering every kind any "
        "of them belongs to (S2), an index's own past its own lagged returns or prices, or signals computed from its own prices "
        "or volume, a realized variance or volatility used as a risk predictor not (S3), and a statistic pooled over individual "
        "stocks and index funds, each member's own past its predictor, entering own-ticker and market-wide (S4); before any E5 "
        "verdict, Fons et al.'s and Martin and Wagner's universes a large-capitalization index's full membership over time, "
        "class 0 (S9). S2, S3 and S4 carry their candidate texts in its PR-2.2; S1 and S9 carry no text, its earlier words "
        "already saying what each confirms. Line L1's catalog does not change, the rulings having confirmed the re-edit as "
        "applied, and no count moves. Each is labeled post hoc where its PR-0.5 requires; none moves a number. It adds no "
        "departure from this plan (twenty-two in all, as Part 14.8 records). Its Part 9 widens the carry item C3-16 to a "
        "market-wide median, which holds Feng et al.'s three mean cross-sectional rank ICs by S4. The scripts that held "
        "v1.4's sha256 hold v1.5's from the same pull request.", "", "")
    + "\n"
)
P03_OLD = ("L1's parts 1 to 5 (Part 6; #2776, #2909, #2924, #2928, #2936; part 5, the bounded one, ended with the pre-registration's "
           "PR-5.6 NOT MET and the coverage stated as a limit, the L1 note v0.12)")
P03_NEW = ("L1's parts 1 to 5 and its catalog re-edited to the pre-registration's v1.4 (Part 6; #2776, #2909, #2924, #2928, #2936, "
           "#2949; part 5, the bounded one, ended with the pre-registration's PR-5.6 NOT MET and the coverage stated as a limit, "
           "and the re-edit, which the Overtoad confirmed as applied at " + T + " (Part 14.10), left that state unchanged; the L1 "
           "note v0.14)")
PLAN_CHANGES: list[tuple[str, str, str, str, str]] = [
    ("P01", "Status line (the version)", "**Status**: v0.10 -- the design of record", "**Status**: v0.11 -- the design of record",
     "v1.5 is recorded in a new Part 14.10 (as v1.4 moved the plan to v0.10)."),
    ("P02", "Status line (the pre-registration's versions)",
     "its v1.3, which carries the Overtoad's rulings of 2026-12-10, recorded (Part 14.8) and its v1.4, which carries the Overtoad's "
     "rulings of 2026-12-11, recorded (Part 14.9).",
     "its v1.3, which carries the Overtoad's rulings of 2026-12-10, recorded (Part 14.8), its v1.4, which carries the Overtoad's "
     "rulings of 2026-12-11, recorded (Part 14.9) and its v1.5, which carries the Overtoad's rulings of 2026-12-12, recorded (Part "
     "14.10).",
     "v1.5 recorded (brief: the status line, v0.11, Part 14.10)."),
    ("P03", "Status line (line L1's results on main: stale since juniper-ml#2949)", P03_OLD, P03_NEW,
     "Brief: v0.10's status line names the L1 note v0.12 and lists line L1's catalog re-edit as not yet run, both false since "
     "juniper-ml#2949 (squash dce0f7be) merged at 2026-12-12T04:37:34Z with the L1 note v0.13 (the session-8 handoff's Done table; "
     "COMMON_RULES_S9.md). The evidence README indexes the re-edit (its l1/ section: the catalog \"re-edited to those rulings on "
     "2026-12-12\", determinability.json's rulings_s8_counts_four_ways, prisma.json's accounting \"unchanged by the re-edit\"), so the "
     "sentence's \"each indexed in\" the README stays true with #2949 added. \"left that state unchanged\": determinability.json, "
     "rulings_s8_counts_four_ways.stopping_rule.unchanged_by_the_rulings (true); RULINGS_NEEDED.txt (\"PR-5.6's accounting is the "
     "same under every way\"). \"the L1 note v0.14\": the version the same landing gives the note (version_mentions.txt proposes "
     "it: the statements of the rulings of " + T + " as confirmed); if the landing keeps the note at v0.13, write v0.13. "
     "Part 6 is line L1's Part (the plan's headings checked: 5 L0, 5A LD, 6 L1, 7 L2, 8 L3, 9 L4, 10 L5, 11 S; 14.1 to 14.9, "
     "then 14.10)."),
    ("P04", "Status line (not yet run)",
     "Not yet run: LD's re-selection under the pre-registration's PR-4.6, L1's catalog re-edited to the pre-registration's v1.4, "
     "L2's part B,",
     "Not yet run: LD's re-selection under the pre-registration's PR-4.6, L2's part B,",
     "The re-edit has landed (P03; juniper-ml#2949), so it leaves the list. Nothing replaces it: v1.5 sets line L1 no further step "
     "(its rulings confirm the re-edit as applied; the session-8 handoff's item 1: \"No catalog re-edit follows\")."),
    ("P05", "Part 14.10 (new: v1.5 recorded)",
     "where its PR-0.5 requires; none moves a number. It adds no departure from this plan (twenty-two in all, as Part 14.8\n"
     "records). Its Part 9 is unchanged. The scripts that held v1.3's sha256 hold v1.4's from the same pull request.\n\n---\n\n"
     "## Appendix A",
     "where its PR-0.5 requires; none moves a number. It adds no departure from this plan (twenty-two in all, as Part 14.8\n"
     "records). Its Part 9 is unchanged. The scripts that held v1.3's sha256 hold v1.4's from the same pull request.\n\n"
     + PART_14_10 + "\n---\n\n## Appendix A",
     "Brief: a new Part 14.10 recording v1.5 in Part 14.9's style (no new departure; the scripts holding v1.4's sha256 hold v1.5's "
     "from the same pull request; the catalog unchanged, the rulings having confirmed the re-edit as applied); fill-ins at landing: "
     + FILL_DATE + ", " + FILL_SHA + ", " + FILL_RECORD + " (reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_5_record.md, "
     "as tmp/reeval/s9/apply_plan_v0_11.py fills it). \"frozen as validation/frozen/prereg_v1_4.md\" follows v1.2's to v1.4's freezing "
     "(the orchestrator confirms the path). Its Part 9 sentence follows the DRAFT's C07 (DERIVED): if the fidelity review drops C07, "
     "it reads \"Its Part 9 is unchanged.\" as Part 14.9's does. The old text starts two lines up so that it occurs once in v0.10 "
     "(Part 14.9's last sentences; Part 14.8 ends \"hold v1.3's from the same pull request\" too)."),
]
PLAN_CONSIDERED = [
    "Part 14.9's \"so line L1's catalog is re-edited to the rulings under v1.4 (C5-1 with F5-14 and F5-5 undone, R4 applied where F5-2 "
    + "kept class 0, and each ruling's text applied to like entries in every part)\": a record of v1.4's push, kept (the re-edit has since "
    + "landed, juniper-ml#2949: P03 and Part 14.10 say so), as Part 14.8's \"hold v1.3's from the same pull request\" was kept by v0.10.",
    "Part 1.2's \"one per signal kind, cross-sectional and market-wide: Part 10\" and Part 10's \"Each floor is compared with the SESOI of "
    + "its own kind (cross-sectional or market-wide; Part 1.2)\": S2 to S4 say which kinds a literature effect enters; the own-ticker kind "
    + "and the pooled-arm reading are the pre-registration's PR-0.7 (5) and (3).",
    "Part 6's \"no monthly or index-level result reaches the daily single-stock setting unmarked\": S4's pooled statistic keeps its setting "
    + "class (ruling Q1 of " + T_V13 + ": class 2 or 3), so it is marked; S3's realized-variance predictors stay market-wide, marked likewise.",
    "Part 6's screen items (\"look-ahead, survivorship, ...\") and its eligibility: S9 leaves survivorship to the screen's S3, as the item "
    + "names it; S1 sets no scope the plan states.",
    "Part 6's stopping rule (aligned to PR-0.7 (21) and (22)): unchanged by the rulings (determinability.json, "
    + "rulings_s8_counts_four_ways.stopping_rule.unchanged_by_the_rulings).",
    "Part 10's pre-registration paragraph (\"L5's own file is written in Phase 2, with those results in hand\") and Part 4.2's phases: "
    + "unchanged by any ruling.",
    "Part 13 (Q1 to Q7): the rulings of " + T + " resolve none of its questions (their items S1 to S4 and S9 are another list).",
    "The header's \"Adjacent arc (running concurrently)\" line and Part 4.3: the R1 to R5 arc has closed (juniper-ml#2942 and #2950, "
    + "2026-12-12: COMMON_RULES_S9.md), which no ruling and no juniper-ml#2949 change made stale; Part 4.3's fence still binds "
    + "(COMMON_RULES_S9.md). Left to the orchestrator; outside this change list.",
    "The pre-push lane P8's P8-5 suggestion (\"Not yet on main\" for the status line's \"Not yet run\" at v0.11): not adopted (the brief "
    + "keeps the plan's other text). L5's pre-registration has been drafted since 2026-12-12 (lane L5D, session 9), but no L5 run has "
    + "begun, so \"Not yet run: ... L5 (Part 10)\" stays true in the status line's own sense.",
    "Parts 14.6 to 14.9: records of v1.1 to v1.4, kept as written.",
]


def write_plan(plan: str, plan_applied: str) -> None:
    md = [
        "# Plan v0.11: the changes pre-registration v1.5 forces (draft, lane D5, third run)",
        "",
        "Written by the v1.5 drafter (brief `tmp/reeval/briefs/PREREG_V1_5_DRAFT.md`) by `tmp/reeval/v1_5/build_draft.py`. The",
        "plan is `" + PLAN_REL + "`, v0.10, sha256 `" + PLAN_SHA256 + "`",
        "(frozen copy `tmp/reeval/v1_5/frozen/plan_v0_10.md`). Each old text below occurs exactly once in v0.10 (the builder stops",
        "otherwise); the changes apply in order (P01 to P04 on the status line, P05 after Part 14.9), and undoing them gives v0.10",
        "back byte for byte (`build_report.json`, `plan`). `plan_v0_11_APPLIED.md` is v0.10 with them applied, the fill-ins",
        "unfilled: `" + FILL_DATE + "` (the landing date), `" + FILL_SHA + "` (v1.5's sha256) and `" + FILL_RECORD + "` (the fidelity",
        "review's record, `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_5_record.md`). The plan's Part numbering",
        "was checked first: Parts 1 to 13 with 5A, Part 14.1 to 14.9, Appendix A; Part 6 is line L1's, Part 10 line L5's, Part",
        "4.2 the phases. No ruling departs from the plan, so Part 6 needs no alignment. The whole plan was swept for sentences a",
        "ruling of " + T + " contradicts or juniper-ml#2949 made stale (searched: \"re-edit\", \"v0.1\", \"v0.9\", \"L1 note\", \"not",
        "yet\", \"is to \", \"listed for\", \"for the Overtoad\", \"awaiting\", \"open for\", \"to be ruled\", \"catalog\", \"signal kind\",",
        "\"own-ticker\", \"market-wide\", \"own past\", \"median over\", \"of its own kind\"): only the status line's two statements (P03, P04)",
        "are stale; the closing list gives every other hit. Nothing else in the plan changes.",
        "",
    ]
    for pid, section, old, new, reason in PLAN_CHANGES:
        md += [f"## {pid} -- {section}", "", f"Why: {reason}", "", "Old (v0.10):", "", "```text", old.rstrip("\n"), "```", "",
               "New (v0.11):", "", "```text", new.rstrip("\n"), "```", ""]
    md += ["## Considered and left unchanged (every plan sentence checked against S1 to S4, S9 and juniper-ml#2949)", ""]
    md += ["- " + c for c in PLAN_CONSIDERED]
    md += [""]
    PLAN_MD.write_text("\n".join(md), encoding="utf-8")
    PLAN_APPLIED.write_text(plan_applied, encoding="utf-8")
    # The orchestrator's applier reads plan_v0_11.md's sections and blocks: check that they parse back to PLAN_CHANGES.
    section = re.compile(r"^## (P\d\d) -- .*?$(.*?)(?=^## (?:P\d\d -- |Considered)|\Z)", re.S | re.M)
    block = re.compile(r"```text\n(.*?)\n```", re.S)
    parsed = [(m.group(1), block.findall(m.group(2))) for m in section.finditer(PLAN_MD.read_text(encoding="utf-8"))]
    if [p for p, _ in parsed] != [c[0] for c in PLAN_CHANGES]:
        raise SystemExit(f"plan_v0_11.md sections parse as {[p for p, _ in parsed]}")
    text = plan
    for (pid, blocks), change in zip(parsed, PLAN_CHANGES):
        if len(blocks) != 2 or blocks[0] != change[2].rstrip("\n") or blocks[1] != change[3].rstrip("\n"):
            raise SystemExit(f"{pid}: its text blocks do not parse back to the change list")
        if text.count(blocks[0]) != 1:
            raise SystemExit(f"{pid}: its old block occurs {text.count(blocks[0])} times in the plan as changed so far")
        text = text.replace(blocks[0], blocks[1])
    if text != plan_applied:
        raise SystemExit("plan_v0_11.md's blocks, applied as the landing applies them, do not give plan_v0_11_APPLIED.md")


LOG_ROW = HERE / "log_row.txt"
LOG_ROW_TEXT = (
    "| {DATE} (push) | v1.5 | **v1.5 pushed** as a signed commit after a one-lane fidelity review (`{V1_5_RECORD}`, its files in "
    "`{V1_5_REVIEW_DIR}`); sha256 `{V1_5_SHA256}`, which replaces v1.4's in `preregistration_phase1.sha256` (v1.4's stays in this log's "
    "v1.4 row; v1.4 is frozen as `validation/frozen/prereg_v1_4.md`). It carries every ruling of " + T + " (PR-0.5), each confirming "
    "line L1's catalog re-edit as applied, in the words of the candidate texts ruled on (`validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`: "
    "S2's, S3's and S4's candidate A), each in PR-2.2's definition of the signal kinds, after R1's sentence of " + T_V14 + " and beside "
    "\"a specification enters every kind its predictors belong to\": an index's own past is its own lagged returns or prices, or signals "
    "computed from its own prices or volume, a realized variance or volatility used as a risk predictor not (S3); a median over a source's "
    "specifications enters every kind any of them belongs to (S2); and a statistic pooled over individual stocks and index funds, each "
    "member's own past its predictor, enters own-ticker and market-wide (S4). S1 (the sentences carrying the rulings of " + T_V14 + " reach "
    "every catalog entry they describe, whatever part of line L1 cataloged it) and S9 (Fons et al.'s and Martin and Wagner's universes are "
    "a large-capitalization index's full membership over time, class 0) carry no text, v1.4's words already saying what each confirms. "
    "These S1 to S4 and S9 are neither the rulings S1 to S10 of " + T_V13 + " nor PR-5.2's grades S1 to S5; each is cited with its time. "
    "No reconciliation was needed: S4's \"enters\" excludes no kind, so a pooled statistic that ranks its members keeps the "
    "cross-sectional kind, and S3 leaves an index's realized-variance predictor market-wide. Part 9 gains one sentence, derived from S4 "
    "and labeled with it: C3-16's question (which value a median takes for an effect whose mapped R2 is that of the cross-sectionally "
    "demeaned target) also concerns a market-wide median, which holds Feng et al.'s three mean cross-sectional rank ICs, the only such "
    "market-wide effects in line L1's catalog. PR-0.7 is unchanged: no ruling departs from the plan (its v0.10, checked ruling by ruling). "
    "Line L1's catalog does not change, and no number moves. Each is labeled post hoc where PR-0.5 requires. The scripts that held v1.4's "
    "sha256 ({N_SCRIPTS}, re-grepped at landing) hold v1.5's from the same pull request (PR-0.3), and each one's own check accepts v1.5 "
    "and refuses v1.4, but one, which records the pre-registration without enforcing it, records the mismatch "
    "(`{V1_5_REVIEW_DIR}landing/prove_checks.json`); the 14 changed in 14 sha256 constants, 11 version constants, 12 header and comment "
    "lines that name the version (the two that list the departures keep (22) as their last) and two refusal texts that named v1.4; the "
    "twelve dated line-L1 scripts of parts 4 and 5 and of the catalog re-edit hold no sha256: ten call "
    "`util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py`'s `check_prereg`, part 4's library "
    "`util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_common.py` is imported only by scripts that do, and part 5's snapshot builder runs line "
    "L1's build in process, which does; the outputs they wrote before it keep the sha256 they recorded, as computed (PR-8.1), and the 16 "
    "lines of the re-edit's two scripts and the build that name v1.4 stay true as written (`{V1_5_REVIEW_DIR}drafter/script_constants.txt`, "
    "part B). | Read before it: everything the v1.4 row lists; line L1's catalog re-edited to the rulings of " + T_V14 + " (juniper-ml#2949) "
    "and its counts four ways (`l1/determinability.json`, `rulings_s8_counts_four_ways`: PES_h,k determinable in 24 of 24 cells as part 5 "
    "delivered the catalog, 20 as its result review edited it, 24 with the rulings at part 5's scope and 24 with like entries in every "
    "part, every one at class 2; PR-5.4 holding one value at h 1 and 2 (Fons et al.), one at h 3, 5 and 10 (Wolff and Echterling, its "
    "one-sided lower bound above 0), two from two groups at h 21 and 42 and one at h 63; the stopping rule's accounting unchanged by the "
    "rulings), lane K8's one-lane check of the re-edit (`validation/l1-reedit-s8/`: 47 of 48 sampled decisions agreeing) and the "
    "scenarios behind each candidate (`validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt`: counts, and the single-source values "
    "`l1/determinability.json` lists per cell; no median across sources and no SESOI comparison). No PES value or E5 verdict had been "
    "computed, and no study cell beyond those the v1.1 row lists. {REEDIT_STATUS} |"
)
LOG_ROW_PREAMBLE = (
    "Draft of the log's push row for v1.5 (reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md), in the\n"
    "style of v1.4's \"2026-12-12 (push)\" row. Fill-ins: {DATE}, {V1_5_SHA256}, {N_SCRIPTS} (14 expected: script_constants.txt),\n"
    "{V1_5_RECORD} and {V1_5_REVIEW_DIR} (validation/prereg_v1_5_record.md and validation/prereg-v1_5-review/, as\n"
    "tmp/reeval/s9/log_row.py fills them), and {REEDIT_STATUS}, the sentence on what started under v1.4 before the push. No\n"
    "catalog re-edit follows v1.5 (its rulings confirm the re-edit as applied), so the sentence concerns line L5's\n"
    "pre-registration drafting (lane L5D, launched at about 2026-12-12T15:35Z under v1.4: the running log), for example \"Line\n"
    "L5's pre-registration drafting (lane L5D) started at about 2026-12-12T15:35Z under v1.4, before this push; it computes no\n"
    "SESOI or PES value, and the orchestrator had read none of its drafts when v1.5 was pushed.\", or the words that say what\n"
    "was read. The row is one line (a markdown table cell never contains a newline). If the fidelity review changes a\n"
    "carried text, drops the Part 9 sentence (CHANGES.md, C07) or adds a departure (23), the clauses naming it change with\n"
    "it. Every count and value it names was checked against its file (CHECKS below).\n\n"
)
LOG_ROW_CHECKS = (
    "CHECKS (each claim of the row, and where it was verified, 2026-12-13):\n"
    "- the carried rulings and their candidates: CHANGES.md's table (C04 to C06; N1 and N2 for S1 and S9); the log's two rows of\n"
    "  " + T + " (\"Every part (Recommended)\", \"Both as applied (Recommended)\" for S2 and S3, \"Market-wide as well\n"
    "  (Recommended)\" for S4, \"Both class 0 (Recommended)\" for S9; \"No text is needed\"; \"The texts of S2, S3 and S4 change in\n"
    "  v1.5; S9 needs none\": build_report.json choice_check); RULINGS_NEEDED.txt's S1 and S9 candidate A (\"Text: none needed\");\n"
    "- \"No reconciliation was needed\", S1's and S9's \"already v1.4's\": CHANGES.md (\"Reconciliations\", \"S1 and S9: no text\");\n"
    "- the Part 9 sentence and \"the only such market-wide effects\": CHANGES.md, C07; a read-only pass over l1/catalogue.json (ids,\n"
    "  kinds and metrics; no value): of the 35 effects whose mapping carries r2_raw_return_equivalent or whose metric is a hit rate\n"
    "  on a demeaned target, exactly 3 carry market-wide: feng-ta-rankic-5d, -10d and -20d (tmp/reeval/v1_5/cat_cs_effects.py);\n"
    "- \"PR-0.7 is unchanged\": CHANGES.md's departures table (plan v0.10, ruling by ruling); \"no number moves\": build_report.json\n"
    "  numbers_check; \"Line L1's catalog does not change\": the log's rows (\"the catalog does not change\");\n"
    "- the scripts: 14 hold v1.4's sha256 (a grep of util/ad-hoc/*.py, util/*.py, tests/*.py and scripts/ on 2026-12-13); 14 sha256\n"
    "  constants, 11 version constants, 12 header and comment lines and 2 refusal texts (script_constants.txt part A; the two\n"
    "  departure-listing headers add no departure); \"ten call check_prereg\": part4_edits, part4_tools, review4_edits,\n"
    "  review4_scenarios, part5_edits, part5_tools, review5_edits, review5_scenarios, rulings_edits and rulings_scenarios each call it\n"
    "  (a grep); part4_common calls none and is imported by the build and the tools; part5_snapshot_build runs\n"
    "  util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py in process (its main), which calls it (line 2091); \"the 16 lines\": rulings_edits\n"
    "  10 (two of them the archive path prereg-v1_4-rulings), rulings_scenarios 2, the build 4 (script_constants.txt part B);\n"
    "- \"24 of 24 ... 20 ... 24 ... 24, every one at class 2\": l1/determinability.json, rulings_s8_counts_four_ways.determinable_cells\n"
    "  {i 24, ii 20, iii 24, iv 24} and rows.iv (24 cells, each \"class 2 (effects, groups)\"); the PR-5.4 rows: rows.iv, \"PR-5.4 h n\"\n"
    "  (h 1 and 2 one value, h 3, 5 and 10 one value with its lower bound above 0, h 21 and 42 two values from two groups, h 63 one);\n"
    "  \"the stopping rule's accounting unchanged\": stopping_rule.unchanged_by_the_rulings true; checks all true;\n"
    "- \"47 of 48 sampled decisions agreeing\": validation/l1-reedit-s8/lane-K8/findings.txt (\"SAMPLE AGREEMENT WITH E8: 47 of 48\");\n"
    "- \"No PES value or E5 verdict had been computed, and no study cell beyond those the v1.1 row lists\": the log's two rows of\n"
    "  " + T + " (\"No PES value or E5 verdict had been computed\"); tmp/reeval/RUNNING_LOG.md from v1.4's merge\n"
    "  (2026-12-12T03:32:59Z) to the third run's start lists the re-edit (literature), its check, the rulings, the handoff and its\n"
    "  validation, session 9's helpers and briefs, and lanes D5 (this drafter) and L5D (which computes no SESOI or PES value);\n"
    "- disclosed by this drafter: reading determinability.json's rows.iv for the counts above displayed the PR-5.4 rows' listed\n"
    "  single-source values (Fons et al.'s, Wolff and Echterling's, Martin and Wagner's, Wong et al.'s); none was used, combined or\n"
    "  compared, and no SESOI or m_u was read.\n"
)


def write_log_row() -> None:
    if "\n" in LOG_ROW_TEXT or not LOG_ROW_TEXT.startswith("| {DATE} (push) | v1.5 |") or not LOG_ROW_TEXT.endswith(" |"):
        raise SystemExit("the log row is not one table row")
    fills = set(re.findall(r"\{[A-Z0-9_]+\}", LOG_ROW_TEXT))
    allowed = {"{DATE}", "{V1_5_SHA256}", "{N_SCRIPTS}", "{V1_5_RECORD}", "{V1_5_REVIEW_DIR}", "{REEDIT_STATUS}"}
    if not fills <= allowed:
        raise SystemExit(f"the log row holds fill-ins the landing does not fill: {sorted(fills - allowed)}")
    if LOG_ROW_TEXT.count(" | ") - LOG_ROW_TEXT.count("\\|") != 3:
        raise SystemExit("the log row does not hold four cells")
    LOG_ROW.write_text(LOG_ROW_PREAMBLE + LOG_ROW_TEXT + "\n\n" + LOG_ROW_CHECKS, encoding="utf-8")


NEW_TEXT = HERE / "new_text.txt"
SCRIPT_EDITS = HERE / "script_edits.json"
MENTIONS = HERE / "version_mentions.json"
MENTIONS_TXT = HERE / "version_mentions.txt"


def write_new_text(diff_lines: list[str]) -> int:
    """Every new or changed line (the draft, the plan, the log row, the scripts, the notes), for the spelling check."""
    added = [ln[1:].rstrip("\n") for ln in diff_lines if ln.startswith("+") and not ln.startswith("+++")]
    nt = ["# new_text.txt -- every new or changed line (v1.5 draft, plan v0.11 changes, log row, script texts, version-mention and",
          "# stale-statement texts, the L1 note's landing entry)", "", "## The draft's added lines (diff from v1.4)", ""]
    nt += added + ["", "## The plan's new texts", ""]
    for pid, _s, old, new, _r in PLAN_CHANGES:
        old_lines = set(old.splitlines())
        nt += [f"[{pid}]"] + [ln for ln in new.splitlines() if ln not in old_lines] + [""]
    nt += ["## The log row", "", LOG_ROW_TEXT, ""]
    if SCRIPT_EDITS.is_file():
        se = json.loads(SCRIPT_EDITS.read_text(encoding="utf-8"))
        nt += ["## The scripts' new texts (script_constants.txt)", ""] + [f"{e['path']}: {e['new']}" for e in se.get("edits", [])] + [""]
    if MENTIONS.is_file():
        mj = json.loads(MENTIONS.read_text(encoding="utf-8"))
        nt += ["## The version mentions' and the stale statements' new texts (version_mentions.txt)", ""]
        for kind in ("present", "extend", "stale"):
            for e in mj["entries"][kind]:
                for pr in e["pairs"]:
                    nt.append(f"{e['path']}:{pr['line']} ({kind}): {pr['new']}")
        nt.append("")
    if MENTIONS_TXT.is_file():
        census = MENTIONS_TXT.read_text(encoding="utf-8")
        i = census.find("### Landing edits, {DATE} (session 9)")
        j = census.find("Every mention, by file")
        if i >= 0 and j > i:
            nt += ["## The L1 note's proposed Validation-record entry (version_mentions.txt)", "", census[i:j].rstrip(), ""]
    NEW_TEXT.write_text("\n".join(nt) + "\n", encoding="utf-8")
    return len(added)


def main() -> int:
    s1 = stage1()
    write_changes_md(s1["num_report"], s1["fidelity"])
    write_log_row()
    plan = PLAN.read_text(encoding="utf-8")
    plan_applied = apply_changes(plan, PLAN_CHANGES, "plan")
    write_plan(plan, plan_applied)
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    report["plan"] = {"changes": len(PLAN_CHANGES), "inversion_gives_v0_10": True, "applied_sha256": sha256_bytes(PLAN_APPLIED.read_bytes()),
                      "parsed_back_by_the_landing_regexes": True}
    report["new_text"] = {"path": "tmp/reeval/v1_5/new_text.txt", "draft_added_lines": write_new_text(s1["diff_lines"]),
                          "sha256": sha256_bytes(NEW_TEXT.read_bytes())}
    report["log_row_sha256"] = sha256_bytes(LOG_ROW.read_bytes())
    report["changes_md_sha256"] = sha256_bytes(CHANGES_MD.read_bytes())
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    r = s1["report"]
    print(json.dumps({"changes": r["changes"], "inversion": r["inversion_gives_v1_4"], "choice": r["choice_check"],
                      "fidelity": {k: v["whole_with_attribution"] for k, v in r["fidelity_self_check"].items()},
                      "numbers_moved": r["numbers_check"]["moved"], "draft_sha256": r["draft"]["sha256"], "lines": r["draft"]["lines"],
                      "longest_new_body_line": r["long_body_lines"]["longest_new_body_line"], "diff_added": r["diff_added_lines"],
                      "diff_removed": r["diff_removed_lines"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
