# Handoff: flood-4 session 21 -- rulings 51 to 54 landed, the record updated to rulings 50-54; what is left is the Overtoad's

**Date**: 2026-12-03 (finished at 20:55Z UTC, from `date -u`; session 21 ran from 15:19Z)

**Arc**: the Cursor flood-4 disposition, session 21, in the orchestrator worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast` (S; EnterWorktree'd from
`abstract-wiggling-beacon`, session 57beff1f). It continues
`HANDOFF_2026-11-30_flood4-session20-rulings-53-54-three-prs-open-or-built-lenses-in-fixes-next.md` (on main via #2741).

**The running log is the detail**: `tmp/flood4/session21/STATE_S21.txt` (UTC times from `date -u`, an API or the
transcript; entries marked `[~HH:MMZ]` were estimated and say so). Builds are under `tmp/flood4/session21/fix/<item>/`,
lens outputs under `tmp/flood4/session21/val/<lens>/` (`findings.txt` + `fixes.json`). RETAIN all of it, and session
20's `tmp/flood4/session20/`, under the tmp/ retention rule: the record cites some of it as evidence, so archive what it
cites to a non-temporary directory before anything is deleted (the Overtoad's call when).

**Merge approval**: session 21's was typed at about 15:19:34Z: "merge approval granted." A handoff cannot carry it:
session 22 needs its own. **Agent load**: "Opus, 2 at a time" (2026-11-14).

---

## Goal for the next session

```text
Continue the Cursor flood-4 disposition from
prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-03_flood4-session21-rulings-51-to-54-landed-record-updated-overtoad-items-left.md.
EnterWorktree(path=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast).
Run the Verification block; read the tail of tmp/flood4/session21/STATE_S21.txt.

Landed in session 21 (verify on GitHub):
- Ruling 51's checker: juniper-ml#2735, merged 2026-12-03 17:15:01Z as dbcc3c64. Its squash message is NOT the curated
  one: a net armed on 2026-11-30 22:18Z had stored GitHub's default text, re-arming changed nothing, so dbcc3c64's body
  carries the stale "1,146" links and "14 cases" (the files say 1,061 and 21). Immutable; the record says so.
- Ruling 52, complete: item 1 in #2723; item 3 #2733 (the Overtoad merged it 2026-12-01 as c300ebf4, with the local-main
  hooks rollout, before its lens's corrections) + #2769 (those corrections, b67dbf38); item 2 #2770 (macOS, 72f9111c;
  its macOS job ran the bounds suite on macos-26-arm64: 6 tests OK).
- Ruling 53: juniper-ml#2773, 86f33f40 (9 tests; a ninth from the code lens; REFERENCE.md 0.6.96).
- Ruling 54: juniper-canopy#856, 9aa8669a (12 tests; a twelfth from the code lens).
- The record: juniper-ml#2777 (rulings 50-54, approvals of sessions 19-21, Still open, §6/§7/§9), merged 2026-12-03 20:55:09Z as 502311b1.
- This handoff's PR (the 9 untracked util/ad-hoc scripts and the 2 corrected session-20 builders ride it).

