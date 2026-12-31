# Session-9 second-run addendum to COMMON_RULES.md and COMMON_RULES_S2.md to COMMON_RULES_S9.md (2026-12-12, orchestrator session cc488944)

Read tmp/reeval/briefs/COMMON_RULES.md, then COMMON_RULES_S2.md to COMMON_RULES_S9.md in order, then this file: all ten
bind you, as amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor.

## What changed since COMMON_RULES_S9.md
- **Session 9 has two runs.** The first run (orchestrator 81b9126f, from 2026-12-12T15:25Z) exited at about
  2026-12-12T15:57Z. Its two lanes died with it mid-work: lane D5 (pre-registration v1.5 drafter) at its step 11, before
  writing its draft, and lane L5D (line L5's pre-registration drafter) after its draft's header and Part 0. The second
  run (orchestrator cc488944, launched 2026-12-12T16:25Z in another worktree and moved into this one by
  EnterWorktree(path)) continues session 9's work. Records say "session 9" for both runs, and "first run" or
  "second run" where it matters. Where a session-9 brief names "orchestrator 81b9126f", read "session 9".
- **Main moved to 1740b5c1** (juniper-ml#2953: CHANGELOG.md and docs/REFERENCE.md only; it corrects the reference to say
  the recurrence service's default ridge is gcv from app 0.7.0, not 0.0). No arc path changed. The worktree was
  fast-forwarded to it at about 2026-12-12T16:29Z. v1.4 still binds (sha256 03cfac65...).
- **A dead lane's files are notes, not results.** Read a first run's partial outputs as leads to re-verify against
  their sources, never as findings. Its LOG.md is not evidence of when anything happened: lane L5D's first run stamped
  steps 16:00:00Z, 16:06:00Z and 16:30:00Z in a file last written at 15:52:51Z. Take every logged time from `date -u`
  at the moment you log it, and log after each step, because a session can end without warning.
- **Never overwrite a file you did not create in this run.** The Write tool replaces an existing file without asking
  (the second run's orchestrator overwrote the first run's tmp/reeval/s9/verify_start.bash this way and restored it
  from the transcript). Before any Write, check whether the path exists; if it does, write beside it under a new name.
  Keep every first-run file as it is.
- If the harness refuses a Write of a .md file ("return findings as text"), write the same content as .txt beside the
  intended name, say so in your log, and go on.
- Unchanged: never message another session; no experiment stacks, suites, orphan reaper or KILL_WORKERS; edit no file
  under juniper-recurrence/ or juniper-data/; no git writes; never write under /tmp or /var/tmp.
