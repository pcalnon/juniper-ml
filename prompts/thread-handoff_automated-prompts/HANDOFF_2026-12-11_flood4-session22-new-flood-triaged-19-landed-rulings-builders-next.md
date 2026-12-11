# Handoff: flood-4 session 22 -- the new Cursor flood triaged, 19 PRs landed, rulings S22-Q1 to S22-Q8; the builders next

**Date**: 2026-12-11 (session 22 ran from 2026-12-10 16:29Z; times are UTC, from `date -u` or an API)

**Arc**: the Cursor flood-4 disposition, session 22, in the orchestrator worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast` (S). It continues
`HANDOFF_2026-12-03_flood4-session21-rulings-51-to-54-landed-record-updated-overtoad-items-left.md` and takes on a new
Cursor flood: 100 juniper-ml PRs opened 2026-12-04 11:40Z to 12-05 04:47Z (16 more of it the Overtoad had merged by hand).

**The running log is the detail**: `tmp/flood4/session22/STATE_S22.txt` holds every ruling's full text, each lane's
findings in brief, and each landing. Lane outputs are under `tmp/flood4/session22/val/<lane>/` (`findings.txt`,
`verdicts.json`, `classes.json`, `design.txt`); briefs are `val/BRIEF_*.txt`; the lander's record is
`lander_done.txt`, `lander_run.log` and `lander_logs/`. RETAIN all of it under the tmp/ retention rule.

**Merge approval**: session 22's was typed at about 16:29Z on 2026-12-10: "Merge approval granted for this work arc." A
handoff cannot carry it: session 23 needs its own. **Agent load**: "Opus, 2 at a time" (2026-11-14).

---

## Goal for the next session

```text
Continue the Cursor flood-4 disposition arc (session 23) from
prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md.
EnterWorktree(path=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast).
Run the Verification block; read the tail of tmp/flood4/session22/STATE_S22.txt.

Done in session 22 (verify on GitHub):
- Triage of the new flood on main (tmp/flood4/session22/triage_summary.txt): 61 conflicting (all on docs/REFERENCE.md;
  48 move its version stamp), 35 clean, 4 failing black/ruff-format; local-main cluster 40 PRs (14 fixes, 23 stacked).
