# HANDOFF 2026-11-04 — P2 canopy Lane A (the Linux host): Phase 16's round 26 applied and frozen (`bec1f529`); round 27 reported and archived (both lanes SOUND-WITH-FIXES, no MAJOR; Lane 16P-R27A's MINOR 1 changes a count, nine to eight; Lane 16P-R27B's MINOR 1: `main`'s consolidated plan records O13's pull ruling in wider words than the Overtoad's question); round 27's pass next, then round 28, then land Phase 16, then #2360 last

> **SUPERSEDED** by `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (h1025), which
> lands with Phase 16's PR and supersedes it once that PR merges; h1025's Supersedes line names this file. Session
> `4b76a357-19bf-45d3-a1b8-e27d34a55c12` wrote and froze round 27's pass from this file on 2026-11-06
> (`util/ad-hoc/2026-11-06_phase16_ledger_round27_corrections.py`; round 27's record, in Phase 16's Consensus record
> of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`). Its "about 01:10Z" is its writing's time,
> its file's time, 2026-11-06 09:41:52Z, its update's, and its line numbers are `bec1f529`'s. The "111–116" it gives
> from Lane 16P-R27B for the other header lines of lane `o`'s first archive were 106 to 118 (each file's second line)
> and 111 (its third), as in the second archive (round 27's record). Its 55 open PRs (203 paths counted by PR, 83
> distinct) were 63 at 2026-11-06 10:10Z (237 and 91), 39 of them sharing a path with #2360 (round 27's record); its
> "no HEAD moved" held until 09:54:15Z that day, when the juniper-ml primary's HEAD went to a signed commit on its
> branch, `3c6158a3`, back to `main` at 09:54:58Z and to `8d553b41` by `pull origin` at 09:55:01Z, each by no
> recorded actor, and its other facts since the freeze still held at 10:10Z (round 28, Lane 16P-R28A's MINOR 1 and
> Lane 16P-R28B's MINOR 1 and MINOR 2). The "wider words" of its title are other words than the Overtoad's question, the
> plan's A5 row naming the trio's primaries (the parent's O13; round 28, the class of Lane 16P-R28B's NIT 3). Its
> "the plan's next version narrows its wording" (`:97`) and "`main`'s plan is to narrow its wording" (`:187`), both
> at `2c433c1b`, were overtaken: v1.15.12 (juniper-ml#2467, open from 09:56:09Z) merged at 12:54:35Z without the
> narrowing, and, on the Overtoad's ruling of 13:17:53Z, the plan's arc was told and carried it in v1.15.13,
> juniper-ml#2498, merged at 14:34:19Z (the parent's O13; round 29, Lane 16P-R29B's NIT 2). Its merge approval was
> granted again on 2026-11-06, in the session that wrote the pass.

**Written**: 2026-11-05 about 01:10Z by session `0b8fa86a-0820-4715-b3e5-d91721b055be`, in juniper-ml worktree
`.claude/worktrees/distributed-giggling-clarke` on the Linux host. The session took its task at 2026-11-04 23:14:44Z
from `HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md` ("r26rp"), wrote and froze round 26's pass
(`bec1f529`, 23:54:32Z), launched round 27 at 00:09Z, archived its reports and probes, and wrote this at a phase
boundary: round 27's pass is not yet written. File names use the local date (2026-11-04); times are UTC. Updated
2026-11-06 at 09:41Z with the Overtoad's answer to the question this session asked at its end (step 1).
**Scope**: as its predecessor's: Phase 16's consensus rounds, its landing, and juniper-ml#2360.
**Merge approval**: the Overtoad granted it in this session's task prompt ("merge approval granted", 2026-11-04
23:14:44Z), for Phase 16's PR and #2360. It does not carry across sessions: confirm with the Overtoad before the first
merge.

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A on the Linux host: write and freeze round 27's pass on `bec1f529`, then run round 28 (round 27
changes a number, and records the Overtoad's 2026-11-06 ruling on Lane 16P-R27B's MINOR 1), and more rounds until one
changes no number, disposition or owed action; then land Phase 16, then juniper-ml#2360 last. Start from
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md`
(untracked in the worktree below). Read it in full, then the round-27 report archive
(`reports/e2e-canopy-2026-09-02/consensus/2026-11-04_validator_reports_phase16_port_round27.md`, untracked) and round
26's record (the last entry of Phase 16's Consensus record in `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`).

Work in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke` on branch
`docs/canopy-e2e-phase16`. First check with `ListAgents` that no live session works there (this session,
`canopy-phase16-round26-reports-in-pass-next`, will be idle), and run the verification commands. **No file is ever
written under `/tmp`.** Scratch: `tmp/phase16-round27/` (`o/`, `orch/`).