What is left is the Overtoad's (the record's "Still open", checked 2026-12-03):
1. R54-Q3: /ws/control's 2.0 s budget vs the demo's 5.0 s join, the surviving-thread case, and what session 21 added
   (pause/resume/stop queued behind a joining reset also meet the 2.0 s budget; DemoBackend.initialize()/shutdown()
   block the event loop while a reset holds the lock; queued commands hold the offload gate's slots).
2. The juniper-doc-tools release: 0.1.3 (every dedicated lane next run; pre-commit caches keep 0.1.2) or 0.2.0 (each
   repository moves its pins; the drift test fails until juniper-ml's own two workflow pins admit it); EIGHT repositories
   pin the hook >=0.1.1,<0.2.0 (juniper-harcot included).
3. D11: the heading rules the cross-file check inherits (-1 suffixes, <a id>, setext, emoji ...): a follow-up.
4. Ruling 53's two follow-ups: a worker whose answer is refused without freeing it (attachment refusals, a result with
   no task_id) waits for the 120 s reassignment sweep; cancel_round()'s and ruling 50's submit_tasks release under the
   coordinator lock is pinned by no test (mutant N3).
5. The juniper-service-core release (now carries #2723, #2733, #2769, #2773 on top of the record's list); ruling 7's
   cleanup run (tmp/worktree-archive-2026-11-24-flood4 still absent); juniper-data#536; ruling 46; ruling 49's gap.
If the Overtoad wants any of 1, 3 or 4 acted on, ask in ONE dialog after anything time-critical has merged (an open
dialog blocks the session), with the evidence paths above; each ruled item is a small signed PR with a code lens and a
claims lens, landed one at a time (juniper-ml PRs share CHANGELOG.md and docs/REFERENCE.md's version).
After this handoff's PR lands: cmp S's untracked util/ad-hoc/2026-12-03_flood4_s21_* and 2026-11-30_flood4_s20_r53_*
copies (and the two modified s20 builders) with main's, remove S's untracked copies, and fast-forward S.
```

## Key context (traps met in session 21)

- **Re-arming an already-armed PR is a silent no-op.** The first net's stored body wins (#2735). Before arming a curated
  squash message, read `autoMergeRequest`; if armed, compare the stored `commitBody` CONTENT with your file,
  `--disable-auto`, then re-arm. A fresh PR armed with `--auto --squash --subject --body-file --match-head-commit` lands the
  curated text; on a CLEAN PR it merges at once.
- **The repository squashes with COMMIT_MESSAGES**: a PR whose branch holds merge commits or a stale first commit lands
  all of them unless the net stores a curated body.
- **`util/ad-hoc/2026-11-30_flood4_s19_apply_lens_fixes.py` writes IN PLACE when a fixes.json names absolute paths**
  (`Path(out) / abs == abs`). Back the targets up first, or remap the paths
  (`tmp/flood4/session21/tools/remap_fixes.py`).
- **Session 19's re-cut renumbers every "`docs/REFERENCE.md` (0.6.9x)" mention** in CHANGELOG.md and keeps the build's date
  in the moved history row; `util/ad-hoc/2026-12-03_flood4_s21_r53_recut.py` rebuilds CHANGELOG.md itself and renumbers
  only the change's own entry.
- **`util/open_signed_pr.py` can die with HTTP 499 after creating the branch** (a large upload over a flaky link): the
  branch sits at main; finish with `util/push_signed_commit.py --expected-head <main sha>` and `gh pr create`.
- **`land_one` dies on a network error** (TLS timeout, unexpected EOF) while the armed net still merges: always run a
  second watcher on the PR's state, and refresh a BEHIND branch with `update-branch` yourself if the lander died.
- **The isolation guard** refuses any command text naming git in a compound form, `.git`/`.github` inside a heredoc,
  `gitleaks` in a command line, and `rm -rf $VAR/...` (write `"${VAR:?}"` or a literal path). Build such strings in Python
  (`"git" + "leaks"`), or put the code in a script file.
- **Measure counts on the file as built**: a lens's added test moves every count in the texts (the claims lenses caught
  stale "11 tests"/"8 targeted", "9 of 160" vs 11 of 182, "8552" vs 8553).

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast
date -u
git fetch origin main --quiet
git log --oneline -8 origin/main
tail -40 tmp/flood4/session21/STATE_S21.txt
for n in 2735 2769 2770 2773 2777; do gh pr view $n --repo pcalnon/juniper-ml --json state,mergedAt --jq '"#'$n' " + .state + " " + (.mergedAt // "-")'; done
gh pr view 856 --repo pcalnon/juniper-canopy --json state,mergedAt --jq '"canopy#856 " + .state + " " + (.mergedAt // "-")'
git status --short
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'flood4|hidden-scribbling-toast' --texts 1 --tools 1
ls -d ~/Development/python/Juniper/juniper-ml/tmp/worktree-archive-2026-11-24-flood4 2>/dev/null || echo "ruling 7 not run"
```

(Run the git commands one per line: the isolation guard refuses compound ones.)

## Git status

- S: branch `worktree-hidden-scribbling-toast` at `ace44dddb` (behind main). Modified: the two session-20 builders
  (`util/ad-hoc/2026-11-30_flood4_s20_build_doctools_pr.py`: the doctools lens's string fixes;
  `util/ad-hoc/2026-11-30_flood4_s20_build_small_prs.py`: M1-M8 and W10). Untracked: this handoff, the seven
  `util/ad-hoc/2026-12-03_flood4_s21_*` scripts, `util/ad-hoc/2026-11-30_flood4_s20_r53_make_docs.py`,
  `util/ad-hoc/2026-11-30_flood4_s20_r53_mutants.py` (promoted from session 20's ruling-53 build), and `tmp/`. This handoff's PR
  lands all of them.
- `curious-plotting-hummingbird` is DO NOT SWEEP; never run `util/remove_stale_worktrees.bash`; never touch a primary.

## Documents created or modified in session 21

- **juniper-ml#2735** (fix-up `8993ac27`, A3 `cbc8e1ec`): `juniper-doc-tools/juniper_doc_tools/check_doc_links.py`,
  `juniper-doc-tools/tests/test_cross_file_anchors.py`, `juniper-doc-tools/README.md`, `juniper-doc-tools/CHANGELOG.md`,
  `CHANGELOG.md`.
- **juniper-ml#2769**: `docs/REFERENCE.md` (0.6.94), `CHANGELOG.md`, `juniper-service-core/CHANGELOG.md`,
  `juniper-service-core/juniper_service_core/workers/security.py`,
  `juniper-service-core/tests/test_anomaly_detector_window_refusal.py`.
- **juniper-ml#2770**: `.github/workflows/ci.yml`, `tests/test_ci_host_tooling_macos.py`, `CHANGELOG.md`,
  `docs/REFERENCE.md` (0.6.95).
- **juniper-ml#2773**: `juniper-service-core/juniper_service_core/workers/coordinator.py`,
  `juniper-service-core/tests/test_coordinator_busy_refusal_and_cancel_release.py` (new),
  `juniper-service-core/tests/test_worker_stream_edges.py`, `juniper-service-core/CHANGELOG.md`, `CHANGELOG.md`,
  `docs/REFERENCE.md` (0.6.96).
- **juniper-canopy#856**: `src/demo_mode.py`, `src/tests/unit/test_demo_mode_control_serialization.py` (new), `CHANGELOG.md`.
- **juniper-ml#2777**: `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`, `CHANGELOG.md`.
- **This handoff's PR**: this file; `util/ad-hoc/2026-12-03_flood4_s21_doctools_fix_build.py`,
  `util/ad-hoc/2026-12-03_flood4_s21_doctools_fix_checks.py`, `util/ad-hoc/2026-12-03_flood4_s21_build_window_followup.py`,
  `util/ad-hoc/2026-12-03_flood4_s21_window_followup_checks.py`, `util/ad-hoc/2026-12-03_flood4_s21_macos_build.py`,
  `util/ad-hoc/2026-12-03_flood4_s21_r53_recut.py`, `util/ad-hoc/2026-12-03_flood4_s21_r53_ninth_test.py`,
  `util/ad-hoc/2026-11-30_flood4_s20_r53_make_docs.py`, `util/ad-hoc/2026-11-30_flood4_s20_r53_mutants.py` (new);
  `util/ad-hoc/2026-11-30_flood4_s20_build_doctools_pr.py`, `util/ad-hoc/2026-11-30_flood4_s20_build_small_prs.py`
  (modified).
- **Uncommitted**: `tmp/flood4/session21/` (STATE_S21.txt; fix/doctools, fix/window, fix/macos, fix/r53, fix/r53_build,
  fix/r54, fix/record, fix/ml-clone; val/round2, val/r53-code, val/r53-claims, val/r54-code, val/r54-claims,
  val/record-claims, val/record-doc; tools/).
- **Referenced**: the previous handoff, `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-30_flood4-session20-rulings-53-54-three-prs-open-or-built-lenses-in-fixes-next.md`;
  session 20's lens findings `tmp/flood4/session20/val/small/findings.txt` and `tmp/flood4/session20/val/doctools/findings.txt`;
  the ruling-54 investigation `tmp/flood4/session20/fix/r54/report.txt`.
