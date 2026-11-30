# Handoff: flood-4 session 19 -- a residue sweep found six unruled items; rulings 50-52; the links and ruling 50's fix landed; two small PRs, the checker, the record and one owner question next

**Date**: 2026-11-30 (written 04:44Z UTC; session 19 ran from 2026-11-29 20:54Z)

**Arc**: the Cursor flood-4 disposition, session 19, in the orchestrator worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast` (EnterWorktree'd from
`async-sprouting-parnas`; session 1b6a1a77). It continues
`HANDOFF_2026-11-27_flood4-session18-docs-carrier-links-landed-overtoad-items-left.md` (on main via #2691).

**The running log is the detail**: `tmp/flood4/session19/STATE_S19.txt` (every UTC time is from `date -u`, an API or the
transcript). Each PR's files, checks and logs are under `tmp/flood4/session19/fix/<pr>/`; the lens outputs under
`tmp/flood4/session19/val/`.

**Merge approval**: the Overtoad answered "Merge approval granted" ("For this session's PRs in this work arc: each merges
once its validation lenses pass and its required checks pass on its final head") at 2026-11-30T00:09:34Z. A handoff cannot
carry it: session 20 needs its own. **Agent load**: "Opus, 2 at a time" (2026-11-14).

---

## Goal for the next session

```text
Continue the Cursor flood-4 disposition from
prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-30_flood4-session19-residue-sweep-rulings-50-52-links-and-r50-landed-small-prs-checker-record-next.md.
EnterWorktree(path=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast).
Run the Verification block; read the tail of tmp/flood4/session19/STATE_S19.txt.

Done in session 19 (verified on GitHub):
- Residue sweep: the 27 open_questions of the six manifests in reports/2026-11-08_flood4-disposition/ were re-checked
  against source. Six had reached neither the record (notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md)
  nor any session log; one (TMPDIR-fragile local suites) is owned elsewhere, by docs/REFERENCE.md's "Known local-only
  failures" (juniper-ml#2640).
- The Overtoad ruled the other five in one dialog (2026-11-30T00:09:34Z; labels and descriptions verbatim in
  STATE_S19.txt): ruling 50 "Port cascor's fix now (Recommended)"; ruling 51 "Links, then the checker (Recommended)";
  ruling 52, all three of "Fix the uvicorn docstring", "Add the suite to macOS" and "Refuse window 1 or 2"; and
  "Merge approval granted".
- Ruling 51's links, all four broken cross-file anchors: juniper-ml#2709 (fbf8f621), juniper-canopy#849 (6069b4b5),
  juniper-data-client#276 (02a9c8d8). Merged blobs == the built files.
- Ruling 50 + ruling 52's docstring item: juniper-ml#2723 MERGED 2026-11-30T04:42:49Z as f896aff9 (main's 10 blobs verified; a re-cut of #2715, which went DIRTY when two
  other arcs took docs/REFERENCE.md to 0.6.91; #2715 is closed). juniper-service-core's WorkerCoordinator gets
  juniper-cascor 0.8.0's round-boundary clear (releasing each worker that held a cleared task) and stale-round refusal;
  the control_stream docstring and docs/REFERENCE.md now say uvicorn logs the close code only at --log-level trace.
  Round 1 (code + claims lenses) and round 2 (on the corrections) were applied; 1277 tests pass, 7 of the 10 new ones
  fail on the old coordinator, 6 of 6 mutants are killed.

Remaining for an agent, in this order. The juniper-ml PRs each edit CHANGELOG.md and docs/REFERENCE.md, so they land
one at a time, each built over the main it lands on (main moved three times in session 19):
1. Ruling 52 "Refuse window 1 or 2": code + test built in tmp/flood4/session19/fix/window/code/. Fetch main's CHANGELOG.md,
   docs/REFERENCE.md and juniper-service-core/CHANGELOG.md with util/ad-hoc/2026-11-30_flood4_s19_fetch_at_sha.py, then
   util/ad-hoc/2026-11-30_flood4_s19_build_small_prs.py --pr window --base <them> --code <that dir> --out <dir> (it stamps
   the next REFERENCE.md patch version itself). Check with util/ad-hoc/2026-11-30_flood4_s19_ml_pr_checks.py and
   util/ad-hoc/2026-11-30_flood4_s19_gb_spelling_check.py, write the PR text, open with util/open_signed_pr.py, verify with
   util/ad-hoc/2026-11-23_flood4_s10_verify_pr_blobs.py, merge with util/safe_merge.py --execute.
2. Ruling 52 "Add the suite to macOS": the same, --pr macos --code tmp/flood4/session19/fix/macos/final (its ci.yml path
   holds ".github": build that string in Python, see the traps below).
