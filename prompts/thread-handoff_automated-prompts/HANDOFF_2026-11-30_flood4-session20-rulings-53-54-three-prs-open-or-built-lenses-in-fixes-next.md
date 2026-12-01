# Handoff: flood-4 session 20 -- rulings 53 and 54; #2733 and #2735 open, the macOS PR and ruling 53 built, three lenses in; their fixes, two builds, the record and the landings next

**Date**: 2026-11-30 (written after 15:41:49Z UTC, from `date -u`; session 20 ran from 09:55Z)

**Arc**: the Cursor flood-4 disposition, session 20, in the orchestrator worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast` (S; EnterWorktree'd from
`cryptic-doodling-cherny`, session 0a0033c2). It continues
`HANDOFF_2026-11-30_flood4-session19-residue-sweep-rulings-50-52-links-and-r50-landed-small-prs-checker-record-next.md`
(on main via #2724).

**The running log is the detail**: `tmp/flood4/session20/STATE_S20.txt` (every UTC time from `date -u`, an API or the
transcript; the owner's answers verbatim). Builds are under `tmp/flood4/session20/fix/<item>/`, lens outputs under
`tmp/flood4/session20/val/<lens>/` (`findings.txt` + `fixes.json`). RETAIN all of it until each item lands (`fix/r54/` is
2.4 GB: a venv and Chromium).

**Merge approval**: session 20's was typed at about 09:55:19Z: "merge approval granted". A handoff cannot carry it:
session 21 needs its own. **Agent load**: "Opus, 2 at a time" (2026-11-14).

---

## Goal for the next session

```text
Continue the Cursor flood-4 disposition from
prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-30_flood4-session20-rulings-53-54-three-prs-open-or-built-lenses-in-fixes-next.md.
EnterWorktree(path=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast).
Run the Verification block; read the tail of tmp/flood4/session20/STATE_S20.txt.

Rulings of session 20 (verbatim in STATE_S20.txt):
- Ruling 53 (typed): "Let's port cascor's cancel_round release together with its busy-worker refusal since the two only
  make sense together."
- Ruling 54 (typed: "let's port the canopy UI timing flake (test_ws_silent_poll_liveness) as well"). Its builder found a
  PRODUCT race, not a timing flake, so a dialog followed: "Product fix + test (Recommended)"; R54-Q2 "Wait
  (Recommended)" (an overlapping Start waits for the Reset); R54-Q3 "Record it, not now (Recommended)" (/ws/control's
  2.0 s Reset/Stop budget vs the backend's 5.0 s thread wait, and the thread that outlives it: an open item).
- Ruling 52's negative windows: "Leave it, documented (Recommended)".

