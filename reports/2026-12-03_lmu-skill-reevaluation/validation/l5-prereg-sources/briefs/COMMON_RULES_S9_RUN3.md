# Session-9 third-run addendum to COMMON_RULES.md, COMMON_RULES_S2.md to COMMON_RULES_S9.md and COMMON_RULES_S9_RUN2.md (2026-12-13, orchestrator session 671f83d8)

Read tmp/reeval/briefs/COMMON_RULES.md, then COMMON_RULES_S2.md to COMMON_RULES_S9.md in order, then
COMMON_RULES_S9_RUN2.md, then this file: all eleven bind you, as amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor.

## What changed since COMMON_RULES_S9_RUN2.md
- **Session 9 has three runs.** The second run (orchestrator cc488944) died at about 2026-12-12T16:34Z (its transcript's
  last write 16:33:54Z), and its two lanes with it: lane D5's second run while still reading (its LOG.md steps R1 to
  R4, nothing else written) and lane L5D's second run at its restart line (its draft is still the first run's header
  and Part 0). The Overtoad reports that a previous instance ended uncleanly through the out-of-memory killer. The
  third run (orchestrator 671f83d8, launched 2026-12-13T11:11Z, moved into this worktree by EnterWorktree(path))
  continues session 9's work. Records say "session 9" for all three runs, and "first", "second" or "third run" where it
  matters. Where a session-9 brief names orchestrator 81b9126f or cc488944, read "session 9".
- **The UTC date is now 2026-12-13.** A script created from now on is named util/ad-hoc/2026-12-13_lmu_reeval_<line>_*.py
  and carries "Created: 2026-12-13". A document a lane of the first run created on 2026-12-12 keeps that Created date.
  Take every time from `date -u` at the moment you use it, never from memory or from another file.
- **Main is unchanged since the second run**: 1740b5c1 (juniper-ml#2953), and the worktree is at it, clean. v1.4 binds
  (sha256 03cfac65...).
- **Memory.** Keep your footprint modest so the host does not run out of memory again: run at most two sub-agents of
  your own at a time; in Python, load one large file at a time (line L1's catalogue.json is 7.8 MB) and free it before
  the next; read large files by section (sed -n, grep -n) rather than whole; never start a model, a harness, a
  simulation or a second Python process that holds a large file while another one does.
- **Checkpoint as you go.** Log after every step (time from `date -u`), and write each deliverable to disk as soon as it
  is complete rather than all at the end: a session can end without warning, and the next run continues from what is
  on disk. A dead run's partial files are notes, never results (COMMON_RULES_S9_RUN2.md).
- **Never overwrite a file you did not create in this run** (COMMON_RULES_S9_RUN2.md): that includes every file of the
  first and second runs. Check that a path does not exist before any Write; if it does, write beside it under a new
  name and say so in your log.
- Peers on the host now (2026-12-13T11:14Z): session 9d9de773 (the closed R1 to R5 arc's closing handoff, worktree
  drifting-munching-aurora) and session e2244c3d (flood-4, worktree hidden-scribbling-toast). Neither holds this arc.
  Never message another session.
- Unchanged: no experiment stacks, suites, orphan reaper or KILL_WORKERS; edit no file under juniper-recurrence/ or
  juniper-data/; no git writes; never write under /tmp or /var/tmp.

## Correction (2026-12-13T11:18Z, orchestrator; the time from date -u)
- The earlier runs were not ended by the out-of-memory killer. A peer session established (its memory note
  reference_kill_helper_mutant_killed_the_desktop.md, 2026-12-13T11:17Z) that at 2026-12-12T15:57:08Z and 16:33:54Z a
  mutation test of another arc's process-killing helper (juniper-ml#2947's kill_by_env) sent SIGKILL to every process of
  the user, logging the desktop out: the first run's "exit" at about 15:57:08Z and the second run's death at 16:33:54Z
  are those two kills. The kernel log has no out-of-memory event; the host did not reboot; the mutant was restored on
  2026-12-13. The memory rules above stay (they cost little), but they are a precaution, not a known cause. Never run a
  test of a process-killing helper.
