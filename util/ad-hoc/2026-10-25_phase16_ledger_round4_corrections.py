#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-25
# Status      : ad-hoc — one review round's correction pass; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Round 4's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``45f3281f``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 4's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-25_validator_reports_phase16_port_round4.md``). Every
figure, quote and source line was re-derived by the orchestrator before use: the twenty freezes Phases 10 to 14's
Consensus records cite, which of them exist on this host, that none is on any ref and Phases 10 and 11's eleven are
on reflogs alone (``git rev-list --all`` and ``--reflog``), the reflogs' rebase entries and dates, that ``b2375a51``
and ``da08f639`` hold their phases' other freezes, that GitHub has none of them, the default gc configuration,
canopy's reflog entries for A6's four reflog-only commits, the legs' run directory, ``/tmp``'s tmpfiles age and the
launcher's ``down``, the ledger's Who lines for Phases 12, 13 and 15, the cleanup procedure's Steps 2, 10 and 14,
the parent's A2, A6, O2 and Lane A queue, Lane 12-R2A's handler-gate check (the evidence README and the 10-10 round-2
report), the renderer lines The cost cites, the port README's table shape, the archive record's counts by a replay
of each round's selection, round 1's listing sets, round 3's not-taken proposals, and ``main``'s commits since
``f694a450`` at ``d64ffcec`` and ``f823b0b7``.

Not part of this pass: the CodeQL fixer's docstring (Lane 16P-R4A's NIT 5), round 4's archived probes and report
archive (with the hand edit to ``…_r4_b_p10_precommit_generic.py`` that the ``detect-private-key`` hook required, which
the records below describe), the SUPERSEDED banner on ``prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-round4-next.md``
(a file ``45f3281f`` does not hold), and the two local refs ``provenance/canopy-e2e-phase10-freezes`` and
``provenance/canopy-e2e-phase11-freezes``, created on 2026-10-25 before this pass was written. Run from the
juniper-ml worktree root on a tree whose files equal ``45f3281f``'s:

    python3 util/ad-hoc/2026-10-25_phase16_ledger_round4_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H_1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
H_1021 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md"
H_PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
PORT_README = "reports/e2e-canopy-2026-09-02/phase16-port/README.md"
ARCHIVE_RUNS = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"