1. **Run the ask sweep first** (`python3 -B util/ad-hoc/2026-11-04_phase16_r25_o_r25_ask_sweep.py 2026-10-25`). This
   session asked the Overtoad Lane 16P-R27B's MINOR 1 question at 2026-11-05 01:08:12Z (its transcript's line 2029), and
   the Overtoad answered at 2026-11-06 09:40:25Z (line 2033): "Four primaries only (Recommended)", the option's text
   being "The ruling covers cascor, data, data-client and recurrence, as asked. The canopy primary stays open, and
   the consolidated plan's next version narrows its wording." Round 27's pass records it in the parent's O13 and C6.
2. **Re-derive at source every finding not yet re-derived** (list below), before taking it.
3. **Round 27's pass**, `util/ad-hoc/<the local date>_phase16_ledger_round27_corrections.py`, anchored on `bec1f529`,
   built as round 26's was. The tools are in `tmp/phase16-round27/o/`, copied from round 26's (`o/r27_copy_tools.py`).
   Still owed there:
   - `r27_build_pass.py`: its constants (`FILES`: only the files the spec uses; `R27_RECORD`, `R27_ARCHIVE`; the
     template's name; `PASS`) and its docstring's round words.
   - `r27_spec_build.py`: its docstring's round words (its code is round 26's, which `r27_test_builder.py`'s T5
     checks).
   - `r27_test_builder.py`, moved one round on: T1 rebuilds round 26's spec from `tmp/phase16-round26/orch/r26_spec_src.txt`
     with `1956d8d9`'s 8 files extracted to `orch/tree_1956/`; T2 rebuilds round 25's with round 26's `tree_c356/`; T5
     compares against round 26's builder.
   - `r27_rebuild_and_gate.bash`: `BASE` `bec1f529`, the replay as `pass_r27.py`, the width gate's OVER filter on the
     round-27 report archive; the rest is round 26's (arrays; the marker scan reads the pinned rev's hook by `db.db`).
   - Then write `orch/r27_src_{h1025,ledger,parent,rest}.txt`, `orch/r27_record_src.txt`, `orch/r27_archive_src.txt`
     and the template parts from round 26's. **Every trial runs the FULL build.**
   - Stage every new file, measure the PR's paths and the link check unapplied, archive lane `o` before the final
     build (a label of at most 450 characters: the header's first line is 62 plus the label), archive
     `r27_rebuild_and_gate.bash` by hand with `o/r27_archive_bash.py`, then run `o/r27_rebuild_and_gate.bash <PR paths>
     <link-checked files> <lane o's scripts> <lane o's excluded>` on the final regeneration, then pre-commit with
     `SKIP=juniper-check-doc-links` (`util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py`) and the citation
     sweep. **Re-probe `main` right before the final build**: it moved four times during round 26's pass and launch.
   - Freeze with `git -c commit.gpgsign=false commit -F <file>`.
4. **Round 28**, briefed from round 27's (`reports/e2e-canopy-2026-09-02/drafts/lane16PR27_common_brief.md`,
   `lane16PR27{A,B}_phase16_port_brief.md`), built by a copy of `o/r27_build_common_brief.py` from
   `orch/r27_common_{head,since}.md` and `orch/r27_open_prs.txt`. Re-probe all four `main`s, the open PRs, #2360, the
   reflogs and the legs right before the launch, and run the ask sweep. Launch each lane as a `general-purpose` agent
   with its brief verbatim as the prompt.
5. **If a round changes nothing**, land Phase 16 by h1025's Remaining step 1, **then #2360 last** by its G-TMP step,
   fetching `main` and #2360's head first. Add no driver default before the Overtoad rules on the menu. Then update the
   auto-memory arc entry and message turing.

## What round 27's pass must take (line numbers `bec1f529`'s; copies in `tmp/phase16-round27/orch/`: `parent_bec1.md`, `h1025_bec1.md`, `ledger_bec1.md`, `archive_bec1.md`, `r25f_bec1.md`, `r26rp_bec1.md`)

