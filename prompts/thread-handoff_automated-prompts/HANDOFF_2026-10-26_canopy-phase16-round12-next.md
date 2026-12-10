# HANDOFF 2026-10-26 — P2 canopy Lane A (the Linux host): Phase 16's rounds 10 and 11 done and frozen, the Overtoad's tmp/ rulings on the eleven /tmp PRs; next, round 12, then land Phase 16, then merge the /tmp PRs

> **SUPERSEDED** by `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (h1025), which
> lands with Phase 16's PR and, as this file's Scope line says, supersedes it once that PR merges; h1025's Supersedes
> line names this file. Session `7606dc65-6ffd-410e-a4e5-b79165e12042` ran round 12 from this file on 2026-10-27, and
> its successor, `HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md`, carried round 12's pass (Phase
> 16's Consensus record, in `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`); the lanes' scratch
> is in this worktree's gitignored `tmp/phase16-round12/`. Each later round follows h1025's Remaining step 1. None of
> its Overtoad questions was answered in that session; its merge approval was granted again there, and again in the
> session that wrote round 12's pass. Its account of #2360 (DIRTY, left so on purpose) and of the ten sibling PRs'
> heads is history: GitHub's own merge of `main` ended the DIRTY state on 2026-10-27, and all ten siblings merged by
> 2026-10-28 01:32Z (round 12's record; h1025's G-TMP step).

**Written**: 2026-10-26 by session `8f251e5a-b99a-4166-a0bc-57ef62ceceed` in juniper-ml worktree
`.claude/worktrees/distributed-giggling-clarke` on the Linux host. It started in `dazzling-honking-barto` and switched
with EnterWorktree. It wrote this at a phase boundary, after round 11's freeze, with round 12 briefed and not launched.
**Scope**: Phase 16's consensus rounds and its landing, as `HANDOFF_2026-10-26_canopy-phase16-round10-next.md` scoped
them, and the Overtoad's 2026-10-26 `tmp/` rulings on the eleven `/tmp` PRs. The Linux host's Lane A handoff for the work
after the merge is h1025 (`HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`), which
lands with the PR and supersedes this file once it merges.
**Predecessor**: `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`, in the tree since round 10 with a SUPERSEDED banner.
**Merge approval**: granted in this session (2026-10-26) for Phase 16's PR and for the eleven `/tmp` PRs once each is
green, juniper-ml#2360 last, after Phase 16 lands and #2360's baseline is regenerated. Approval is not carried across
sessions: confirm with the Overtoad before the first merge.

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A on the Linux host: finish Phase 16's consensus rounds, land its PR, then merge the eleven `/tmp`
PRs. Start from `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round12-next.md`
(juniper-ml). Read it in full, then h1025. Work in the SAME worktree,
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, branch
`docs/canopy-e2e-phase16` (EnterWorktree with `path` if the session starts elsewhere): it holds twelve local freeze
commits that exist nowhere else. Run the verification commands first. **No file is ever written under `/tmp`**:
scratch goes in this worktree's gitignored `tmp/phase16-round<N>/`, and every command that creates temp files runs
with `TMPDIR` set to juniper-ml's primary `tmp/` (55 characters). Never point `TMPDIR` at this worktree's `tmp/`: at 101
characters it is past the 75-character socket bound.

1. **Round 12.** Its briefs are ready and untracked: `reports/e2e-canopy-2026-09-02/drafts/lane16PR12_common_brief.md`,
   `lane16PR12A_phase16_port_brief.md` and `lane16PR12B_phase16_port_brief.md`. Launch two `general-purpose` agents in
   one message, each prompted with the full text of its lane brief.
2. **When both report:**
   - archive the reports with `util/ad-hoc/2026-09-23_archive_consensus_reports_by_round.py --round 1`, with
     `--session-dir` set to your session's directory under
     `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/`,
     `--marker "PHASE16-PORT-ROUND12-NO-RESUME-MARKER"`, title and intro as round 11's, and `--out` set to
     `reports/e2e-canopy-2026-09-02/consensus/2026-10-2X_validator_reports_phase16_port_round12.md`;
   - put 23 blob listings in `tmp/phase16-round12/blobs/`: round 11's 22, plus `git ls-tree -r 4dcd0cd7 --format=...`;
   - archive the lanes' probes with `util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py`:
     - dry run first, with one `--exclude` per Housekeeping directory and per copied tool;
     - split the excluded files with `…_excluded_by_content.py`;
     - run `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round r12`. It is all-or-nothing: hand-edit a refused
       form with a header line, then rerun;
     - run G5 by name on the new files (`python3 -B util/home_path_literal_check.py <files>`) and rewrite with
       `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py --apply`. A dict or a chained call is refused: edit it by
       hand with a marker line that gives the archived text;
     - grep for whole key markers, and run the email and secret scan.
3. **Round 12's pass.** Re-derive every finding at source before taking it.
   - Write `util/ad-hoc/2026-10-2X_phase16_ledger_round12_corrections.py` in round 11's form, anchored on `4dcd0cd7`,
     with round 12's record and its archive section.
   - Two things are owed whatever the lanes say:
     - this file's SUPERSEDED banner, an Edit outside the pass because the file is new to the tree;
     - this file named in h1025's Supersedes line, recipe ("rounds 10 and 11 from `…round10-next.md`, and round 12 from
       `…round12-next.md`") and Changed list, in the PR body draft's Files, and in round 12's ledger record.
   - Gates:
     - the triage reads 86 / 64 / 1 / 2 / 19 (5 open P1, 14 open P2);
     - `…_orchestrator_table_cells.py` passes on every touched file;
     - no line the pass touches is over 512 characters (check whole lines);
     - run `git add -A`, then pre-commit over `git diff --cached --name-only f694a450` with `SKIP=juniper-check-doc-links`,
       through `…_orchestrator_precommit_files.py --pre-commit /opt/miniforge3/bin/pre-commit`;
     - run the link checker separately: `PYTHONPATH=juniper-doc-tools python3 -B -m juniper_doc_tools` with the hook's
       arguments and `--exclude tmp`, in a command of its own;
     - G5 over the whole scope;
     - the CodeQL prescreen on every `.py`;
     - the email and secret scan, which should show the 7 known false positives.
   - Freeze with `git -c commit.gpgsign=false commit -F <message file>`.
   - Repeat until a round changes no number, disposition or owed action (§4 of
     `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`).
4. **Land Phase 16 first,** with h1025's Remaining step 1. Then:
   - merge the ten sibling `/tmp` PRs once each is green, after an `update-branch` where one is BEHIND;
   - then #2360, last:
     - resolve its `CHANGELOG.md` conflict with `main` (round 12's Lane B is asked how, since API commits have a
       single parent; likely by putting `main`'s entries verbatim on #2360's branch so that `update-branch` merges
       cleanly);
     - bring `main` in;
     - regenerate its G-TMP baseline on a fresh checkout of its head, never this worktree
       (`python3 util/tmp_path_literal_check.py --update-baseline`). Check that the diff only adds Phase 16's files or
       lowers entries for cleaned ones;
     - update its convention doc's §4.6 figures, push signed, wait for CI, and merge.
   - Use `python3 util/safe_merge.py --pr N --repo R --execute` for each merge, and read its `MERGED` line.
   - Then update the memory, and message turing's `canopy` session as h1025 says.

## Completed (this session)

- **Round 10** (two lanes on `0f552d03`). Lane 16P-R10A: 3 MAJORs, 6 MINORs, 8 NITs. Lane 16P-R10B: 5 MAJORs, 4 MINORs,
  4 NITs. The pass makes 44 substitutions in 7 files; the freeze is `6a098df8`. It found:
  - the `TMPDIR` bound is at most 75 characters, not "under 80". The forkserver socket's path is `len(TMPDIR) + 32`
    and binds only up to 107 bytes, so 76 to 79 characters neither binds nor falls back (measured);
  - removals now wait for the Overtoad's retention ruling;
  - the G-TMP step works in both merge orders, and never runs `--update-baseline` in this worktree;
  - the leg restart now has its exact `up` command.
- **Round 11** (two lanes on `6a098df8`, resumed after a session limit). Lane 16P-R11A: 5 MINORs, 5 NITs. Lane 16P-R11B:
  2 MAJORs, 5 MINORs, 9 NITs. The pass makes 44 substitutions in 7 files; the freeze is `4dcd0cd7`. It found:
  - the kill rule's O13 exception had read as allowing `util/kill_all_pythons.bash`, which kills the legs. It is now
    only the stack's own `--down`/`--up` on the trio's ports;
  - copy-first now comes before every removal;
  - the line pin is complete, the demo-stop command is given, and round 10's orchestrator scripts are archived as
    `r10_o_*`.
- **The Overtoad's `tmp/` rulings**, recorded in the parent `Juniper/AGENTS.md`, `~/.claude/CLAUDE.md` and auto-memory:
  - the doc-link checker passes `--exclude tmp` everywhere;
  - pytest does not ignore `tmp/`;
  - Docker build contexts ignore it;
  - full-tree and log copies may live there;
  - retention: keep a work arc's `tmp/` files until no arc or record needs them and they are archived;
  - **revised the same day:** a counting script searches the repo with `tmp/` excluded, or `tmp/` alone, both only for
    a stated edge case.
- **juniper-ml#2360:** `02e46ae0` (the rulings), `8563b535` (the 75-character bound) and `edb1d0fe` (the revised
  counting ruling, a §11 owed inventory and the sweep's two modes). It is DIRTY on `CHANGELOG.md` against `main`'s #2364,
  left unresolved so that it cannot merge before Phase 16.
- **The ten sibling PRs** each carry a rulings commit and a revised-ruling commit, and each PR body holds that repo's
  counting-script inventory. Seven sites in canopy, cascor, data and deploy still need an explicit `tmp/` exclusion;
  no script was modified.
  - The eight with CI are GREEN on their new heads: canopy#774 21/21, recurrence#225 10/10, deploy#263 12/12, data#494
    22/22, data-client#244 20/20, cascor#728 24/24, cascor-client#187 20/20, worker#217 22/22.
  - Those eight are BEHIND `main` with no conflicts, so each needs `update-branch` before its merge.
  - k8s#14 and slacker#1 have no CI and are CLEAN.
  - CHANGELOG conflicts in cascor, data and data-client were resolved by signed fix commits, each checked with
    `git merge-file`.

## The Overtoad questions still open

O13 (the trio), the legs' leave to keep logging under `/tmp`, a terminal `TMPDIR` hook, the stray cached tool output
holding an email address (`HANDOFF_2026-10-26_canopy-phase16-round10-next.md`), and canopy's five reflog-only commits
(O2).

## Key context and traps

- **Freezes**, all on `docs/canopy-e2e-phase16` only: `3050eaec` … `0f552d03`, `6a098df8` (round 10) and `4dcd0cd7`
  (round 11; full sha `4dcd0cd7d80c985edadda12d97fc07d96a9cedd2`). The base is `f694a450c4efa9fcc4cc9b4427da6826f7122a79`.
- **`main`** at `ecc05079`: 41 commits and 144 paths since the base, none of them this branch's (round 11, Lane B).
- **The shell guard** refuses:
  - loops that run `gh` or git;
  - `sed` driven by variables;
  - git inside `python -c`;
  - a `PYTHONPATH=` prefix next to computed operands.

  `cd` persists across calls, so use absolute paths.
- **`py_compile` writes `.pyc`** even under `-B`. Delete the ones it makes in `util/ad-hoc/__pycache__/`.
- **The scratch from rounds 8 to 11** is in this worktree's `tmp/`. The retention ruling keeps it until it is
  archived, or no longer needed.
- **turing's Phase 17 session** is `canopy` in ListAgents.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke
echo "TMPDIR=[$TMPDIR]"     # juniper-ml's primary tmp/ (55 characters)
git status --short          # untracked: the three lane16PR12 briefs and this file
git log --oneline -3        # 4dcd0cd7, 6a098df8, 0f552d03
git log -1 --format=%G?     # N: a local freeze
python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7     # 86 / 64 / 1 / 2 / 19, open P1 5, open P2 14
gh pr list --repo pcalnon/juniper-ml --head docs/canopy-e2e-phase16 --state all   # [] until landing
gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergeStateStatus,headRefOid  # OPEN, DIRTY, edb1d0fe
python3 tmp/tmp-rulings-2026-10-26/pr_states.py            # the eleven /tmp PRs
ss -ltnpH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '
grep -H . ~/.local/state/juniper-experiments/e2e-trio-2026-09-22/*.pid ~/.local/state/juniper-experiments/e2e-legs-2026-10-10/*.pid
ls tmp/phase16-round11/
```