- Rulings (full text in STATE_S22.txt): S22-Q1 Hybrid (clean PRs mutation-checked then landed alone; the rest carried);
  Q2 one reviewed local-main carrier; Q3 act on R53-F1, D11 and R54-Q3; Q4 merge the 3 bot PRs; Q5 R53-F1 = a result
  with NO task_id, or refused attachments (too many names, over the size budget), frees the worker and requeues its task
  (an unknown task_id keeps today's wait; never free on a duplicate, #2826); Q6 D11 follows GitHub; Q7 local-main: all
  40 in one change, then close all 40; Q8 refuse a deleted checkout of main, status names the holder, strip the wider
  variable set, and the not-that-worktree refusal keeps #2898's "prune if you deleted it" advice.
- Landed (lander, util/safe_merge.py, one at a time, checks green on each final head): #2916 #2914 #2915, then #2887
  #2883 #2840 #2843 #2845 #2846 #2847 #2852 #2854 #2834 #2835 #2838 #2841 #2853 #2807 #2818; see lander_done.txt for
  what unit flood-lander-s22b landed after 10:42Z on 12-11 (#2821 #2829 #2795 #2823 #2826 #2828 #2855 #2864 queued).
- Ruling 53's second follow-up is closed by #2790 (both lock mutants killed on main).
- This handoff's PR (11 util/ad-hoc/2026-12-10_flood4_s22_*.py scripts ride it).

Remaining (each change a small signed PR with a code lens and a claims lens, landed ONE at a time; juniper-ml PRs
share CHANGELOG.md and docs/REFERENCE.md's version, so re-cut each on the latest main):
1. Lander: if `systemctl --user is-active flood-lander-s22b` says active, leave it and never start a second one; when
   it is inactive, re-queue anything unlanded under your own approval.
2. R53-F1 (juniper-service-core): prototype the two attachment paths first and come back to the Overtoad if they
   misbehave; invert those paths' #2788 tests; fold #2820's and #2825's docstring fixes (val/docsvc/findings.txt);
   #2797 and #2798 document the old behavior: superseded.
3. D11 + GitHub fidelity (juniper-doc-tools): -N suffixes, <a id>/<a name> anchors, fenced code skipped, é kept, an
   NBSP after # is no heading, a tab or U+1680 in a heading dropped, <target.md> a link. First count the links on every
   repository's main that the change would break. Invert merged #2801's accent pin; carry #2805's letter test and the
   true parts of #2810 and #2815; re-derive the doc-tools docs PRs #2806 #2809 #2813 #2819 #2824 against the new rules.
4. R54-Q3 (juniper-canopy): diagnose /ws/control's 2.0 s budget against the 5.0 s reset join and the surviving
   thread (the flood-4 record's Still open entry); bring the Overtoad a ruling question.
5. The local-main carrier per tmp/flood4/session22/val/localmain/design.txt and Q7/Q8; the Overtoad sees it before it
   lands; then close all 40 local-main PRs with a comment naming it.
6. Tests carrier: #2816 (narrow its docstring), #2869 (read exc.args), #2878 (its 2 sound tests; its first pins a
   prune crash on a symlinked run id, a defect that needs a ruling), #2842 and #2875 (conflict-group losers), #2851
   (ruff-format), #2860 and #2863 (black; #2863 a draft), #2881 (black), #2836.
7. Docs carrier: #2794 #2848 #2844 #2856 #2837 #2839 #2857 #2876 #2833 #2796 #2822 #2827 #2859 (and the doc-tools docs
   after item 3): re-derive every claim; one REFERENCE.md stamp.
8. Before opening a carrier, disarm the auto-merge nets the Overtoad armed on its PRs (tmp/flood4/session22/armed_prs.txt;
   already disarmed: #2816 #2805 #2810 #2815 #2820 #2825); after it merges, close each carried PR naming the carrier.
9. The record: a new notes/ record of this flood, and the flood-4 record's §8 (follow-up 2 closed by #2790; S22-Q3, Q5, Q6).
10. Tell the Overtoad: the REAL local main is diverged (1 local commit 54fedcd ahead, 70 behind origin/main, measured by
    the local-main lane): theirs to repair (util/local_main_sync.py repair is the Overtoad's).
Ask the Overtoad in ONE dialog, only after anything time-critical has merged: a dialog blocks the session (session 22's
took 5h46m and 11h32m to be answered); the lander unit keeps landing meanwhile.
```

## Key context (traps met in session 22)

- **`predict_merge.py --batch` fails at this size**: GitHub answers HTTP 502 to its one GraphQL list with
  `mergeStateStatus` over 104 PRs (3 of 3 tries). `util/ad-hoc/2026-12-10_flood4_s22_batch_predict.py` lists the PRs
  without that field, fetches each head as `refs/pull/N/head` -> `origin/prhead/N` (a merged PR's branch is deleted at
  once), and calls the tool's own `simulate_merge`, `build_clusters`, `suggest_order` and `screen_coverage`.
- **`GIT_CEILING_DIRECTORIES` does not cover S's `tmp/`** (it names the primary's `tmp/` and the launch worktree's): a
  git command in a scratch dir under S's `tmp/` walks up into S, whose refs are the real repository's. Prepend S's `tmp/`
  in every subprocess env; the isolation guard refuses the name on a command line
  (`util/ad-hoc/2026-12-10_flood4_s22_show_env.py`). The local-main lane ran 772 pre-`--apply` checks and left the
  real refs unchanged.
- **Imports**: `juniper_service_core` and `juniper_observability` import from the PRIMARY checkout (editable installs),
  `juniper_ci_tools` and `juniper_doc_tools` from released wheels. Put the scratch copy first on `PYTHONPATH` and print
  `__file__`, or a check tests the wrong code.
- **Python >= 3.12.16**: `str(exc)` of `shutil.rmtree` on a symlink is `[Errno None] None: '<path>'`; the message is in
  `exc.args[0]` (why #2869 and #2878 are red on GitHub).
- **The lander** (`util/ad-hoc/2026-12-10_flood4_s22_lander.py`) runs `util/safe_merge.py --execute` on one queued PR at
  a time, re-reading its queue file; about 15-16 minutes a PR. As a background Bash it dies with the ~3600 s worker
  lease, and it cannot be restarted while a dialog is open, so session 22 ran it with `systemd-run --user`, bounded by
  `RuntimeMaxSec`. Never two at once.
- **The Overtoad armed 45 Cursor PRs on 2026-12-05** and has been updating their branches by hand (#2804 took 11
  updates and merged by its net at 16:33Z on 12-10). Disarm a PR's net (`gh pr merge N --disable-auto`) as soon as its
  verdict is FIX or CARRY, or the next update-branch lands it as it is.
- **GitHub's `POST /markdown` emits no heading ids** (the anchors are added client-side), so it cannot settle slug rules;
  it did confirm that an NBSP after `#` is no heading, that `[x](<target.md>)` links `target.md`, and that `<a id>` /
  `<a name>` render as `user-content-` anchors (`util/ad-hoc/2026-12-10_flood4_s22_gh_anchor_probe.py`).
- **#2747 and #2929 are the Overtoad's canopy phase-16 PRs**: never touch them.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast
date -u
git fetch origin main --quiet
git log --oneline -6 origin/main
tail -30 tmp/flood4/session22/STATE_S22.txt
tail -12 tmp/flood4/session22/lander_done.txt
systemctl --user is-active flood-lander-s22b
gh pr list --repo pcalnon/juniper-ml --state open --limit 300 --json number,author --jq 'group_by(.author.login)|map("\(.[0].author.login)=\(length)")|join(" ")'
git status --short
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'flood4|hidden-scribbling-toast' --texts 1 --tools 1
```

(Run the git commands one per line: the isolation guard refuses compound ones.)

## Git status

- S: branch `worktree-hidden-scribbling-toast` at `3797755c` (behind main). Untracked: this handoff and the 11
  `util/ad-hoc/2026-12-10_flood4_s22_*.py` scripts (this handoff's PR lands them), and `tmp/`. After it merges, compare
  S's copies with main's, remove the untracked ones, and fast-forward S.
- `curious-plotting-hummingbird` is DO NOT SWEEP; never run `util/remove_stale_worktrees.bash`; never touch a primary.

## Documents created or modified in session 22

- **This handoff's PR**: this file (new); `util/ad-hoc/2026-12-10_flood4_s22_batch_predict.py`, `_lander.py`,
  `_cluster_map.py`, `_summarize_triage.py`, `_version_bumps.py`, `_head_presence.py`, `_diff_open.py`, `_bodies.py`,
  `_show_env.py`, `_n3_mutants_on_main.py`, `_gh_anchor_probe.py` (all new, each named
  `util/ad-hoc/2026-12-10_flood4_s22_<name>.py`).
- **No `notes/` document changed**; the 19 landed PRs are the Cursor fleet's and the bots' own.
- **Uncommitted**: `tmp/flood4/session22/` (STATE_S22.txt; the triage JSONs; tools/; val/ with the briefs and the
  docsvc, ciexp and localmain lanes; the lander's files).
- **Referenced**: the flood-4 record `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` (§8, its
  Still open list); the previous handoff
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-03_flood4-session21-rulings-51-to-54-landed-record-updated-overtoad-items-left.md`;
  the local-main tool's note `notes/JUNIPER_2026-11-29_JUNIPER-ML_LOCAL-MAIN-DIVERGENCE-ROOT-CAUSE.md`.