- **Lane 16P-R27A's MINOR 1, re-derived.** Round 25's pass has 23 `# ==== ` comments: 14 name a lane, 8 the round-25
  handoff's Owed (`:253`, `:295`, `:320`, `:554`, `:564`, `:778`, `:787`, `:793`), and the ninth without a lane is the
  record's (`:581`). So round 26's record's "nine comments" (ledger `:16276-16277`), its "but for one figure"
  (`:16230`) and r26rp's `:112` ("9 of its 23") are wrong. The lane's text is the fix (ledger twice; r26rp's banner).
- **Lane 16P-R27A's MINOR 2, re-derived** (Lane 16P-R27B's NIT 7, first half). Lane `o`'s first archive (dry 23:45:19Z,
  real 23:45:36Z; a 469-character label put each file's first header line at 531) is recorded only in the freeze
  message, which never lands; the second ran at 23:50:48Z (435, so 497). Places: the archive record `:978-980` and
  ledger `:16210`. Lane B adds: the freeze message's "every header line at 531" is loose (the others are 111–116);
  record it, since the message cannot change.
- **Lane 16P-R27B's MINOR 1, re-derived.** Parent `:562-563` says the plan's v1.15.11 "records the ruling"; at
  `8d553b41` the plan's `:613` says "who pulls the primaries … a primary checkout", `:817` "Who pulls the primaries",
  and its A5 row (`:1065`) "the trio, and who pulls its primaries; … who pulls them ruled 2026-11-03", which read alone
  cover the canopy primary. The question named only cascor, data, data-client and recurrence. The lane's text is the
  fix, with the Overtoad's answer of 2026-11-06 (step 1): the ruling covers the four primaries only, the canopy
  primary stays open, and the plan's next version narrows its wording, which is the plan's arc's to do on `main`
  (owed to it, not to this branch).
- **Lane 16P-R27B's MINOR 2, not yet re-derived.** r25rp's title (`:1`) says "the Overtoad ruled O13's "who pulls"",
  unqualified, and its banner is silent; round 26 qualified r25f's title the same way. The lane's text is the fix.
- **NITs, not yet re-derived:**
  - Lane 16P-R27A's NIT 1 = Lane 16P-R27B's NIT 3: r26rp's banner leaves its `main` (`8a6e2213`, then `a5eac4e5` at
    23:46:34Z, before the freeze) and its 45 open PRs (49 at 23:48Z) undated; its banner text was written at 23:53Z.
    Lane A's NIT 1 also: r25f's "no HEAD moved after 09:29:39Z" (`:83`) undated (the 21:03:09Z canopy fetch, the
    22:55:02Z checkout, the 23:19:33Z data fetch).
  - Lane A's NIT 2: h1025 `:514-515` puts `(:647)` after `e2e_canopy_leg_restart.bash`; it is p1wave's line.
  - Lane A's NIT 3, re-derived: round 26's two new handoffs' short lines, banners excluded: r25f `:34`, `:44`, `:58`,
    `:88`, `:93`, `:95`, `:106`, `:142`; r26rp `:47`, `:66`, `:141`. Record.
  - Lane A's NITs 4 and 8: the round-26 pass docstring's source claim against its record comment (`:452`), and the
    builder's "and nothing else". Record only.
  - Lane A's NIT 5 = Lane B's NIT 6 (first half): ledger `:16247` drops C6's "whether to restart the trio". Lane B's
    NIT 6 (second half): C6's "(O13; round 20 of Phase 16's review)" now also covers the P3-05 clause.
  - Lane A's NIT 6: ledger `:16191-16192` "which were 36" → "round 24's 35 and `c356c26c`'s, 36 in all".
  - Lane A's NIT 7 = Lane B's NIT 2: h1025 `:162` "moves only when a session fetches": pulls move it too
    (2026-11-04 01:21:42Z and 09:16:01Z, in the juniper-ml primary).
  - Lane B's NIT 1: item 29's "up to a second after `build_date` (`:115`)" (ledger `:16469-16470`, h1025
    `:494-495`): typical, not bounded (`:109` keeps an inherited `JUNIPER_CANOPY_BUILD_DATE`); the cite moved.
  - Lane B's NIT 4: r26rp `:8` "The pass took Lane 16P-R26A's NIT 6": it was recorded, changing no file.
  - Lane B's NIT 5: round 26's record's "Recorded, not changed" (`:16282-16283`) omits round 25's record's `:16083`
    ("which the Overtoad had ruled outside the branch's records", at `1956d8d9`), the same class.
  - Lane B's NIT 7 (second half): the archive record's Round 26 G-TMP line (`:946-947`): `:63` of each probe is a
    comment naming only `/tmp`.