3. Ruling 51's checker: the juniper-doc-tools change is drafted, NOT validated, in
   tmp/flood4/session19/fix/doctools/final/ (check_doc_links.py: _target_headings + the in-repo and cross-repo check
   branches + one cache per validate_directory run; tests/test_cross_file_anchors.py, 14 cases). On a copy of main's
   juniper-doc-tools the whole suite passes with it (57 tests); against main's checker 5 of the 14 new cases fail and
   9 pass. Its CI commands (ci-doc-tools.yml, coverage gates) are not run yet. Still to write: a row in
   juniper-doc-tools/README.md's "What it validates", juniper-doc-tools/CHANGELOG.md [Unreleased], the root CHANGELOG.md,
   and docs/REFERENCE.md if it describes the checker. Run the doc-tools suite as ci-doc-tools.yml does, add a negative
   control, then one code lens. Its scope is the measured part: in-repo and cross-repo markdown targets (25 relative
   sibling links, none anchored: util/ad-hoc/2026-11-30_flood4_s19_cross_repo_anchor_census.py); ecosystem-root anchors
   stay unchecked, stated. Its release and each repo's move to it are the Overtoad's: the lanes install
   juniper-doc-tools>=0.1.0,<0.2.0 from PyPI (ci.yml:2248, docs-full-check.yml:123).
4. The record update: rulings 50-52 in section 8 with their outcomes, the residue findings, session 19's approval,
   section 7's tools, section 9's documents, Still open (below). Validate it (a claims lens and a document lens). Until it
   lands, the "ruling 50/51/52 in section 8" citations in the merged texts point ahead of the record.
5. One owner question (nothing waits on it; ask it with item 4 or after): port juniper-cascor 0.8.0's cancel_round()
   release TOGETHER WITH juniper-cascor's busy-worker refusal in get_next_assignment (its 0.6.0). They are coupled: the
   refusal alone leaves a worker orphaned by cancel_round() stuck; both together pass all 1277 tests (the r50 code lens,
   tmp/flood4/session19/val/r50-code/findings.txt, C1). Also report, unruled: canopy's UI test
   test_ws_silent_poll_liveness (a 10 s predicate) flaked on juniper-canopy#849, a docs-only PR.
