# Closing merged local branches: design

- **Project**: Juniper
- **Repository**: juniper-ml (the tool); it runs against every active repo
- **Author**: Paul Calnon (drafted by Amp)
- **Date**: 2026-12-30
- **Status**: BUILT as `util/close_merged_branches.py`. The Overtoad accepted all three recommendations in §7 on
  2026-12-30. After reading the all-repos report he approved the first run (§6, step 3) the same day. It closed 602
  branches in 12 repos with no failures: 496 in juniper-ml, and juniper-k8s's 14 first.

`util/close_merged_branches.py` closes every local branch whose content is provably on `main`, and tags
each one first so that one command brings it back. On 2026-12-30 it could close about **609 of 1,380** local branches (502 of 1,007
in juniper-ml). Another 647 have also landed but are checked out in a worktree, and git will not delete those until the
worktree goes.

This got a design first because it deletes in bulk across 14 repos that other sessions are using, and because the usual
ways to ask "is this merged?" give wrong answers here (§2).

## 1. What is there now

Measured read-only on 2026-12-30 between 18:14 and 18:21 UTC, not counting `main`. "Landed" uses the proofs in §2. Counts
move as sessions work.

| Repo | Branches | Landed, can close | Landed, held by a worktree | Not proven, kept |
| --- | ---: | ---: | ---: | ---: |
| juniper-ml | 1,007 | 502 | 424 | 81 |
| juniper-cascor | 97 | 20 | 65 | 12 |
| juniper-canopy | 81 | 24 | 41 | 16 |
| juniper-data | 58 | 14 | 36 | 8 |
| juniper-cascor-worker | 27 | 7 | 18 | 2 |
| juniper-cambium | 22 | 7 | 15 | 0 |
| juniper-deploy | 18 | 7 | 10 | 1 |
| juniper-recurrence | 17 | 5 | 11 | 1 |
| juniper-cascor-client | 16 | 3 | 12 | 1 |
| juniper-k8s | 15 | 14 | 0 | 1 |
| juniper-data-client | 14 | 1 | 12 | 1 |
| juniper-harcot | 8 | 5 | 3 | 0 |
| **Total** | **1,380** | **609** | **647** | **124** |

juniper-orchestrator and juniper-slacker have no branch but `main`. The "can close" column is before §3's waiting
period, which would hold back 6 in juniper-ml today, and its `backup/` rule, which would hold back 2 overall.

## 2. What counts as landed

A branch is closed only if at least one of these holds, checked against a freshly fetched `origin/main`:

1. **Ancestor.** Its tip is in `main`'s history.
2. **Same patch.** Its whole diff is byte-for-byte the diff of one commit on `main`: a squash merge.
3. **Nothing to add.** Merging it into `main` succeeds and leaves `main`'s files unchanged.
4. **Merged head.** Its tip is exactly the commit GitHub merged into `main` for a pull request.
5. **Same files.** At its pull request's merge commit, every file the branch changed has the branch's exact content. This
   covers pull requests whose commits were re-created through the GitHub API for signing.

A change that landed and was later edited or reverted on `main` still counts as landed.

Four common tests are left out because each fails on this data:

| Test | Why not |
| --- | --- |
| `git branch -d` or `--merged` | Sees only proof 1. It would miss 359 of the 609. |
| "It has a merged pull request" | 58 branches have one and still hold content that no proof finds on `main`. Commits can be added after the merge, for example. |
| `git cherry`, or `git patch-id` without `--verbatim` | Both ignore whitespace. In a test, a Python line at a different indentation counted as already landed. |
| "Its remote branch is gone" | GitHub deletes the remote branch on merge, but a closed, unmerged branch can be deleted too. |

## 3. What the script does

```bash
python3 util/close_merged_branches.py                     # report on juniper-ml; changes no branch or tag
python3 util/close_merged_branches.py --repo canopy       # another repo; repeatable
python3 util/close_merged_branches.py --all-repos         # every active repo
python3 util/close_merged_branches.py --all-repos --apply # tag, then delete
```

**Finding the repos.** `--all-repos` takes each `juniper-*` directory under the Juniper root that is a primary checkout and
that GitHub does not list as archived. The hard-coded lists disagree: `util/git_remote_alias_check.py` lacks harcot,
cambium, orchestrator and slacker, and `util/juniper-backup.bash` lacks harcot, cambium and k8s.

**Keeping a branch.** A landed branch is still kept, with the reason printed, if it is:

- the default branch, or under `backup/`, which `util/local_main_sync.py` creates for recovery;
- checked out in any worktree;
- the head of an open pull request;
- moved within the last 3 days (`--min-idle-days`), by its reflog, or by its tip's commit date when it has none.

The waiting period protects new branches, which look merged until their first commit. During the survey,
`docs/parent-agents-juniper-ml-0-12-1` went from "ancestor of main" to its own commit with an open pull request within
minutes. Its worktree would have protected it; a new branch without a worktree has only the waiting period.