- **Owed besides:**
  - the facts since the freeze (below), with Lane B's #2458 and #2459, opened before the freeze (23:48:47Z, 23:51:30Z);
  - Lane A's "could not check": the current `tmp/phase16-round26/orch/banner_*_repl.txt` were regenerated at 00:00:07Z,
    after the freeze, to equal the frozen banners (the second placements replaced the banner lines with the `_q` files);
  - this file, bannered at the next freeze (`cp -p` it into `orch/` first). No round-26 frozen handoff exists: this
    session ran round 27 from r26rp. So h1025's Supersedes line goes to twenty-four, its recipe gains "and round 27 from
    that file too, its pass from" this file, and its Changed list and the PR body draft's Files name this file;
  - the G5 account becomes 97 (90 by the tool, 7 by hand): h1025's G5 paragraph, the ledger's Instruments, the PR body
    draft, the record and the archive record.

## Round 27's archive (for the record and the archive section)

- **Reports:** `o/r27_archive_reports.py`; Lane 16P-R27A 13,058 characters, Lane 16P-R27B 14,262; neither resumed.
- **Probes:** `o/r27_archive_lanes.py`, with the excludes from each Housekeeping (lane `a`: `ex`, `replay`,
  `frozen_bec1`, `x1956`, `xc356`, `xda8a`, `arch`, `r26paths`, `sc`, `triage`, `cnt`, `build`, `tbuild`,
  `tbuild_raise`, `tbuild_grow2`, `gh`, `__pycache__`; lane `b`: `ext_bec`, `ext_1956`, `cnt`, `arch_r26`, `replay`,
  `replay_bec`, `gate`, `triage`, `__pycache__`; all as `<dir>/*`).
  - It printed `TOTAL archive=32 left-out-copies=0 excluded=270 refused=0`, by the dry run and the run alike; the two
    outputs (`tmp/phase16-round27/r27_archive_{dryrun,run}.txt`) are byte-identical.
  - 17 and 15 probes, as `util/ad-hoc/2026-11-04_phase16_r27_{a,b}_*.py`. Blob listings: round 26's 37, and
    `bec1f529`'s (`listings 38`).
- **By content:** 266 recognised and 4 not. **By blob** (`orch/listings/`, round 26's 12 and `bec1f529`'s; links in
  `orch/lanes_as_r14/`): none of the 4 is a copy. Lane `a`'s `build/…/r19_wrap_{items,spans}.py` are byte copies of
  round 19's scratch tools (`tmp/phase16-round27/r27_unrecognised_cmp.txt`); its `tbuild_raise/` and `tbuild_grow2/`
  `r22_spec_build.py` are mutated controls.
- **CodeQL fixer** (`--round r27`, `TMPDIR` set): 1 alert in 1 file, lane `a`'s `cites` (`text` → `_text`); pre-fix
  copies of all 32 in `orch/pre_codeql/`. The prescreen is then silent on the 32, and all compile.
- **G5:** refused 2, lane `a`'s `reflogs` and lane `b`'s `q01_reflogs`, each `ROOT = Path(…)`: `:11` and `:12` as the
  lanes wrote them, `:14` and `:15` as archived, `:15` and `:16` below the tool's marker line. The tool rewrote both
  (self-test 18 of 18); its `--reverse` restores both exactly (`r27_g5_reverse_*.txt` against
  `r27_g5_before_*.py.txt`). The account becomes 97.