## Git state

- **juniper-ml, this branch:** `docs/canopy-e2e-phase16` is at `4dcd0cd7`. There is no remote branch and no PR, and
  nothing is staged. Untracked: round 12's three briefs and this file.
- **juniper-ml#2360:** branch `fix/repo-tmp-dir-2026-10-26`, head `edb1d0fe`, DIRTY. The juniper-ml agent's worktree is
  `.claude/worktrees/agent-a0e8e080c2d088f1a`, with its evidence in juniper-ml's primary
  `tmp/tmp-rulings-2026-10-26/ml2360/`.
- **The ten sibling PRs:** one branch each. Their heads at handoff:

  | PR | head |
  |---|---|
  | canopy#774 | `d14e688e` |
  | recurrence#225 | `5bbdd6e8` |
  | deploy#263 | `0058f817` |
  | k8s#14 | `dfe6f835` |
  | slacker#1 | `6d13f3ad` |
  | data#494 | `733e661e` |
  | data-client#244 | `d59bc2c7` |
  | cascor#728 | `6421c2e4` |
  | cascor-client#187 | `81033bf0` |
  | worker#217 | `094c0fbb` |

  The agent's evidence is in this worktree's `tmp/tmp-rulings-2026-10-26/siblings/<repo>@r2/`.

## Changed by this session

- **Phase 16:**
  - the two passes, `util/ad-hoc/2026-10-26_phase16_ledger_round{10,11}_corrections.py`;
  - their edits to the ledger, h1025, the parent, h1021, the round-8 and round-10 handoffs, the PR body draft and
    `probe_archive_runs.md`;
  - `util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py` (docstring);
  - 42 lane probes, `util/ad-hoc/2026-10-26_phase16_r1{0,1}_*.py`, and 3 orchestrator scripts, `…_r10_o_*.py`;
  - the round-10 and round-11 report archives;
  - the `lane16PR1{0,1,2}*` briefs;
  - the round-10 handoff's banner;
  - this file, untracked.
- **Outside the repo:** `~/.claude/CLAUDE.md`, `Juniper/AGENTS.md` (backups in juniper-ml's primary
  `tmp/tmp-rulings-2026-10-26/backups/`), and, in auto-memory, `feedback_never_write_to_tmp_use_repo_tmp.md`,
  `project_canopy_e2e_validation_arc_2026-08-08.md` and `MEMORY.md`.