SUBS = [
    # ==== The live checks. Lanes 16P-R4A NIT 3 and 16P-R4B NIT 3: the paragraph round 3's insertion left ragged.
    (
        LEDGER,
        """The merge's checks ran on 2026-10-10 between 06:01 and 07:38 CDT on the Linux host (16 cores); the two runs the
review added ran at 08:32–09:04 (below). Each run's `uptime` was read before
and after it; for the merge's checks those 1-minute load averages ranged 2.1–5.6, and the review's parent census
read 6.61 after (below). Two readings taken by hand during census run 1, at about 06:12 while the demo legs trained,
were 6.14 and 6.45 (`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md`). A virus scan (`clamscan`) ran
throughout, beside
other sessions' work.""",
        """The merge's checks ran on 2026-10-10 between 06:01 and 07:38 CDT on the Linux host (16 cores); the two runs the
review added ran at 08:32–09:04 (below). Each run's `uptime` was read before and after it; for the merge's checks
those 1-minute load averages ranged 2.1–5.6, and the review's parent census read 6.61 after (below). Two readings
taken by hand during census run 1, at about 06:12 while the demo legs trained, were 6.14 and 6.45
(`reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md`). A virus scan (`clamscan`) ran throughout, beside other
sessions' work.""",
    ),
    # ==== Instruments. Lane 16P-R4B NIT 1: the marker's date and the text it marks; Lane 16P-R4A NIT 3: re-flow.
    (
        LEDGER,
        """    still reads "unmodified" (53) or "modified 2026-10-10 only for CodeQL" (17); the marker carries the script's date,
    2026-10-24 (round 3, Lane 16P-R3A). `--reverse` prints a probe as archived on
    2026-10-10, that day's CodeQL edits included for those 17 (recorded in
    `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py`). `--self-test` checks both forms, a trailing `/`, the
    marker and import lines, a refusal and the round trip.""",
        """    still reads "unmodified" (53) or "modified 2026-10-10 only for CodeQL" (17). The marker reads "Rewritten
    2026-10-24", the script's date (round 3, Lane 16P-R3A); the text it marks is the second version's, of 2026-10-25
    (round 4, Lane 16P-R4B). `--reverse` prints a probe as archived on 2026-10-10, that day's CodeQL edits included
    for those 17 (recorded in `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py`). `--self-test` checks both
    forms, a trailing `/`, the marker and import lines, a refusal and the round trip.""",
    ),
    # Lane 16P-R4A NIT 5 (the header records a deleted line's text, not its place), MINOR 2 (the excludes' reach) and
    # MINOR 3 (round 1's listings).
    (
        LEDGER,
        """      (`import sys, pathlib, re`, read from the lane's scratch); its header now names it (round 3, Lane 16P-R3A).
    - Round 1's probes were archived again from the lanes' scratch and fixed again by its second version, and round
      2's needed its unused-local rule. The archiver gained `--exclude`, for a lane's extractions, reconstructions and
      controls, which no blob listing can recognise. `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`
      records each round's run: its lanes, listings, excludes and counts (round 3, Lane 16P-R3A).""",
        """      (`import sys, pathlib, re`, read from the lane's scratch); its header now names it (round 3, Lane 16P-R3A). A
      line the drop leaves empty is deleted, and the header gives its text, not its position (round 4, Lane
      16P-R4A); round 4's one such line, `import re` in `…_r4_b_p16_g5_forms.py`, was its import block's first.
    - Round 1's probes were archived again from the lanes' scratch and fixed again by its second version, and round
      2's needed its unused-local rule. The archiver gained `--exclude`, for a lane's reconstructions and controls and
      its extractions of commits no blob listing covers. The runs also used it on whole extraction trees of listed
      commits, so most excluded files are copies the listings would have recognised: 15,243 of round 2's 15,294 and
      18,365 of round 3's 18,463 (round 4, Lane 16P-R4A).
    - `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` records each round's run: its lanes,
      excludes and counts, and its blob listings from round 2 on. Round 1's were not recorded; round 2's set
      reproduces its counts (round 4, Lane 16P-R4A).""",
    ),
    # ==== What this phase cannot support. Lane 16P-R4B NIT 4: the renderer lines The cost cites.
    (
        LEDGER,
        """  4.2.0's `dash_renderer.dev.js:3027` and `:3113-3136`, and the parent's watchdog-only recovery, behind the 7.1 s
  deduction, on its `:925-937`, `:987-998` and `:1363-1449`. The renderer of dash 4.4.1, which canopy's lock ships,
  was not read.""",
        """  4.2.0's `dash_renderer.dev.js:3027` and `:3113-3136`, and the parent's watchdog-only recovery, behind the 7.1 s
  deduction, on its `:925-937` (called at `:966`, `:970`, `:979` and `:983`), `:987-998` and `:1363-1449`, with
  `:1038` and `:1113`, the websocket transport's releases, which canopy never takes (round 4, Lane 16P-R4B). The
  renderer of dash 4.4.1, which canopy's lock ships, was not read.""",
    ),
    # Lane 16P-R4B MINOR 6: Lane 12-R2A's handler-gate check, on which the demo legs' periods rest.
    (
        LEDGER,
        """- **The 2026-10-10 lanes' own re-runs.** The 39 clientside-function hashes behind `:8052`'s pacer identity, the
  route's 12–686 ms and 0.7–2.1 s, and item 25's scratch-app T-apply check are carried as the 10-10 review recorded
  them. This phase's rounds did not repeat them: round 1's Lane 16P-A confirmed only the hashes' count, a hash needing
  a built canopy app (round 3, Lane 16P-R3B).""",
        """- **The 2026-10-10 lanes' own re-runs.** The 39 clientside-function hashes behind `:8052`'s pacer identity, the
  route's 12–686 ms and 0.7–2.1 s, the demo legs' full-history classification against canopy's handler gate (0 of
  the merge's 80 requests and 0 of the parent's 55 disagree; Lane 12-R2A), on which their 9.5 s and 13.4 s rest, and
  item 25's scratch-app T-apply check are carried as the 10-10 review recorded them. This phase's rounds did not
  repeat them: round 1's Lane 16P-A confirmed only the hashes' count, a hash needing a built canopy app (rounds 3 and
  4, Lanes 16P-R3B and 16P-R4B).""",
    ),
    # ==== Consensus record. Lane 16P-R4A NIT 6: round 3's credit and its Not taken line; then round 4's record.
    (
        LEDGER,
        """    - item 35's environments and cascor venue; the new handoff's drive list, landing recipe, order and cleanup; the
      2026-10-21 handoff's landing order; and O18's F-CANOPY-019 half in the parent and the new handoff (Lane
      16P-R3B);
    - the dissent figures' source, round 2's archive dates and counts, and wording (both lanes).
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 3 changed owed actions** (the provenance refs O2 decides, the 2026-10-21 handoff's item 9 and landing
    order, and item 35's environments), so §4 of the consensus procedure requires round 4.""",
        """    - item 35's environments and cascor venue; the new handoff's drive list (with Lane 16P-R3A's MINOR 3), landing
      recipe, order and cleanup; the 2026-10-21 handoff's landing order; and O18's F-CANOPY-019 half in the parent and
      the new handoff (Lane 16P-R3B);
    - the dissent figures' source, round 2's archive dates and counts, and wording (both lanes).
  - **Not taken** (listed in round 4, Lane 16P-R4A): Lane 16P-R3B's MINOR 11 for the replay's sampling medians, which
    round 1's Lane 16P-A had re-run; Lane 16P-R3A's NIT 7, on two of round 2's pass comments, which are a record and
    stand; its MINOR 5's second date on the G5 marker, answered in the text instead; and its NIT 8 for one
    paragraph, re-flowed in round 4.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 3 changed owed actions** (the provenance refs O2 decides, the 2026-10-21 handoff's item 9 and landing
    order, and item 35's environments), so §4 of the consensus procedure requires round 4.
- **Round 4** (2026-10-25): two lanes on the frozen local commit `45f3281f`, briefed on round 3's pass and tool
  changes only (`reports/e2e-canopy-2026-09-02/drafts/lane16PR4_common_brief.md` and
  `lane16PR4{A,B}_phase16_port_brief.md`). The reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-25_validator_reports_phase16_port_round4.md`.
  - **Lane 16P-R4A** (replay and re-derivation of round 3's pass and tools): SOUND-WITH-FIXES, three MINORs and six
    NITs. The pass replays byte for byte, every figure it adds re-derives, and round 3's 40 probes rebuild exactly
    from their sources.
  - **Lane 16P-R4B** (adversarial on round 3's changes, the provenance refs and the landing): SOUND-WITH-FIXES, two
    MAJORs, seven MINORs and ten NITs. Round 3 was answered, in full or in part, but for one NIT left as a record.
  - Their own probes are archived as `util/ad-hoc/2026-10-25_phase16_r4_{a,b}_*.py` (46 files: 21 and 25), and the 2
    CodeQL alerts the prescreen predicted on them are fixed by the fixer's `--round r4`. One more edit, by hand and
    recorded in its header: `…_r4_b_p10_precommit_generic.py` re-implements the `detect-private-key` hook, so it held
    the hook's ten marker strings whole, and the hook refused it; each is now split by `+`, with its value unchanged
    (`probe_archive_runs.md`).
  - **What round 4 changed** (`util/ad-hoc/2026-10-25_phase16_ledger_round4_corrections.py`, with the fixer's
    docstring outside it; each re-derived by the orchestrator before it was applied):
    - the cited freezes O2 decides. The parent's § Context A6 now lists the holders of Phases 10 to 14's too, and
      says that `gc` threatens every reflog-only row. Phases 10 and 11's eleven had been on reflogs alone since their
      branches were rebased onto `main`, and git's default 30-day expiry reached them from 2026-11-03; two local
      refs, `provenance/canopy-e2e-phase10-freezes` and `provenance/canopy-e2e-phase11-freezes`, hold them since
      2026-10-25. canopy's four reflog-only commits are past that expiry and have no hold. O2 names Phases 9 to 16,
      and A2 no longer rebases a branch whose freezes are cited (Lane 16P-R4B's MAJOR 1 and MINOR 3);
    - item 29's legs and order: the legs' pid files aged out of `/tmp`, so the launcher's `down` cannot stop them and
      the reaper's pid-file key no longer protects them, and the canopy verify worktrees they serve from now wait on
      item 35 with them (Lane 16P-R4B's MAJOR 2 and MINOR 4);
    - the port README's file table, a row of which round 3's pass split (both lanes);
    - the archive record: the excludes' reach, round 1's listings and round 3's total (Lane 16P-R4A, with Lane
      16P-R4B);
    - the 2026-10-21 handoff's item 9, which still sent Phase 15's branch through the procedure's branch delete; the
      parent's Lane A queue; and the new handoff's cleanup, landing recipe and item 35 (Lane 16P-R4B);
    - "What this phase cannot support": the renderer's lines and Lane 12-R2A's re-run (Lane 16P-R4B);
    - round 3's record, its Not taken line and a credit (Lane 16P-R4A), and wording (both lanes).
  - **Not taken:** Lane 16P-R4A's NIT 5 in its proposed form, a line number in the fixer's header. The fixer's
    docstring now states what the header records instead, and round 4's one deleted import line was its import
    block's first.
  - **Unresolved dissent.** Unchanged: F-CANOPY-067's (Phase 13, Lane 13-B), as round 2's record states it.
  - **Round 4 changed owed actions** (the refs O2 decides and their holders, item 29's legs and order, and A2's
    landing rule), so §4 of the consensus procedure requires round 5.""",
    ),
    # ==== Still owed: item 29. Lane 16P-R4B MAJOR 2 and MINOR 4 (the legs, and the worktrees they serve from), MINOR 5
    # (who can remove this worktree) and MAJOR 1 (A6 now lists Phases 10 to 14's holders too).
    (
        LEDGER,
        """  - the two canopy verify worktrees of 2026-10-10, `juniper-canopy--verify--pacer-731-merged--20261010-0600--25c5c887`
    and `juniper-canopy--control--pre-731-main--20261010-0600--4f69524b`;
  - their four legs (`:8052`, `:8053`, `:8058`, `:8059`), once item 35's drives have been run there or moved
    elsewhere;
  - this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, with `git worktree remove` alone,
    run from the main checkout: keep the local provenance branch, and the local branch `docs/canopy-e2e-phase16`, the
    only ref holding this phase's freeze commits (`3050eaec`, `486e05ba` and each later round's), which its Consensus
    record cites and its passes replay from. Their removal waits on O2: the parent's § Context A6 lists both
    branches, beside Phase 9's freezes and Phase 15's (round 3);""",
        """  - the two canopy verify worktrees of 2026-10-10, `juniper-canopy--verify--pacer-731-merged--20261010-0600--25c5c887`
    and `juniper-canopy--control--pre-731-main--20261010-0600--4f69524b`, and the four legs that serve from them
    (`:8052`, `:8053`, `:8058`, `:8059`), once item 35's drives have been run there or moved elsewhere. The legs' pid
    files have aged out of `/tmp`, so the launcher's `down` cannot stop them and the reaper's pid-file key no longer
    protects them: write each listener's pid back to `/tmp/juniper-e2e/canopy-<port>.pid` before item 35 uses them,
    after confirming its working directory is its verify worktree's `src/`, and stop a leg only by that pid (round
    4, Lane 16P-R4B);
  - this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, with `git worktree remove` alone,
    run from the main checkout by a session started there or by the owner: keep the local provenance branch, and the
    local branch `docs/canopy-e2e-phase16`, the only ref holding this phase's freeze commits (`3050eaec`, `486e05ba`
    and each later round's), which its Consensus record cites and its passes replay from. Their removal waits on O2:
    the parent's § Context A6 lists both branches, beside the freezes of Phases 9 to 15 (rounds 3 and 4);""",
    ),
    # ==== Item 35. Lane 16P-R4B NIT 8: the merge legs serve no `main`; NIT 9: the cascor venue's trap.
    (
        LEDGER,
        """    records' item 28). Run on legs serving canopy `main` (0.9.0 or later), on both commits wherever a comparison is
    asked: the merge and its parent, or `main` and a pre-#731 tree, every leg on dash 4.x (the floor of any tree
    before canopy#760, the merge and 0.9.0 included, is `dash>=3.0.0`, which admits dash 3.x, under which canopy is
    inert: F-CANOPY-069).""",
        """    records' item 28). Run on legs serving the merge or canopy `main` (0.9.0 or later), on both commits wherever a
    comparison is asked: the merge and its parent, or `main` and a pre-#731 tree, every leg on dash 4.x (the floor of
    any tree before canopy#760, the merge and 0.9.0 included, is `dash>=3.0.0`, which admits dash 3.x, under which
    canopy is inert: F-CANOPY-069).""",
    ),
    (
        LEDGER,
        """    - **cascor training**, with cascor's live stream, on a cascor of its own (the trio's `:8202` is read-only to every
      leg; only demo training has been run).""",
        """    - **cascor training**, with cascor's live stream, on a cascor of its own (the trio's `:8202` is read-only to every
      leg; only demo training has been run). `util/isolated_stack.bash` defaults to the trio's ports, so start that
      cascor through a wrapper that refuses its defaults (the parent's § Context A1; round 4, Lane 16P-R4B).""",
    ),
    # ==== The new handoff. The two additions round 3's handoff asked for: the Supersedes line names it.
    (
        H_1025,
        """**Supersedes**: `HANDOFF_2026-10-10_canopy-phase12-round11-next.md` and `HANDOFF_2026-10-10_canopy-phase12-round8-next.md`.
Both now carry a PORTED banner.""",
        """**Supersedes**: `HANDOFF_2026-10-10_canopy-phase12-round11-next.md` and `HANDOFF_2026-10-10_canopy-phase12-round8-next.md`,
which both now carry a PORTED banner, and `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, the round-4 handoff
this file's session wrote, which carries a SUPERSEDED banner.""",
    ),
    # Lane 16P-R4B MINOR 4: item 29 keeps what item 35 uses.
    (
        H_1025,
        """2. Do item 29's housekeeping on this host.""",
        """2. Do item 29's housekeeping on this host, except the two canopy verify worktrees and their four legs, which item 35
   uses: remove those once its drives on them are done.""",
    ),
    # Lane 16P-R4B MINOR 3 and NITs 6 and 7, Lane 16P-R4A NIT 2: the landing recipe.
    (
        H_1025,
        """   - **If no PR exists**, land it first. Commit or move every untracked file: the push refuses a dirty tree. Check
     that `main`'s commits since `f694a450` touch none of this branch's paths
     (`gh api repos/pcalnon/juniper-ml/compare/f694a450...main --jq '.files[].filename'` against
     `git diff --name-only f694a450 HEAD`; on 2026-10-25, 5 commits and 31 paths, none shared). Then:""",
        """   - **If no PR exists**, land it first. Commit or move every untracked file: the push refuses a dirty tree. Never
     rebase or reset `docs/canopy-e2e-phase16`: its freezes are cited, and Phases 10 and 11's became reflog-only so
     (the parent's § Context A2 and A6). Check that `main`'s commits since `f694a450` touch none of this branch's
     paths (`gh api repos/pcalnon/juniper-ml/compare/f694a450...main --jq '.files[].filename'` against
     `git diff --name-only f694a450 HEAD`; at 21:18Z on 2026-10-25, `main` at `f823b0b7`, 11 commits and 67 paths,
     none shared; check again just before the push). Then:""",
    ),
    (
        H_1025,
        """     - open the PR, and bring it up to date with `main`:
       `gh api -X PUT repos/pcalnon/juniper-ml/pulls/N/update-branch -f expected_head_sha=<head>`.""",
        """     - open the PR, with its body made from `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`, which
       lands with the branch:
       `gh pr create --repo pcalnon/juniper-ml --base main --head docs/canopy-e2e-phase16 --title "<title>" --body-file <body>`;
     - message turing's Phase 17 session with the PR number, by SendMessage to the name `ListAgents` shows for it;
     - bring the PR up to date with `main`:
       `gh api -X PUT repos/pcalnon/juniper-ml/pulls/N/update-branch -f expected_head_sha=<head>`.""",
    ),
    (
        H_1025,
        """   - **Then message turing's Phase 17 session** (it asked for the open and the merge). Send the PR number, the merge
     sha, the highest item (37), the triage line, this file's name, and O18.""",
        """   - **Then message turing's Phase 17 session** again, the same way (it asked for the open and the merge). Send the
     PR number, the merge sha, the highest item (37), the triage line, this file's name, and O18.""",
    ),
    # Item 29. Lane 16P-R4B MINOR 4, MINOR 5, MAJOR 1 and MAJOR 2.
    (
        H_1025,
        """     `juniper-canopy--control--pre-731-main--20261010-0600--4f69524b`. Both are detached; their `logs/` is
     gitignored.""",
        """     `juniper-canopy--control--pre-731-main--20261010-0600--4f69524b`, once item 35's drives on their legs are done
     (the legs serve from their `src/`). Both are detached; their `logs/` is gitignored.""",
    ),
    (
        H_1025,
        """   - **This worktree,** after the merge, with `git worktree remove` alone, run from the main checkout, not from inside
     it. Keep its branch `docs/canopy-e2e-phase16`:""",
        """   - **This worktree,** after the merge, with `git worktree remove` alone, run from the main checkout by a session
     started there, or by the owner: a session isolated in this worktree cannot. Keep its branch
     `docs/canopy-e2e-phase16`:""",
    ),
    (
        H_1025,
        """     parent's § Context A6 lists it beside Phase 9's freezes.""",
        """     parent's § Context A6 lists it beside the freezes of Phases 9 to 15.""",
    ),
    (
        H_1025,
        """   - **Legs.** The four legs `:8052`, `:8053`, `:8058` and `:8059` were still up on 2026-10-23. Stop them unless item
     35 runs next: `CANOPY_VERIFY_RUN_DIR=/tmp/juniper-e2e bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`.""",
        """   - **Legs.** The four legs `:8052`, `:8053`, `:8058` and `:8059` were still up on 2026-10-25, but their pid files
     are gone: `/tmp` is aged at 10 days (`/usr/lib/tmpfiles.d/tmp.conf`), and they were written on 2026-10-10. So the
     launcher's `down <port>` prints "no pid file … nothing to stop" and exits 0 with the leg serving, and the
     reaper's pid-file protection no longer covers them. Before item 35 uses them, write each listener's pid back to
     `/tmp/juniper-e2e/canopy-<port>.pid`, after confirming its working directory is its verify worktree's `src/`.
     Then stop a leg with `CANOPY_VERIFY_RUN_DIR=/tmp/juniper-e2e bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>`,
     which kills by that pid, never by port, and check `ss -ltnH` (round 4, Lane 16P-R4B).""",
    ),
    # Item 35. Lane 16P-R4B NITs 8 and 9; Lane 16P-R4A NIT 4 (a browser is not installed in a venv).
    (
        H_1025,
        """   - **Legs.** Run on legs serving canopy `main` (0.9.0 or later), every leg on dash 4.x.""",
        """   - **Legs.** Run on legs serving the merge or canopy `main` (0.9.0 or later), every leg on dash 4.x.""",
    ),
    (
        H_1025,
        """     - cascor training, on a cascor of its own, never the trio's `:8202`;""",
        """     - cascor training, on a cascor of its own, never the trio's `:8202` (`util/isolated_stack.bash` defaults to the
       trio's ports: use a wrapper that refuses its defaults, the parent's § Context A1);""",
    ),
    (
        H_1025,
        """     - dash 4.4.1, a second browser, and the 0.9.0 wheel itself installed with its lock, each in a venv of its own,
       never `JuniperCanopy1`, which the four 2026-10-10 legs serve from.""",
        """     - dash 4.4.1 and the 0.9.0 wheel itself installed with its lock, each in a venv of its own, never
       `JuniperCanopy1`, which the four 2026-10-10 legs serve from; and a second browser.""",
    ),
    # Git state: the two holds round 4 created (Lane 16P-R4B MAJOR 1).
    (
        H_1025,
        """- **Local branches.** `provenance/canopy-e2e-phase12-local-2026-10-10` and `docs/canopy-e2e-phase12` (both at
  `1c38266a`).""",
        """- **Local branches.** `provenance/canopy-e2e-phase12-local-2026-10-10` and `docs/canopy-e2e-phase12` (both at
  `1c38266a`), and, since 2026-10-25 (round 4), `provenance/canopy-e2e-phase10-freezes` (`b2375a51`) and
  `provenance/canopy-e2e-phase11-freezes` (`da08f639`), which hold Phases 10 and 11's freezes (the parent's
  § Context A6).""",
    ),
    # Changed by this session: round 4's files, and Lane 16P-R4B NIT 10.
    (
        H_1025,
        """  - this file (new);
  - PORTED banners on `HANDOFF_2026-10-10_canopy-phase12-round11-next.md` and
    `HANDOFF_2026-10-10_canopy-phase12-round8-next.md`, both landing with this PR;
  - the RENUMBERED note on `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`;
  - in `HANDOFF_2026-10-03_canopy-consolidated.md`: the Lane A pointer, O18, O2, the owner batch's header, the goal
    statement's O1–O18, and three provenance rows in § Context A6;""",
        """  - this file (new), and `HANDOFF_2026-10-25_canopy-phase16-round4-next.md` (new; SUPERSEDED by this file);
  - PORTED banners on `HANDOFF_2026-10-10_canopy-phase12-round11-next.md` and
    `HANDOFF_2026-10-10_canopy-phase12-round8-next.md`, both landing with this PR;
  - the RENUMBERED note and item 9 on `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`;
  - in `HANDOFF_2026-10-03_canopy-consolidated.md`: the Lane A pointer, O18, O2, the owner batch's header, the goal
    statement's O1–O18 and Lane A queue, the Documents of record, A2's landing line, and in § Context A6 six
    provenance rows and its `gc` note;""",
    ),
    (
        H_1025,
        """  - drafts: the 2026-10-10 briefs (25, unchanged), the PR body draft (bannered), and the `lane16P*_…` briefs;""",
        """  - drafts: the 2026-10-10 briefs (25, unchanged), the 2026-10-10 PR body draft (bannered), Phase 16's PR body
    draft, and the `lane16P*_…` briefs;""",
    ),
    (
        H_1025,
        """  updated after round 2's freeze and again at landing.""",
        """  updated after each round's freeze from round 2 on, and again at landing.""",
    ),
    # ==== The 2026-10-21 handoff. Lane 16P-R4B MINOR 2: item 9 itself, not only the note, keeps Phase 15's branch.
    (
        H_1021,
        """   `sequential-coalescing-boot` still holds three local unsigned freeze commits: never push its branch; remove it
   through `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`. canopy deleted the fix branches on
   merge.""",
        """   `sequential-coalescing-boot` still holds three local unsigned freeze commits: never push its branch; remove the
   worktree with `git worktree remove` alone, never through
   `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`, whose Step 10 deletes the branch, and keep
   the branch until O2 (the RENUMBERED note above). canopy deleted the fix branches on merge.""",
    ),
    # ==== The parent. Lane 16P-R4B MINOR 7: the latest phase's Still owed is Lane A's queue.
    (
        H_PARENT,
        """(its Phase 9 "Still owed after this
phase", items 0–17, is authoritative for Lane A);""",
        """(its latest phase's "Still owed after
this phase" is authoritative for Lane A: on 2026-10-25 Phase 16's, items 0–37; Phase 9's items 0–17 when this file was
written);""",
    ),
    (
        H_PARENT,
        """`notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`, Phase 9 "Still owed", items 0–17); **B** Y2 wave 2 (four prepared,""",
        """`notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`, its latest phase's "Still owed": on 2026-10-25 Phase 16's,
items 0–37); **B** Y2 wave 2 (four prepared,""",
    ),
    # Lane 16P-R4B MINOR 3: A2 prescribed the rebase that left Phases 10 and 11's freezes on reflogs alone.
    (
        H_PARENT,
        """  before retrying; rebase onto live `main` immediately before upload. **To create a branch without opening a PR** (F5):
  `gh api -X POST repos/pcalnon/juniper-ml/git/refs -f ref=refs/heads/<b> -f sha=<main sha>`, then
  `util/ad-hoc/2026-09-24_push_phase9_signed_groups.py --base <sha> --branch <b>` (pushes the ledger alone and last), then open the PR.""",
        """  before retrying. Never rebase a branch whose freezes the ledger cites: Phases 10 and 11's became reflog-only so (A6; round 4 of
  Phase 16's review, Lane 16P-R4B). **To create a branch without opening a PR** (F5), at the local branch's base:
  `gh api -X POST repos/pcalnon/juniper-ml/git/refs -f ref=refs/heads/<b> -f sha=<the branch's base sha>`, then
  `util/ad-hoc/2026-09-24_push_phase9_signed_groups.py --base <sha> --branch <b>` (pushes the ledger alone and last), then open the PR
  and bring it up to date with `main` server-side (`gh api -X PUT repos/pcalnon/juniper-ml/pulls/<N>/update-branch`).""",
    ),
    # A6. Lane 16P-R4A NIT 1 and Lane 16P-R4B NIT 2: both handoff commits, and the duplicate branch item 29 deletes.
    (
        H_PARENT,
        """(the Linux host; added 2026-10-25) | the 2026-10-10 review's 13 local commits, `9d514232` (its round-1 freeze) to `1c38266a`, among them `a0c731e2` (round 10's pass) and the handoff commit `cb8f792c` |""",
        """(the Linux host; added 2026-10-25); `docs/canopy-e2e-phase12` is a duplicate, which item 29 deletes | the 2026-10-10 review's 13 local commits, `9d514232` (its round-1 freeze) to `1c38266a`, among them `a0c731e2` (round 10's pass) and the handoff commits `cb8f792c` and `1c38266a` |""",
    ),
    # Lane 16P-R4B MAJOR 1: the holders of Phases 10 to 14's cited freezes.
    (
        H_PARENT,
        """| juniper-ml | turing: the branch of worktree `sequential-coalescing-boot` (added 2026-10-25 from the 2026-10-21 handoff; not verified from the Linux host) | Phase 15's freezes `6f933d07`, `f65541a5`, `71417d33` |""",
        """| juniper-ml | turing: the branch of worktree `sequential-coalescing-boot` (added 2026-10-25 from the 2026-10-21 handoff; not verified from the Linux host) | Phase 15's freezes `6f933d07`, `f65541a5`, `71417d33` |
| juniper-ml | local `provenance/canopy-e2e-phase10-freezes` at `b2375a51` (the Linux host; added 2026-10-25, round 4 of Phase 16's review). Before it, only reflogs held them: `docs/canopy-e2e-phase10`'s, rebased off them 2026-10-05 (tip `2ef8be61`), and worktree `clever-juggling-spring`'s HEAD | Phase 10's freezes `0737d573`, `2134ca2a`, `0d3c337b`, `b5cb675d`, `b2375a51` |
| juniper-ml | local `provenance/canopy-e2e-phase11-freezes` at `da08f639` (the Linux host; added 2026-10-25, round 4). Before it, only reflogs held them: `docs/canopy-e2e-phase11`'s, rebased onto `d3971e10` 2026-10-08 (tip `786e8198`), and worktree `dreamy-fluttering-kite`'s HEAD | Phase 11's freezes `1b7cf44b`, `b3c54692`, `7af6a381`, `adcba49f`, `684d70bc`, `da08f639` |
| juniper-ml | turing: worktrees `squishy-growing-breeze` (Phase 12) and `federated-stargazing-blanket` (Phase 13), and Phase 14's, which the ledger does not name (added 2026-10-25, round 4; not verified: none of these commits is on the Linux host) | Phase 12's `c626e847`, `190c896c`; Phase 13's `566cb72a`, `c741351c`, `10194b8c`, `369863cf`; Phase 14's `a77c1c54`, `68278cf9`, `f5ebf4e7` |""",
    ),
    (
        H_PARENT,
        """origin branch.] **The threat is cleanup, not `gc`**: gc config is default; removing a worktree deletes its HEAD reflog and `branch -d/-D`
deletes the branch reflog.""",
        """origin branch.] **The threat is cleanup, and `gc` for every reflog-only row** (corrected 2026-10-25, round 4 of Phase 16's review, Lane
16P-R4B): gc config is default, so any `git gc`, `--auto` included, drops a reflog entry whose commit its ref's tip does not reach once
the entry is 30 days old (`gc.reflogExpireUnreachable`), in every worktree, and can then prune the commit. canopy's four reflog-only
commits above are past that (their last entries are of 2026-09-23/24) and have no hold; a hold is a local branch at each commit.
Phases 10 and 11's, which it would have reached from 2026-11-03, are held by the two `provenance/` refs above. Removing a worktree
deletes its HEAD reflog and `branch -d/-D` deletes the branch reflog.""",
    ),
    # O2. Lane 16P-R4B MAJOR 1; Lane 16P-R4A NIT 3 (the line had grown to 184 characters).
    (
        H_PARENT,
        """O1 merge approval for this session (none carried). O2 A6 provenance refs, Phases 9, 15 and 16 and the 2026-10-10 review (urgent before any cleanup). O3 ledger item 17. O4 the account's""",
        """O1 merge approval for this session (none carried). O2 A6 provenance refs, Phases 9 to 16 and the 2026-10-10 review (urgent
before any cleanup or `gc`: canopy's reflog-only rows are past git's 30-day expiry). O3 ledger item 17. O4 the account's""",
    ),
    # ==== The port README. Lanes 16P-R4A MINOR 1 and 16P-R4B MINOR 1: round 3's row was spliced into the row above it.
    (
        PORT_README,
        """it was re-run each time. |
| `probe_archive_runs.md` | Each review round's lane-probe archive run: its lanes, blob listings, excludes and printed counts, and what the left-out files were (round 3, Lane 16P-R3A). | written from each run's command and output | `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py --diff canopy_diff_U0_25c5c887_afed03f0.txt --text port_source_2026-10-10_text.md` |""",
        """it was re-run each time. | `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py --diff canopy_diff_U0_25c5c887_afed03f0.txt --text port_source_2026-10-10_text.md` |
| `probe_archive_runs.md` | Each review round's lane-probe archive run: its lanes, blob listings (from round 2), excludes and printed counts, and what the left-out files were (rounds 3 and 4, Lanes 16P-R3A and 16P-R4A). | written from each run's command and output |""",
    ),
    # ==== The archive record. Lane 16P-R4A MINORs 2 and 3, Lane 16P-R4B NIT 5; then round 4's run.
    (
        ARCHIVE_RUNS,
        """Consensus record) ran `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py` once to copy its lanes' own `.py` probes
out of tmpfs, then `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round rN` on the copies. The archiver
leaves out, by git blob id, every file equal to one in the blob listings it is given, and, with `--exclude`, every
file under a lane's extractions, reconstructions and controls, which no listing can recognise. This file records what
each run was given and what it printed, so the left-out files can be accounted for after the lanes' scratch is gone.""",
        """Consensus record) ran `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py` once (round 1 twice) to copy its lanes'
own `.py` probes out of tmpfs, then `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round rN` on the copies.
The archiver leaves out, by git blob id, every file equal to one in the blob listings it is given, and, with
`--exclude`, every file under the lane paths it names: reconstructions and controls, which no listing can recognise,
and extraction trees, most of whose files the listings would also have recognised (15,243 of round 2's 15,294
excluded, 18,365 of round 3's 18,463; round 4, Lane 16P-R4A). This file records what each run was given and what it
printed, so the left-out files can be accounted for after the lanes' scratch is gone.""",
    ),
    (
        ARCHIVE_RUNS,
        """- **Lanes:** `a` = Lane 16P-A, `b` = Lane 16P-B, `c` = Lane 16P-C.
- **Excludes:** none; the option did not exist yet.""",
        """- **Lanes:** `a` = Lane 16P-A, `b` = Lane 16P-B, `c` = Lane 16P-C.
- **Blob listings:** not recorded at the time. Round 2's set, with or without juniper-ml `486e05ba`, reproduces the
  printed counts; without canopy `v0.6.0` to `v0.8.1` the run prints 63 / 2,242 (round 4, Lane 16P-R4A).
- **Excludes:** none; the option did not exist yet.""",
    ),
    (
        ARCHIVE_RUNS,
        """- **Printed:** `TOTAL archive=40 left-out-copies=0 excluded=18463 refused=0`.
- **Fixed:** 3 predicted alerts in 2 files (1 `open()`, 1 import, 1 rename).""",
        """- **Printed:** `TOTAL archive=40 left-out-copies=0 excluded=18463 refused=0`, of 18,503 files.
- **By content** (round 4, Lane 16P-R4A): of the 18,463 excluded, 18,365 are copies the listings recognise, and 98 the
  lane generated (89 under `cq/`, 9 under `pairs/`). The globs left the blob check nothing to catch.
- **Fixed:** 3 predicted alerts in 2 files (1 `open()`, 1 import, 1 rename).

## Round 4 (archived 2026-10-25)

- **Lanes:** `a` = Lane 16P-R4A, `b` = Lane 16P-R4B.
- **Blob listings:** round 3's, and juniper-ml `45f3281f`.
- **Excludes:**
  - lane `a`: `objs/*`, `trees/*`, `replay/*`, `evidence/*`, `extract_dash/*`, `blobs/*`, `work/*`, `outputs/*`,
    `tmp/*`;
  - lane `b`: `freeze/*`, `fixer/*`, `mdl/*`, `sc/*`, `r3probes/*`, `replay/*`, `sim/*`, `canary/*`.
- **Printed:** `TOTAL archive=46 left-out-copies=0 excluded=11068 refused=0`, of 11,114 files, as its dry run had.
- **By content:** of the 11,068 excluded, 10,963 are copies the listings recognise, and 105 the lanes generated: 84
  under lane `a`'s `work/` (the fixer's test forms, a planted G5 literal and a prescreen canary), 20 under its `tmp/`
  (the fixer's self-test files), and lane `b`'s canary.
- **Fixed:** 2 predicted alerts in 2 files (0 `open()`, 1 import, 1 rename).
- **Edited by hand:** `2026-10-25_phase16_r4_b_p10_precommit_generic.py`, which the `detect-private-key` hook refused:
  it re-implements that hook and held its ten marker strings whole. Each is split by `+`, so the file holds none whole,
  and its header says so; the list's values are unchanged, and no other line differs from the lane's source.""",
    ),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    subs = list(SUBS)
    texts = {}
    # Each substitution must match exactly once in its file both before the pass and at its own turn, so one that
    # an earlier substitution overlapped stops the pass instead of silently changing nothing.
    for path, old, _new in subs:
        texts.setdefault(path, Path(path).read_text(encoding="utf-8"))
        n = texts[path].count(old)
        if n != 1:
            raise SystemExit(f"{path}: expected one match in the original, found {n}: {old[:100]!r}")
    for k, (path, old, new) in enumerate(subs):
        n = texts[path].count(old)
        if n != 1:
            raise SystemExit(f"{path}: substitution {k} expected one match at its turn, found {n}: {old[:100]!r}")
        texts[path] = texts[path].replace(old, new, 1)
    per = {}
    for path, _o, _n in subs:
        per[path] = per.get(path, 0) + 1
    if args.check:
        print(f"all {len(subs)} substitutions match once, in order: " + ", ".join(f"{p} {n}" for p, n in per.items()))
        return 0
    for path, text in texts.items():
        Path(path).write_text(text, encoding="utf-8")
    print(f"applied {len(subs)} substitutions to {len(texts)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