- **G-TMP:** no line in the 32.
- **Scans:** `detect-private-key` passed on the 32; the four new `reports/` files hold none of the ten markers whole
  (v6.0.0's copy); the email and secret scan: 36 paths, 0 and 0.

## Facts since the freeze (`bec1f529`, 2026-11-04 23:54:32Z), at 01:06Z

- **juniper-ml `main` is `8d553b41`** (#2454, 00:02:51Z, one release-notes file): 92 commits and 323 paths since
  `f694a450`, none the branch's. This session fetched it here at 00:06:54Z.
- **Siblings, unchanged:** canopy `af650373`, cascor `f3dfee8c`, data `28078558`, cascor-client `c4245a33`.
- **#2360:** head `0b256139`, OPEN, DIRTY, armed. `git merge-tree` with `8d553b41` names the same three files; counts
  229 and 229, `AGENTS.md` 227, merged tree 231.
- **Open PRs:** 55 (203 paths by PR, 83 distinct), none the branch's; 32 share a path with #2360.
- **Primaries and legs:** no HEAD moved; the four legs listen, each guard's pid its listener's; the trio is down.

## Key context and traps

- **The archiver's header line 1 is 62 plus the label's length**: a label over 450 puts it over 512 (round 26's first
  lane-`o` archive did).
- **A `.bash` archived by hand under `util/`** meets pre-commit's shellcheck (v0.10.0.1, `--severity=warning`);
  `o/r27_archive_bash.py` adds a file-wide `disable` line when given the codes.
- **Two GROW windows that touch leave a seam**: merge them.
- **`main` moves during the pass**: re-probe right before the final build, and date every fact.
- **Re-derive every count and SHA a lane gives**: round 26 repeated a lane's "nine", and a lane's `741c8fb9` was a
  primary's HEAD, not `main`.
- **Transcripts:** this session's lanes are under
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/0b8fa86a-0820-4715-b3e5-d91721b055be/subagents/`.
- **MEMORY.md** is 19,938 bytes (target 20 KB): retire entries into hubs, never strip hooks.

## The Overtoad questions still open

- **O13**, answered in part on 2026-10-30 (the stop) and 2026-11-01 (who pulls the four primaries). Still open:
  - whether and when the trio is restarted (it waits for P3-05);
  - who pulls the canopy primary, which the 2026-11-01 ruling does not reach (the Overtoad, 2026-11-06 09:40:25Z,
    answering Lane 16P-R27B's MINOR 1; `main`'s plan is to narrow its wording);
  - who made the pulls;
  - the four legs' leave.
- **The menu** for the 14 undated drivers' defaults (h1025's G-TMP step).
- Re-run the sweep before writing "still open".

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke
git log --oneline -1                     # bec1f529
git status --short | wc -l               # 37 untracked: this file, 4 reports/ files, 32 probes
python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7   # 86 / 64 / 1 / 2 / 19
gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergeStateStatus,headRefOid --jq '{state,mergeStateStatus,headRefOid}'
gh api repos/pcalnon/juniper-ml/commits/main --jq .sha   # 8d553b41… at writing
ss -ltnpH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '   # the four legs only
python3 -B tmp/phase16-round26/o/r26_test_builder.py | tail -1   # PASS: 0 failure(s)
python3 -B util/ad-hoc/2026-10-05_codeql_python_prescreen.py util/ad-hoc/2026-11-04_phase16_r27_*.py | tail -1   # 0 predicted alert(s) in 32 file(s)
python3 -B util/ad-hoc/2026-10-28_phase16_r14_o_r14_g5_gtmp_on_files.py 'util/ad-hoc/2026-11-04_phase16_r27_*.py' | grep -c PASS   # 2
```

## Git state

- **Branch** `docs/canopy-e2e-phase16` is at `bec1f529`: local and unsigned, with no remote branch and no PR.
  - Nothing is staged.
  - Untracked: the round-27 report archive and three briefs, the 32 archived probes, and this file.
- **Elsewhere:** juniper-ml `main` is `8d553b41`; #2360 is at `0b256139` (OPEN, DIRTY, armed).

## Changed by this session

- **In the freeze `bec1f529`** (77 files): the pass `util/ad-hoc/2026-11-04_phase16_ledger_round26_corrections.py`;
  its 8 files, `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`,
  `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`,
  `HANDOFF_2026-10-03_canopy-consolidated.md`, `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`,
  `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` and the banners of
  `HANDOFF_2026-11-03_canopy-phase16-round24-frozen-round25-next.md`,
  `HANDOFF_2026-11-03_canopy-phase16-round24-reports-in-pass-next.md` and
  `HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md`; new:
  `HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md` and
  `HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md`, each bannered; round 26's report archive and
  three briefs; its 31 lane probes; the orchestrator's 29 scripts, `util/ad-hoc/2026-11-04_phase16_r26_o_*.py`, and
  its two gate scripts, `util/ad-hoc/2026-11-04_phase16_r2{5,6}_o_r2{5,6}_rebuild_and_gate.bash`.
- **New, untracked:**
  - `reports/e2e-canopy-2026-09-02/drafts/lane16PR27_common_brief.md`, `lane16PR27A_phase16_port_brief.md` and
    `lane16PR27B_phase16_port_brief.md`;
  - `reports/e2e-canopy-2026-09-02/consensus/2026-11-04_validator_reports_phase16_port_round27.md`;
  - `util/ad-hoc/2026-11-04_phase16_r27_{a,b}_*.py` (32: one CodeQL fix, two G5 rewrites);
  - this file.
- **Scratch**, kept under the retention ruling: `tmp/phase16-round26/` (the pass's sources, gates, `pass_facts/`,
  `o_archive_first/`, `banner_first/`) and `tmp/phase16-round27/` (`o/`, the tools; `orch/`, the briefs' sources, the
  `bec1f529` copies, the listings; the lanes' directories; the archive, CodeQL, G5 and scan outputs).
- **Outside the repo:** auto-memory: `project_canopy_e2e_validation_arc_2026-08-08.md` (two status blocks) and its
  `MEMORY.md` line.