**Closing a branch**, one at a time:

1. Re-read the tip. If it moved since it was classified, keep the branch.
2. Create the recovery tag and confirm that it resolves to the tip. If that fails, keep the branch.
3. Run `git branch -D`, which refuses a branch checked out in any worktree, including one opened since the report.
4. Compare the commit git says it deleted with the tag. If they differ, recreate the branch at that commit and report it.

**When something fails.** If the fetch or the pull request lookup fails, that repo is skipped, the others continue, and the
exit code is 1. The script never touches remote branches, worktrees, stashes or existing tags.

## 4. Recovery tags

Each closed branch gets the tag `archive/branch/<branch>--<first 8 characters of its commit>`. juniper-canopy already keeps
old branches under `archive/`, and the suffix lets a branch name be reused and closed again. The tag's message records the
date, the proof, the pull request and the upstream.

```bash
git tag -n9 -l 'archive/branch/*soak*'                             # find it
git branch fix/soak-gate archive/branch/fix/soak-gate--1a2b3c4d    # bring it back
```

- **No signing prompt.** This host sets `tag.gpgSign=true`, so `git tag` would ask for a signature about 600 times. The
  script uses `git mktag`, which writes an unsigned annotated tag. Commit signing is not affected. Creating a tag, deleting
  the branch and restoring it to the same commit were tested in a throwaway repo.
- **Local only.** The script never pushes the tags. `git push --tags` would publish them all, and
  `git push --follow-tags` those reachable from anything the remote has or is being sent, so the documentation warns
  against both. `git fetch --prune-tags` would delete them; no script or documentation found here uses it.
- **Not in the project backup.** `util/juniper-backup.bash` has excluded `.git` since 2026-12-26; the Overtoad asked on 2026-12-30 for it to be
  included again. Until then, the proof puts the
  content on `main`, so losing a tag loses the branch's commit history, not its content.
- **The tip only.** Deleting a branch also deletes its reflog, so versions amended away earlier are not kept.

## 5. Existing scripts

None can be extended into this. The new script takes over none of their jobs except the first one's.

| Script | What it does | Outcome |
| --- | --- | --- |
| `util/prune_git_branches_without_working_dirs.bash` | Deletes `fix` branches that lack a guessed `.claude/` directory. `-D` force-deletes unmerged ones. | Superseded; see decision 3 |
| `util/ad-hoc/stale_branch_census.bash` | Counts remote branches on GitHub | Keep |
| `scripts/cleanup_session_worktrees.py` | Removes session worktrees and their branches. Accepts any merged pull request as proof. | Keep; see decision 2 |
| `util/worktree_cleanup.bash` | Closes one worktree and its branch | Keep |
| `util/ad-hoc/worktree_sweep_survey.bash`, `worktree_sweep_apply.bash` | Sweep the central worktree pool; see only proof 1 | Keep |
| `util/ad-hoc/2026-11-25_flood4_r7_cleanup.py` | One-off archive and removal for the flood-4 arc | Keep as a record |

`JUNIPER_2026-09-12_JUNIPER-ML_WORKTREE-CLEANUP-PROTOCOL-V3-DESIGN.md` §6 already asks for branch deletion to be gated on
content landing. This design does that for branches without a worktree.

## 6. Delivery

1. **Script and tests**, in one pull request. The tests use throwaway repos and a fake `gh`: each proof, a near miss for
   each (different indentation, different binary content, a commit added after the merge), each reason to keep a branch, a
   tip that moves mid-run, a failed tag, a failed lookup, and a restore.
2. **Documentation**, in the same pull request: `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md` (commands and recovery),
   `docs/REFERENCE.md` (full behaviour, test list), `docs/DOCUMENTATION_OVERVIEW.md` (navigation row),
   `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md` (when to run it) and `CHANGELOG.md`.
3. **First run.** Report on all repos for the Overtoad to read, then `--apply` on juniper-k8s (14 branches), restore one
   branch as a check, then `--apply` on the rest.

## 7. Decisions for the Overtoad

All three recommendations were accepted on 2026-12-30.

1. **Are local-only tags right?** Recommended: yes. Pushing would add about 600 tags to mostly public repos, to protect
   history whose content is already on `main`.
2. **What about the 647 landed branches held by worktrees?** Recommended: report them here and handle the worktrees as a
   separate task. Removing a worktree also deletes its ignored files, such as logs and `tmp/`, which the retention rule
   protects. Closing those worktrees and re-running this script would then close their branches.
3. **What about `util/prune_git_branches_without_working_dirs.bash`?** Recommended: keep the script and its tests, and mark
   it "do not run" in `docs/REFERENCE.md`. Removing it would delete its tests, which needs explicit approval.