State (verify on GitHub; main moves often):
1. juniper-ml#2733 "Refuse window 1 or 2" (ruling 52): OPEN, DIRTY (main took REFERENCE.md to 0.6.93 under it). Lens:
   SHIP-WITH-FIXES, tmp/flood4/session20/val/small/ (fixes.json, 33 entries; W4's 9 go together: a 9th case pinning
   negative windows unchanged, which ruling 52's answer above now makes the documented contract). Apply them to
   util/ad-hoc/2026-11-30_flood4_s20_build_small_prs.py and fix/window/code/, rebuild over current main
   (fix/window: fetch base with util/ad-hoc/2026-11-30_flood4_s19_fetch_at_sha.py, then the builder), re-run
   util/ad-hoc/2026-11-30_flood4_s19_ml_pr_checks.py and the spelling check, run a round-2 lens on the corrections, then
   re-cut as a new PR (close #2733 naming it) or push the rebuilt files onto its branch. Land with util/safe_merge.py.
2. The macOS PR (ruling 52): built over f549fa55 (fix/macos/; util/ad-hoc/2026-11-30_flood4_s20_macos_fetch_and_build.py
   rebuilds it); the same lens, M1-M8: M3 moves its root CHANGELOG entry to [Unreleased] ### Added (the builder appends
   to ### Fixed today: change the builder), M2 "the host's own Python" is false (the job runs setup-python 3.12 on
   macos-latest), M1 the guard suites joined with #2581 on 2026-11-15. Open it after item 1 merges.
3. juniper-ml#2735 the checker (ruling 51): OPEN, head 07ec1412. The Overtoad pushed two commits during the dialog: a
   CodeQL autofix (0c07dd96: the test file imports `juniper_doc_tools.check_doc_links as cdl`) and a merge of main. So
   build the fixes on the PR HEAD's files, not on fix/doctools/final/. Lens: SHIP-WITH-FIXES,
   tmp/flood4/session20/val/doctools/ (28 fixes; D1 is the CodeQL thread the autofix addresses, so check the alert on
   the new head and reconcile; D2 MAJOR: pin the heading cache's per-file key; D3/D4 tests; D5: "1,146" double-counts
   85 links through the CLAUDE.md -> AGENTS.md symlink, 1,061 distinct, also in #2709's merged CHANGELOG entry; D6 the
   release paragraph: pre-commit hooks in 7 repos pin >=0.1.1,<0.2.0, and 0.2.0 trips tests/test_doc_tools_drift.py).
   Real corpus: old and new checker identical on all 9 repos. Land with util/ad-hoc/2026-11-30_flood4_s19_land_one.py.
4. Ruling 53: BUILT, tmp/flood4/session20/fix/r53/ (report.txt; base a5a3bfce): 8 tests (5 fail on main), 1285 pass,
   11 mutants killed. Its REFERENCE.md says 0.6.93: re-cut over current main with
   util/ad-hoc/2026-11-30_flood4_s19_r50_recut.py. Then a code lens and a claims lens, a PR, land. It also edits
   tests/test_worker_stream_edges.py's docstring (outside its brief; the lenses judge it). Move its make_docs.py and
   mutants.py into util/ad-hoc/ when it lands.
5. Ruling 54: BUILD the product fix + regression test in juniper-canopy from tmp/flood4/session20/fix/r54/
   (report.txt, proposed_product_fix.diff, proto_product/; canopy base 16cba617; "Wait" semantics), with the
   demo_mode.py header bump and a CHANGELOG entry; then two lenses, a canopy PR, land.
6. The record (notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md): rulings 50-54 with their
   sub-items and outcomes, the residue findings, sessions 19-20's approvals, section 7's tools, section 9's documents,
   Still open (R54-Q3; D11's anchor-rule gaps, a follow-up; the checker's release version, 0.1.3 or 0.2.0, the
   Overtoad's). A claims lens and a document lens. Until it lands, the merged texts' "ruling 5x in section 8" point ahead.
The juniper-ml PRs share CHANGELOG.md (and most docs/REFERENCE.md): land them one at a time, each rebuilt over the main
it lands on. Open and the Overtoad's, unchanged: ruling 7's cleanup run; juniper-data#536 (ruling 29); the agent guard's
open spellings (ruling 46); the service-core release (it now carries #2723 and, when they land, items 1 and 4); ruling
49's accepted gap; the checker's release.
After this handoff's PR lands: cmp S's four util/ad-hoc/2026-11-30_flood4_s20_* copies with main's, remove S's, and
fast-forward S.
```

## Key context (traps met in session 20)

- **Never upload a shared file built by an earlier session.** Session 19's macOS `ci.yml` was a copy of main at
  `8e27da33`; uploading it whole would have reverted other PRs. The builder now edits main's own copy, and refuses a
  `--code` file it builds itself.
- **The Overtoad can push to an open PR.** #2735 gained a CodeQL autofix and a merge of main while a dialog was open;
  `verify_pr_blobs` against `fix/doctools/final/` no longer matches its head. Fetch the head's files before rebuilding.
- **A dialog held the session from 10:56Z to about 15:41Z.** Both lenses finished meanwhile; main moved (#2732 took
  `docs/REFERENCE.md` to 0.6.93, then `018c0e75`, `acd3e1bf`), which made #2733 DIRTY. Launch background work first.
- **Measure every count a text states.** Two were wrong: "two of its tests fail" with either half of the macOS change
  alone (1 and 2), and "at most one record" for a negative window (none: the trim empties the history).
- **The isolation guard** wants a full absolute path for `git clone` into `tmp/`, and refuses `.github` in command
  text (build it in Python). A regex with nested quantifiers over the 240 KB `ci.yml` hung: scan lines instead.
- **A census over `AGENTS.md` and `CLAUDE.md` counts each link twice** (the symlink); count distinct files.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast
date -u; git fetch origin main --quiet; git log --oneline -6 origin/main
tail -60 tmp/flood4/session20/STATE_S20.txt
for n in 2733 2735; do gh pr view $n --repo pcalnon/juniper-ml --json state,mergeStateStatus,headRefOid --jq '"#'$n' " + .state + " " + .mergeStateStatus + " " + .headRefOid[0:8]'; done
ls tmp/flood4/session20/fix/ tmp/flood4/session20/val/; head -3 tmp/flood4/session20/fix/r53/report.txt tmp/flood4/session20/fix/r54/report.txt
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'flood4|hidden-scribbling-toast' --texts 1 --tools 1
ls -d ~/Development/python/Juniper/juniper-ml/tmp/worktree-archive-2026-11-24-flood4 2>/dev/null || echo "ruling 7 not run"
```

## Git status

- S: branch `worktree-hidden-scribbling-toast` at `a5a3bfce` (behind main). Untracked: the four
  `util/ad-hoc/2026-11-30_flood4_s20_*` scripts (this handoff's PR lands them) and `tmp/`. One gitignored `.pyc` under
  `juniper-ci-tools/` was rewritten by the ruling 53 builder (harmless).
- `curious-plotting-hummingbird` is DO NOT SWEEP; never run `util/remove_stale_worktrees.bash`; never touch a primary.

## Documents created or modified in session 20

- **juniper-ml#2733 (OPEN)**: `juniper-service-core/juniper_service_core/workers/security.py`,
  `juniper-service-core/CHANGELOG.md`, `CHANGELOG.md`, `docs/REFERENCE.md`; new
  `juniper-service-core/tests/test_anomaly_detector_window_refusal.py`.
- **juniper-ml#2735 (OPEN)**: `juniper-doc-tools/juniper_doc_tools/check_doc_links.py`, `juniper-doc-tools/README.md`,
  `juniper-doc-tools/CHANGELOG.md`, `CHANGELOG.md`; new `juniper-doc-tools/tests/test_cross_file_anchors.py`.
- **This handoff's PR**: this file, and `util/ad-hoc/2026-11-30_flood4_s20_build_small_prs.py`,
  `util/ad-hoc/2026-11-30_flood4_s20_build_doctools_pr.py`, `util/ad-hoc/2026-11-30_flood4_s20_macos_fetch_and_build.py`,
  `util/ad-hoc/2026-11-30_flood4_s20_macos_gate_controls.py`.
- **Uncommitted**: `tmp/flood4/session20/` (STATE_S20.txt; fix/window, fix/macos, fix/doctools, fix/r53, fix/r54,
  fix/ml-clone; val/small, val/doctools).
- **Referenced**: `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` (§8, rulings 24, 28, 49);
  `reports/2026-11-08_flood4-disposition/manifest_juniper-ml_docs.json` and `manifest_juniper-ml_tests.json`
  (`open_questions[4]` each); `tmp/flood4/session19/val/r50-code/findings.txt` (C1).
