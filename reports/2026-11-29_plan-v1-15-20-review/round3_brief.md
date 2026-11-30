# Review brief: consolidated plan v1.15.20, round 3 (narrow), session 30dd287a, 2026-11-30

You are an independent, adversarial reviewer. Two rounds have run (`tmp/s30dd287a/review1/`, `tmp/s30dd287a/review2/`:
briefs, findings, fixes). Round 2 found 0 BLOCKER, 3 MAJOR, 4 MINOR and 5 NIT; the session applied its fixes and then
wrote NEW text and tools that no round has seen. The Overtoad's merge approval is conditional: "once its required checks
pass on the current head and its independent review leaves no BLOCKER or MAJOR open". Your job is narrow: (1) say
whether each of round 2's three MAJORs is closed, and (2) attack the new work. Assume the new work is wrong until checked.

## Where everything is

- Worktree: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/quiet-inventing-penguin`, at juniper-ml
  `main` `f63ccdf2`, with uncommitted changes (`git status --short`, `git diff`): the plan
  (`notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`, regenerated from `main`'s copy by the
  writer `util/ad-hoc/2026-11-29_consolidated_plan_v1_15_20_first_swept_release.py`), the check
  `util/ad-hoc/2026-11-29_swept_release_sha256_check.py`, the handoff
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-30_one-artifact-sweep-plan-v1-15-20-first-swept-release-checked-fix-pass-13-next.md`,
  and `reports/2026-11-29_plan-v1-15-20-review/` (rounds 1 and 2, verbatim).
- The archive: `/home/pcalnon/Development/python/Juniper/juniper-ml/tmp/worktree-archive-2026-11-30/`. New since round 2:
  `README.md`'s section "Uncommitted files outside `tmp/`"; `archive_uncommitted.py` and its log; `explain_unexplained.out`;
  `<name>/uncommitted/`, `<name>/uncommitted.tsv` and `<name>/uncommitted.MANIFEST.sha256` for each of the six worktrees;
  `verify_archived.py`; and `remove_worktrees.bash` version 2 (version 1 is now `remove_worktrees.v1.bash`).
- The six worktrees still exist under `juniper-ml/.claude/worktrees/` (their `tmp/` was moved into the archive).

## What to check

1. Round 2's MAJORs, each closed or not, with evidence:
   - R2-01: does the check now accept all three install-step names and juniper-data's `notify-consumers` job, and still
     fail what it should? (A dry harness on the judging code is enough; a live run on ci-tools 0.10.0 must still PASS.)
   - R2-02: do the plan and the handoff now describe the removals' real state, matching the archive and a fresh dry run?
   - R2-03: is the merge ruling quoted with its condition everywhere it is reported?
2. The classification in `archive_uncommitted.py` / `uncommitted.tsv`: can a real uncommitted change be classed
   `rename-only`, `on-main`, `on-main-history` or `rename-only-link-copy` wrongly? Sample entries of each class and
   re-derive them; read the residual 19 in `explain_unexplained.out`. Is "no uncommitted work was found" defensible?
3. `verify_archived.py` and `remove_worktrees.bash` v2: could `--execute --force-archived` remove a worktree whose
   content is not all archived (a file dirtied after the archive, a staged change, a deleted file, an ignored file, a
   path with odd characters, a submodule)? Run the dry runs (`bash .../remove_worktrees.bash` and
   `bash .../remove_worktrees.bash --force-archived`), which change nothing. NEVER pass `--execute`.
4. The new and changed text in the plan's §6 (search `v1.15.20`), its Validation record entry, the archive README's new
   section and the handoff: every count, path, class name and claim, against the TSVs and the files.

Placeholders to ignore (filled after this round): `PRNUM`, `ROUND3_OUTCOME`, `REMOVAL_STATE` and `MEMORY_CHANGES` in
the handoff; the literal `_ROUND3_` in the plan's Validation record; and the empty gates line. Report any other.

## Rules

- Read-only, except that you WRITE exactly two files: `tmp/s30dd287a/review3/findings.txt` and
  `tmp/s30dd287a/review3/fixes.json` (under the worktree). A `.md` write is refused for you; use these names.
- Never write anything under `/tmp` (nor `/var/tmp`); scratch goes in `tmp/s30dd287a/review3/scratch/`.
- No git command that changes state; edit nothing; never run `remove_worktrees.bash --execute`.
- Network: read-only GETs only. Never send a secret, token, email address or other personal detail anywhere.
- The host's `grep` is ugrep and honours `.gitignore`: use `/usr/bin/grep`. Inside `xargs`, write plain `grep`.
- Cite a time only when a tool printed it.

## Output

`findings.txt` (ID R3-NN; SEVERITY BLOCKER|MAJOR|MINOR|NIT; WHERE; CLAIM; EVIDENCE; FIX), first a three-line verdict on
R2-01, R2-02 and R2-03 (CLOSED or OPEN, why), ending with `TOTAL: <n> BLOCKER, <n> MAJOR, <n> MINOR, <n> NIT`.
`fixes.json`: `{"id", "file", "old", "new", "why"}` per mechanical fix (`old` once in the file as it stands). For the
plan, give the writer's fix too (the plan is regenerated from the writer). Final message: the three verdicts, the
TOTAL line and one line per BLOCKER and MAJOR.