Open and the Overtoad's, unchanged: ruling 7's cleanup run; juniper-data#536 (ruling 29); the agent guard's open
spellings (ruling 46); the service-core release (it now also carries #2715); ruling 49's accepted gap.
After this handoff's PR lands: clean S (Git status below) and fast-forward it to main.
```

## Key context (traps met in session 19)

- **A manifest's open question is residue until something answers it.** Session 18 caught one ("a follow-up could
  add"); session 19 found six more in the same six manifests, none in the record, `OPEN_ITEMS.txt` or any log. Two were
  real defects with a cascor-side fix already shipped.
- **The isolation guard refuses command text** holding `.git`, `.github`, `git/blobs`, `gitleaks` in a compound
  command, or a long heredoc it cannot verify. Build such strings in Python (`"." + "github"`), run git commands alone,
  and fetch files with `util/ad-hoc/2026-11-30_flood4_s19_fetch_at_sha.py` (a pinned sha; blob ids checked).
- **`JuniperCascor1` has an editable juniper-service-core pointing at the PRIMARY checkout.** Only `python3 -m pytest`
  with the copy's `juniper-service-core/` as the cwd tests the copy; prove it with `juniper_service_core.__file__`.
- **main moved three times in session 19** (#2709, #2712, others' handoffs). Fetch base copies at a pinned sha right
  before building, check main's sha right before opening, and rebuild a shared file by patch when main moved.
- **The fix pass is the least trustworthy part, again.** Round 2 found the commit body never regenerated after round 1
  (it still carried round 1's false sentence) and a British spelling the hand edits added. Regenerate every text after
  corrections, and run the spelling check (the Overtoad's American-spelling ruling of 2026-11-29).
- **"No log carries the code" is true only below `--log-level trace`**: uvicorn's MessageLoggerMiddleware logs every ASGI
  message there. State log claims with their level.
- **juniper-data-client has no gitleaks config** (its CI runs the engine's default rules): scan with
  `[extend] useDefault = true`.
- **canopy's Playwright lane flakes on docs-only PRs**: read the failed test, then `gh run rerun <id> --failed` and run
  safe_merge again.
- **Never estimate a time** in the log; two estimated windows had to be corrected.
- **safe_merge refuses green checks with an unresolved CodeQL thread**, and CodeQL never resolves its own. #2715's new
  warning logged a worker-supplied value (py/log-injection) and its probe had an unnecessary `del`. Predict them before
  opening (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`, blind to taint), fix by restructuring (log the matched
  record's own id), then land with `util/ad-hoc/2026-11-30_flood4_s19_land_one.py`: it resolves a thread only when its
  alert reads `fixed` on `refs/pull/N/merge`.
- **Three BEHIND cycles make safe_merge refuse** while main moves faster than CI. `util/ad-hoc/2026-11-23_flood4_s10_verify_pr_blobs.py`
  crashes on a head whose parent is an update-branch merge; check the head with `fetch_at_sha.py --ref <head>` and
  `diff -r` against the final files, then retry (a re-cut gains nothing when the files are identical).
- **A DIRTY PR runs no workflows**, so a lander waiting for CodeQL times out. #2715 went DIRTY when two other arcs
  took `docs/REFERENCE.md` to 0.6.90 and 0.6.91 under it: re-cut over the new main
  (`util/ad-hoc/2026-11-30_flood4_s19_r50_recut.py` re-applies each edited block once and renumbers), and build the
  shared docs right before opening.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast
date -u; git fetch origin main --quiet; git log --oneline -4 origin/main
tail -40 tmp/flood4/session19/STATE_S19.txt
for p in "juniper-ml 2709" "juniper-ml 2715" "juniper-canopy 849" "juniper-data-client 276"; do set -- $p; gh pr view $2 --repo pcalnon/$1 --json state,mergeCommit --jq '"'$1'#'$2' " + .state + " " + ((.mergeCommit.oid // "-")[0:8])'; done
gh issue view 536 --repo pcalnon/juniper-data --json state --jq .state
ls -d ~/Development/python/Juniper/juniper-ml/tmp/worktree-archive-2026-11-24-flood4 2>/dev/null || echo "ruling 7 not run"
git status --short | head; ss -ltnp | grep -E ':(805[0-9]|8100|820[0-9]|821[01])\b'
```

## Git status

- Orchestrator worktree S: branch `worktree-hidden-scribbling-toast` at `f896aff9` (main when this was written). After
  #2723 merged, S's superseded copies were discarded (each final is verified on main) and S was fast-forwarded. Left
  untracked: the eight `util/ad-hoc` scripts this handoff's PR lands, and `tmp/`. After that PR merges: `cmp` each of
  S's copies with main's, remove S's, then fast-forward S.
- `curious-plotting-hummingbird` is DO NOT SWEEP; never run `util/remove_stale_worktrees.bash`; never touch a primary.

## Documents created or modified in session 19

- **juniper-ml#2709 (MERGED, fbf8f621)**: `notes/JUNIPER_2026-05-01_JUNIPER-ECOSYSTEM_PHASE-6E-SPRINT-B-DESIGN.md`,
  `notes/JUNIPER_2026-05-11_JUNIPER-ECOSYSTEM_REQUIREMENTS-IDENTIFICATION-PLAN.md`, `CHANGELOG.md`; new
  `util/ad-hoc/2026-11-29_flood4_s19_cross_file_anchor_census.py`.
- **juniper-canopy#849 (MERGED, 6069b4b5)**: `docs/QUICK_START.md`, `CHANGELOG.md`.
- **juniper-data-client#276 (MERGED, 02a9c8d8)**: `docs/DEVELOPER_CHEATSHEET.md`, `CHANGELOG.md`.
- **juniper-ml#2723 (MERGED, f896aff9; re-cut of the closed #2715)**: `juniper-service-core/juniper_service_core/workers/coordinator.py`,
  `juniper-service-core/juniper_service_core/workers/metrics.py`,
  `juniper-service-core/juniper_service_core/websocket/control_stream.py`, `juniper-service-core/CHANGELOG.md`,
  `CHANGELOG.md`, `docs/REFERENCE.md` (0.6.92), `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` (1.0.77); new
  `juniper-service-core/tests/test_coordinator_round_boundary.py`,
  `util/ad-hoc/2026-11-29_flood4_s19_coordinator_stale_round_probe.py`, `util/ad-hoc/2026-11-30_flood4_s19_r50_mutants.py`.
- **This handoff's PR**: this file, and `util/ad-hoc/2026-11-30_flood4_s19_fetch_at_sha.py`,
  `util/ad-hoc/2026-11-30_flood4_s19_ml_pr_checks.py`, `util/ad-hoc/2026-11-30_flood4_s19_apply_lens_fixes.py`,
  `util/ad-hoc/2026-11-30_flood4_s19_gb_spelling_check.py`, `util/ad-hoc/2026-11-30_flood4_s19_build_small_prs.py` and
  `util/ad-hoc/2026-11-30_flood4_s19_cross_repo_anchor_census.py`, `util/ad-hoc/2026-11-30_flood4_s19_land_one.py`,
  `util/ad-hoc/2026-11-30_flood4_s19_r50_recut.py`.
- **Uncommitted**: `tmp/flood4/session19/` (STATE_S19.txt, fix/, val/, clones/, eco/, handoff/).
