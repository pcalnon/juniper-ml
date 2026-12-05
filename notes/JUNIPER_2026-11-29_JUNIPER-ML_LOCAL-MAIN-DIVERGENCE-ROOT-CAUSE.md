# Local main diverged from origin/main: root causes and guards

**Project**: juniper-ml
**Date**: 2026-11-29 (the events; times below are CST, UTC-6)
**Author**: Paul Calnon (analysis authored via Claude Code)
**Status**: tool, hooks and tests landed (juniper-ml#2717); the Overtoad ran the steps in [section 6](#6-the-overtoads-steps) in juniper-ml and juniper-harcot on 2026-11-30, and the rollout to every checkout is that section's last paragraph

---

## 1. Symptom

`git push origin` from the primary checkout's `main` was refused:

```text
remote: error: GH013: Repository rule violations found for refs/heads/main.
remote: - Changes must be made through a pull request.
 ! [remote rejected]     main -> main (push declined due to repository rule violations)
```

Local `main` was `0f55ab02e`, two commits ahead of `origin/main` (`fbf8f621c`, juniper-ml#2709) and none behind.

## 2. What the two commits would have done

Both commits **delete work that pull requests had landed on `main` since**. Had the push been accepted, both pull
requests' content would have left `main`. The push was refused only because `main` takes no direct pushes; nothing
checked the content.

The refusal came from the ruleset `juniper-no-direct-push` (id 21018943, created 2026-08-18): a single
`pull_request` rule on the default branch with **no bypass actors**, so it binds every credential. The older
`juniper-ml-rules` (id 13805432) lets deploy keys and the admin role bypass it (`always`). On its own it would not
have stopped a push from those actors. Every public Juniper repository carries `juniper-no-direct-push` (read through
the rulesets API on 2026-11-30). **juniper-harcot has nothing**: it is private on the free plan, so both the
rulesets API and classic branch protection answer HTTP 403, and a diverged local `main` there would push.

| Local commit | Subject | Effect against `origin/main` | Work it undoes |
|---|---|---|---|
| `50d3f1267` | Revert "adding handoff prompt for flood-4 work arc" | removes the last 3 lines (two blank lines and `merge approval granted for this work arc.`) of `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-26_flood4-session17-r49-helpers-record-landed-overtoad-items-left.md` | juniper-ml#2701 (`b362bfc9e`) |
| `0f55ab02e` | removing problem handoff so i can get local main pushing to origin again | deletes `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_r-obs-sc-2-r15-floors-merged-data-554-canopy-848-0-4-4-profiling-release-next.md` (123 lines) | juniper-ml#2705 (`1fcfaea4a`) |

## 3. Timeline

From the reflog of `refs/heads/main` and the three pull requests' records.

| Time | Event | `main` after |
|---|---|---|
| 04:51:05 | Commit on local `main`: "adding handoff prompt for flood-4 work arc" (appends the approval line to the 11-26 handoff) | `51be6f640` |
| 04:51:26 | `git pull origin` rebases it onto `33e95a1aa` (`pull.rebase=true`) | `745274a33` |
| 04:54:38 | `git revert` of it, on `main`: two local commits whose net change is nothing | `658db6f2a` |
| 04:57:12 | juniper-ml#2701 opened from `task/git-rebase-saving-handoff-changes` with the same change | |
| 15:00:07 | `git pull` replays both onto `709369cc3` | `56bb4b9a2` |
| 15:06:53 | `git merge origin/docs/r-obs-sc-2-r15-floors-merged-handoff` into local `main`: juniper-ml#2705's branch, opened at 15:00:41 and still open | `75f9c2af7` |
| 15:08:01 | Commit on local `main` deleting that branch's handoff | `0d5255ba6` |
| 15:13:31 | juniper-ml#2701 merged | |
| 15:14:36 | juniper-ml#2706 ("take2") opened from `docks/r-obs-sc-2-r15-take2`; merged at 17:27:23 as an **empty** commit, `23107664e` | |
| 15:28:03 | juniper-ml#2705 merged | |
| 17:30:29 | `git pull` rebases onto `23107664e`. It **drops** the original commit (equal to #2701), the merge, and the branch commit (equal to #2705), and **keeps** the revert and the deletion | `4ee725e04` |
| 18:56:39 | `git pull` rebases the two onto `fbf8f621c` | `0f55ab02e` |
| later | `git push origin`: GH013 | |

## 4. Root causes

1. **Commits were made on local `main`.** `main` is pull-request-only on GitHub, so a commit made on it is
   unpushable the moment it exists. That day's `main` took four: a commit, a revert, a merge of an open pull
   request's branch, and a deletion. Each attempt to undo one was itself a new commit. git compares commits, not
   content, so every repair moved local `main` further from `origin/main`. Making the files match again restores
   nothing; only moving the ref does.
2. **`pull.rebase=true` carried them silently, and turned them destructive.** The primary's `.git/config` sets
   `pull.rebase=true`, so a diverged `main` never failed a pull. Each pull replayed the local commits onto the new
   `origin/main` without a word. A rebase also skips any commit whose change is already upstream (the same patch
   id), but keeps a revert of it. Once #2701 landed, the add-then-revert pair, harmless at 04:54, became a lone
   commit reverting #2701. The merge plus deletion went the same way once #2705 landed. No command reported the
   change.
3. **Nothing local guards `main`.** The hooks directory every worktree shares (`core.hooksPath`) holds only
   git-lfs's four shims, as `notes/JUNIPER_2026-08-09_JUNIPER-ECOSYSTEM_HEADLESS-SIGNING-AND-SERENA-HARNESS-AUDIT.md`
   recorded on 2026-08-09. The pre-commit framework is not installed as a hook; with `core.hooksPath` set,
   `pre-commit install` refuses. The first refusal came from the ruleset, at push time, fourteen hours after the
   first local commit. Its message says what is wrong but not how to recover. A `pre-commit`-stage guard, such as
   the framework's `no-commit-to-branch`, would not have stopped the revert either: git runs that hook for neither
   revert nor cherry-pick (table below).
4. **There was no recovery procedure.** The documented sync is `git pull --ff-only origin main` (Phase 7 in
   `docs/REFERENCE.md` § Worktree Procedures Reference). That is right for a `main` that is level or behind, and
   says nothing about a diverged one. The recovery is one ref move: keep the commits on a branch, then
   `git reset --keep origin/main`. Nothing said so.

Which hooks git 2.53.0 runs, measured on throwaway repositories:

| Operation on `main` | Hooks that ran |
|---|---|
| `git commit` | pre-commit, prepare-commit-msg, commit-msg |
| `git commit --no-verify` | prepare-commit-msg |
| `git revert` | prepare-commit-msg |
| `git cherry-pick` | prepare-commit-msg |
| `git merge --no-ff` | pre-merge-commit, prepare-commit-msg, commit-msg |
| `git pull --rebase` with local commits | pre-rebase, then prepare-commit-msg per replayed commit, post-rewrite |
| `git merge` that fast-forwards | none (no commit is made) |

## 5. Fixes

All three pieces are in juniper-ml; `tests/test_local_main_sync.py` (49 tests) replays both halves of the incident.

- **`util/local_main_sync.py status`** (read-only, the default) fetches origin's `main` and reports a diverged
  `main`. It lists each local-only commit: `+` for a change `origin/main` lacks, `=` for one a pull request already
  landed, `M` for a merge. It shows what landing them would do to `origin/main`'s files and names the upstream
  commit that last changed each one. For the incident it names #2701 and #2705. The effect comes from
  `git merge-tree --write-tree origin/main main`, not from comparing the two trees. Once #2712 landed, a tree
  comparison on the real primary blamed the local commits for reverting #2712's `CHANGELOG.md` change, which they
  never touched.
- **`repair --apply`** keeps the local-only commits on `backup/main-<UTC time>`, then levels `main`. It runs
  `git reset --keep origin/main` in the checkout that has `main` checked out, which keeps untracked files and
  unrelated edits, and refuses, changing nothing, when an edit or untracked file is in its way. A `main` that is
  only behind is fast-forwarded instead.
  A later constraint on that repair: a rebase of `main` detaches the checkout, and `git worktree list --porcelain`
  says `detached`. Both backends still record the branch in `head-name` (`rebase-merge/head-name` or
  `rebase-apply/head-name`, the text `refs/heads/main`). Repair treats that worktree as the checkout that has
  `main`. When local `main` is ahead of or behind `origin/main`, a dry run and `repair --apply` both exit 1,
  leave `refs/heads/main` and the rebase directory where they are, and create no backup branch. When the two are
  the same commit, repair exits 0 with `LEVEL` and leaves the rebase. A plain `git switch --detach` writes no
  `head-name`. A rebase whose `head-name` is another branch is that other branch. In both, repair levels `main`
  with `update-ref` and leaves that worktree alone. A linked worktree whose directory was removed stays listed
  until `git worktree prune`. `head-name` is then read from `<common-git-dir>/worktrees/<id>/`, so a removed
  worktree that is mid-rebase of `main` is still refused, and `status` and `repair` no longer exit 2 on the
  missing path. A registration that still shows `branch refs/heads/main` after the directory was moved or
  deleted is refused. Porcelain keeps the old path (`prunable gitdir file points to non-existent location`) and
  the first line still says `checked out in` that path. A dry run and `repair --apply` both exit 1, whether
  `main` is ahead or only behind, leave the ref where it is, and create no backup. The refusal is one line. It
  starts `REFUSED: <path> is registered with main checked out, but that directory is gone.` and continues: a
  moved worktree still has the branch, and moving the ref would leave its index as a staged revert of upstream;
  if you moved it, run `git worktree repair` in the moved directory (or move it back), then re-run; do not prune
  a moved worktree, because `git worktree prune` deletes its admin directory and it stops being a repository; if
  you deleted it, `git worktree prune` drops the registration, then re-run. It ends `Nothing was changed.`
  A directory at that path that is not a worktree of this repository is a second refusal. It has no `.git`
  entry, or it is a different clone (its git common dir is not this one). Once the path exists, porcelain
  drops the `prunable` line and still says `branch refs/heads/main`. `reset --keep` in the other clone moves
  that clone's current branch to `origin/main` and the commits it drops are not on the backup. An empty
  directory makes `reset` walk up into the enclosing checkout and move whatever branch is checked out there.
  A dry run and `repair --apply` both exit 1. The line starts `REFUSED: <path> is registered with main checked
  out, but that directory is not a worktree of this repository.` `git worktree repair` in the moved worktree,
  then re-run, levels that worktree and leaves the other clone alone.
  `status` does not print that line. A DIVERGED main exits 1. A BEHIND main exits 0 and suggests a fast-forward
  or `repair --apply`, which then refuses. `mv` leaves a live checkout. `git worktree move` does not hit the
  refusal: it updates the registration. `git worktree repair` with no arguments, run in the moved directory,
  writes `repair: gitdir incorrect: <common-git-dir>/worktrees/<id>/gitdir` on stderr, and the list then names
  the new path. Moving the directory back does not print that line; the list already names the registered path.
  The re-run is `reset --keep` when `main` is ahead and `merge --ff-only` when it is only behind.
  `update-ref` under the moved checkout would stage an add of each local-only file, a delete of each file only
  upstream added, and a modification of a file the local commits changed. The next commit would record that,
  including the deletion. Do not `git worktree prune` a moved worktree. On git 2.43 the prune is silent and
  deletes the admin directory; `git worktree prune -v` prints
  `Removing worktrees/<id>: gitdir file points to non-existent location` on stderr. Either way, `git status` in
  the moved checkout exits 128 (`fatal: not a git repository: <common-git-dir>/worktrees/<id>`). Prune is for a
  directory that was deleted; the repair after that prune is `update-ref`, and the first line is then
  `not checked out in any worktree`. When the two refs are already the same commit, repair exits 0 with `LEVEL`
  and does not print the refusal; the first line still names the missing path. The git-dir lookup ignores `GIT_DIR`,
  `GIT_WORK_TREE`, and `GIT_COMMON_DIR`, so an inherited `GIT_DIR` pointing at the primary git dir does not hide
  a rebase of `main` in another worktree. A worktree the list still records as `branch refs/heads/main` whose
  git dir cannot be read is refused, and the ref stays. Operator wording:
  [§ Utility Script Reference](../docs/REFERENCE.md#utility-script-reference).
- **`guard --apply`** installs `util/git_hooks/prepare-commit-msg` and `util/git_hooks/pre-rebase` into the
  hooks directory and sets `branch.main.rebase=false` and `branch.main.mergeoptions=--ff-only`. `pull.rebase=true`
  stays for every other branch. It refuses a hook that is not its own, or a setting that holds another value.
  `--remove` takes out only what it installed.

What each layer stops, step by step:

| Incident step | prepare-commit-msg | pre-rebase | `branch.main.*` | `status` |
|---|---|---|---|---|
| commit, revert or amend on `main` | refuses | | | reports |
| merge commit of a branch into `main` | refuses | | | reports |
| `git pull` replaying local commits | | refuses an explicit `--rebase` | a plain pull refuses ("Not possible to fast-forward") | reports |
| a `git merge` that fast-forwards `main` to an unmerged branch | never runs | | | reports |

The one gap is the last row: a fast-forward makes no commit, so no hook runs, and only `status` sees it. The
bypass, for one deliberate command, is `JUNIPER_ALLOW_COMMIT_ON_MAIN=1 git <command>`.

## 6. The Overtoad's steps

Run these in the primary checkout. A hook runs code inside every later git command of whoever installs it, so
`guard --apply` is the Overtoad's step, never an agent's. Until step 2 the primary's `main` lacks the tool. Run it
from any checkout of current `main`, with `--repo` naming the primary.

1. `python3 util/local_main_sync.py status`: expect `DIVERGED` with the two commits of [section 2](#2-what-the-two-commits-would-have-done).
2. `python3 util/local_main_sync.py repair --apply`: keeps them on `backup/main-<UTC time>` and levels `main`.
   Their net change undoes #2701 and #2705, so do not land them. Delete the backup branch once you are satisfied.
3. `python3 util/local_main_sync.py guard --apply`: installs the hooks and the two settings.

The tool takes any repository with an `origin/main` (`--repo`), so the same guard fits the other Juniper checkouts.
It matters most in juniper-harcot, where no server-side rule refuses a direct push to `main` (section 2), so the
local guard is the only one.

On 2026-11-30 the Overtoad ran steps 2 and 3 in juniper-ml and installed the guard in juniper-harcot, and asked for it
in every repository. A read-only survey of all ten checkouts found nothing in the way: no hook or setting the guard
would refuse, and no diverged `main`. The hooks' refusals then still named `python3 util/local_main_sync.py`, a
path only juniper-ml has. Each hook now names the tool in place there, and juniper-ml's copy with `--repo .`
anywhere else. Installing in every checkout is one `guard --apply` per checkout, with `--repo` naming it, run by
the Overtoad.

## 7. Left as it is

- juniper-ml#2706's empty commit stays on `main`; history is not rewritten.
- `pull.rebase=true` stays in the primary's config; the `branch.main.*` settings override it for `main` alone.
- The two handoffs on `main` are as #2701 and #2705 landed them.
