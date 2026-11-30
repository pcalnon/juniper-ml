# Review brief: consolidated plan v1.15.20, round 2 (the corrections), session 30dd287a, 2026-11-30

You are an independent, adversarial reviewer. Round 1 reviewed a first draft and found 1 BLOCKER, 1 MAJOR, 8 MINOR and
7 NIT (`tmp/s30dd287a/review1/findings.txt`). The session then rewrote the change to apply them and added new text
(the Overtoad's four rulings of 2026-11-30, a worktree archive, a hardened check script, and a handoff). **The fix
pass is the least trustworthy part of any change: assume the corrections introduced new errors, and hunt for them.**

## Where everything is

- Worktree: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/quiet-inventing-penguin`, now at
  juniper-ml `main` `8e27da33`, with UNCOMMITTED changes (`git status --short`, `git diff`):
  - `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md` (v1.15.19 -> v1.15.20, written by the
    writer below from `main`'s copy; compare with `git diff`);
  - `util/ad-hoc/2026-11-29_consolidated_plan_v1_15_20_first_swept_release.py` (the writer; new);
  - `util/ad-hoc/2026-11-29_swept_release_sha256_check.py` (the check; new; rewritten after round 1);
  - `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-30_one-artifact-sweep-plan-v1-15-20-first-swept-release-checked-fix-pass-13-next.md`
    (the session's handoff; new), if present when you start.
- Round 1's brief, findings and fixes: `tmp/s30dd287a/review1/`.
- The session's saved evidence: `tmp/s30dd287a/evidence/` (the equivalence proof's output, the word diff's, GHCR's
  manifest read, the `pypi` deployment's statuses); the check's runs: `tmp/swept-release-check/*/*/result.txt`.
- The Overtoad's rulings: the session's transcript holds them; their text, as the session quotes it, is in the plan's
  §6 (search `ruled 2026-11-30`). The dialog: asked 2026-11-29 23:46:54Z, answered 2026-11-30 00:33:05Z. The answers
  were: M11-C "Pin in fix pass 13 (Recommended)"; M11-E "Record digest, accept tag (Recommended)"; housekeeping
  (multi-select) "R41: the sweep's 3 worktrees", "R16: the 3 older worktrees", "R17: the guard's scratch dir"; merge
  "Yes, merge when green (Recommended)". Judge whether the plan and the handoff report them faithfully, label AND
  meaning, and whether anything reassigns owner-reserved work.
- The worktree archive: `/home/pcalnon/Development/python/Juniper/juniper-ml/tmp/worktree-archive-2026-11-30/`
  (`README.md`, `MANIFEST.sha256`, `LINKS.txt`, `SOURCES.tsv`, `remove_worktrees.bash`, `holders.py`), built by
  `tmp/s30dd287a/housekeeping/archive_tmp.py` (its log: `tmp/s30dd287a/housekeeping/archive_run.log`).

## What to attack

1. Each round-1 finding: was it applied correctly, and did its fix create a new defect (a wrong time, a count, an
   indentation that breaks the list, a sentence that now contradicts another passage)? Re-derive from primary sources.
2. The new text that round 1 never saw: the rulings in §6 and the header; the "What remains" additions; the archive
   outcome; the Validation record's v1.15.20 entry; "Changed by this plan"; the handoff. Every SHA, time, count, path,
   PR number and quote.
3. Scoping statements anywhere in the plan or handoff: "the first", "nothing has run", "no record", "every run since",
   "all 18", "four counts", "six worktrees", "done". Grep for them and check each against the source.
4. The check script as rewritten: can it PASS wrongly, or FAIL wrongly on another repository's publisher (cascor's
   three, recurrence's three, the ports' step names)? Read juniper-cascor `main`'s `.github/workflows/publish.yml` (and
   another port's) through `gh api` to compare job and step names with `EXPECTED_JOBS` and `REQUIRED_STEPS`.
5. The archive: does `SOURCES.tsv` say PROVED for all seven sources? Does `README.md` state what it holds and the
   retention rule, and flag R16's possibly substituted contents? Is `remove_worktrees.bash` safe (no `--force`; refuses
   when tmp/ is still present; lists ignored files before removal; keeps branches)? Do not run it with `--execute`.
6. Residue: does the handoff drop anything the predecessor handoff
   (`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_one-artifact-sweep-fix-pass-12-codeql-alerts-fixed-overtoad-items-next.md`)
   or the plan's "What remains" still lists? Could a fresh session act on the handoff alone?

## Rules

- Read-only, except that you WRITE exactly two files: `tmp/s30dd287a/review2/findings.txt` and
  `tmp/s30dd287a/review2/fixes.json` (under the worktree). A `.md` write is refused for you; use these names.
- Never write anything under `/tmp` (nor `/var/tmp`); scratch goes in `tmp/s30dd287a/review2/scratch/`.
- No git command that changes state; do not edit the plan, the scripts, the handoff or the archive; do not run the
  writer without `--check`; never run `remove_worktrees.bash --execute` (the dry run, without arguments, is allowed).
- Network: read-only GETs only. Never send a secret, token, email address or other personal detail anywhere.
- The host's `grep` is ugrep and honours `.gitignore` (a recursive grep skips `tmp/`): use `/usr/bin/grep`.
- Cite a time only when a tool printed it.

## Output

`findings.txt`, one block per finding, most severe first (ID R2-NN; SEVERITY BLOCKER|MAJOR|MINOR|NIT; WHERE; CLAIM;
EVIDENCE with the command and its output; FIX with exact replacement text), ending with
`TOTAL: <n> BLOCKER, <n> MAJOR, <n> MINOR, <n> NIT` and one paragraph on residue loss. `fixes.json`: a list of
`{"id", "file", "old", "new", "why"}` for each mechanical fix (`old` occurs exactly once in the file as it stands).
Your final message: the TOTAL line and one line per BLOCKER and MAJOR.
