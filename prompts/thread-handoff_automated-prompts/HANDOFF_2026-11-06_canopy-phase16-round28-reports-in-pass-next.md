# HANDOFF 2026-11-06 — P2 canopy Lane A (the Linux host): Phase 16's round 27 applied and frozen (`c5e1a1bb`); round 28 reported and archived (both lanes SOUND-WITH-FIXES; Lane 16P-R28B's MAJOR 1 = Lane 16P-R28A's MINOR 2: `main`'s plan v1.15.12, juniper-ml#2467, open, does not narrow O13 as the Overtoad's 2026-11-06 answer asks; both lanes' MINOR 1: the juniper-ml primary's HEAD moved before the freeze, which round 27's record denies); round 28's pass next, then round 29, then land Phase 16, then #2360 last

> **SUPERSEDED** by `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (h1025), which
> lands with Phase 16's PR and supersedes it once that PR merges; h1025's Supersedes line names this file. Session
> `bd3be8de-efe9-44f3-91c8-e9ec09eb30c5` wrote and froze round 28's pass from this file on 2026-11-06
> (`util/ad-hoc/2026-11-06_phase16_ledger_round28_corrections.py`; round 28's record, in Phase 16's Consensus record
> of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`). Its "about 11:15Z" is its file's time,
> 11:09:32Z (round 29, Lane 16P-R29A's MINOR 5 and Lane 16P-R29B's NIT 1), and its line numbers are `c5e1a1bb`'s. The
> send it puts at "about 10:58Z" was at 10:59:21Z, and the builder test it puts at "about 09:59Z" ran at 09:54:20Z
> (round 28's record). After it was written, juniper-ml#2467, OPEN in its facts, merged at 12:54:35Z without the
> narrowing, and the Overtoad answered at 13:17:53Z the question it leaves open, whether the branch tells the plan's
> arc: the session that wrote the pass told that arc at 13:18:10Z, and the arc acknowledged at 13:18:49Z that
> v1.15.13 would narrow O13's wording, and v1.15.13, juniper-ml#2498, merged with the narrowing at 14:34:19Z (the
> parent's O13; round 29's record). Its `main`, `8d553b41`, moved three times by the pass's final re-read, from
> 12:54:35Z (#2467) to 13:41:24Z, none of the merges sharing a path with the branch; its "no HEAD moved after
> 09:55:01Z" held until 13:20:47Z, when nine primaries, the canopy primary's among them, were pulled by 13:21:41Z, by
> no recorded actor; and its open PRs, and those sharing a path with #2360, had grown by the pass's final re-read
> (round 28's record). Its `:124` at `63129d40`, `:126` at `36f40700`, gives its T1/T2 specs as from 10:16:38Z, which
> its own command at `:209` at `63129d40`, `:211` at `36f40700`, rewrote at 13:05:31Z and 13:05:32Z (round 28's
> record; round 30, Lane 16P-R30B's NIT 6; the lines dated, round 31, Lane 16P-R31A's MINOR 1 and Lane 16P-R31B's
> MINOR 2; round 32, Lane 16P-R32A's NIT 13). Its merge approval was granted again on 2026-11-06, in the session that
> wrote the pass.

**Written**: 2026-11-06 about 11:15Z by session `4b76a357-19bf-45d3-a1b8-e27d34a55c12`, in juniper-ml worktree
`.claude/worktrees/distributed-giggling-clarke` on the Linux host. The session took its task at 09:46:37Z (its
transcript's line 49) from `HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md` ("r27rp"), wrote and
froze round 27's pass (`c5e1a1bb`, 10:14:43Z), launched round 28 at 10:21Z, archived its reports and probes, and wrote
this at a phase boundary, its context high: round 28's pass is not yet written. File names use the local date
(2026-11-06); times are UTC.
**Scope**: as its predecessor's: Phase 16's consensus rounds, its landing, and juniper-ml#2360.
**Merge approval**: the Overtoad granted it in this session's task prompt ("merge approval granted", 2026-11-06
09:46:37Z), for Phase 16's PR and #2360. It does not carry across sessions: confirm with the Overtoad before the first
merge.

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A on the Linux host: write and freeze round 28's pass on `c5e1a1bb`, then run round 29 (round 28
changes records and an owed action: the juniper-ml primary's pre-freeze HEAD move, and juniper-ml#2467, the plan's
open v1.15.12, which does not narrow O13), and more rounds until one changes no number, disposition or owed action;
then land Phase 16, then juniper-ml#2360 last. Start from
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md`
(untracked in the worktree below). Read it in full, then the round-28 report archive
(`reports/e2e-canopy-2026-09-02/consensus/2026-11-06_validator_reports_phase16_port_round28.md`, untracked) and round
27's record (the last entry of Phase 16's Consensus record in `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`).

Work in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke` on branch
`docs/canopy-e2e-phase16`. First check with `ListAgents` that no live session works there (this session,
`canopy-phase16-round27-reports-in-pass-next`, will be idle), and run the verification commands. **No file is ever
written under `/tmp`.** Scratch: `tmp/phase16-round28/` (`o/`, `orch/`).

1. **Run the ask sweep first** (`python3 -B util/ad-hoc/2026-11-04_phase16_r25_o_r25_ask_sweep.py 2026-10-25 >
   tmp/phase16-round28/orch/r28_ask_sweep_pass.txt`), and KEEP its output in a file (Lane 16P-R28A's NIT 5). Ten
   questions at 10:17Z, the last O13's canopy question, answered 2026-11-06 09:40:25Z ("Four primaries only").
2. **Re-derive at source every finding not yet re-derived** (list below), before taking it.
3. **Round 28's pass**, `util/ad-hoc/<the local date>_phase16_ledger_round28_corrections.py`, anchored on `c5e1a1bb`,
   built as round 27's was. The tools are in `tmp/phase16-round28/o/`, copied from round 27's by
   `o/r28_copy_tools.py`. Still owed there, BEFORE any trial (grep each copied tool's CODE for round numbers, dates and
   SHAs: round 27's archive of lane `o` had to run twice because a copied tool hard-coded "round 26"):
   - `r28_build_pass.py`: its constants (`FILES`: only the files the spec uses; `R28_RECORD`, `R28_ARCHIVE`; the
     template's name; `PASS`) and its docstring's round words.
   - `r28_spec_build.py`: its docstring's round words (its code is round 27's, which T5 checks).
   - `r28_test_builder.py`, moved one round on: T1 rebuilds round 27's spec from `tmp/phase16-round27/orch/r27_spec_src.txt`
     with `bec1f529`'s 8 files extracted to `orch/tree_bec1/` and compares every stop with
     `tmp/phase16-round27/orch/r27_build_stdout.txt`; T2 rebuilds round 26's with round 27's `tree_1956/` (the copy
     tool repointed that path to round 28: fix it); T5 compares against round 27's builder. **Run it to a file before
     the first build** (`orch/r28_test_builder_stdout.txt`; Lane 16P-R28A's NIT 6).
   - `r28_rebuild_and_gate.bash`: `BASE` `c5e1a1bb`, the replay as `pass_r28.py`, the OVER filter on the round-28
     report archive; the rest is round 27's.
   - `r28_archive_bash.py` names the round it is given (fixed in round 27); `r28_archive_lanes.py` and
     `r28_archive_reports.py` are already round 28's (both ran).
   - Then write `orch/r28_src_{h1025,ledger,parent,rest}.txt`, `orch/r28_record_src.txt`, `orch/r28_archive_src.txt`
     and the template parts from round 27's. **Every trial runs the FULL build.**
   - Stage every new file, measure the PR's paths and the link check unapplied, archive lane `o` (label at most 450
     characters), archive `r28_rebuild_and_gate.bash` by hand with `o/r28_archive_bash.py`, **re-read the primaries'
     reflogs, `main`, #2360, #2467 and the open PRs right before the final build** (round 27's record missed a HEAD
     move made between its reflog read and its freeze), then run `o/r28_rebuild_and_gate.bash <PR paths>
     <link-checked files> <lane o's scripts> <lane o's excluded>` on the final regeneration, then pre-commit with
     `SKIP=juniper-check-doc-links` (`util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py`) and the
     citation sweep (`o/r28_para_sweep.py` on the four living documents).
   - Freeze with `git -c commit.gpgsign=false commit -F <file>`.
4. **Round 29**, briefed from round 28's (`reports/e2e-canopy-2026-09-02/drafts/lane16PR28_common_brief.md`,
   `lane16PR28{A,B}_phase16_port_brief.md`), built by a copy of `o/r28_build_common_brief.py` from
   `orch/r28_common_{head,since}.md` and `orch/r28_open_prs.txt`. Re-probe the four `main`s, the open PRs, #2360,
   #2467, the reflogs and the legs right before the launch, and run the ask sweep. Launch each lane as a
   `general-purpose` agent with its brief verbatim as the prompt.
5. **If a round changes nothing**, land Phase 16 by h1025's Remaining step 1, **then #2360 last** by its G-TMP step,
   fetching `main` and #2360's head first. Add no driver default before the Overtoad rules on the menu. Then update the
   auto-memory arc entry and message turing.

## What round 28's pass must take (line numbers `c5e1a1bb`'s)

- **Both lanes' MINOR 1, re-derived** (the orchestrator found it first, at 10:17Z, and told the lanes). The juniper-ml
  primary's HEAD reflog has three entries before the freeze: 09:54:15Z a commit `3c6158a3` ("feat: add key escrow
  and secure copy scripts", `%G?` `G`) on `feat/writing-scripts-for-key-escroww`; 09:54:58Z a checkout of `main`;
  09:55:01Z `pull origin` of `main` `b22126a4` → `8d553b41`, moving no `origin/main`; each by no recorded actor. Round 27
  read the reflogs at 09:52Z only (`tmp/phase16-round27/orch/pass_facts/reflogs_{head,origin}.txt`; its 10:10Z re-read
  was the PRs, `main`, #2360 and the siblings). Places: round 27's record (ledger `:16340-16341` "and again at 10:10Z",
  `:16346-16347` "no primary's HEAD moved after ... 22:55:02Z checkout"), r27rp's banner (`:10-11`, "its other facts
  since the freeze still held then"; Lane 16P-R28B's MINOR 2, same evidence, also its "55 (203 paths by PR, 83
  distinct)" were 237 and 91). The lanes' texts are the fix.
- **Lane 16P-R28B's MAJOR 1 = Lane 16P-R28A's MINOR 2, re-derived.** juniper-ml#2467 (OPEN, CLEAN, not armed, head
  `22b2e481`, opened 2026-11-06 09:56:09Z, branch `docs/p12-v1-15-12-Overtoad-rulings-2026-11-06`; its diff in
  `tmp/phase16-round28/orch/r28_pr2467_diff.txt`) is the plan's v1.15.12: it records the Overtoad's four other rulings of
  2026-11-06 and none of its added lines touches O13 (`:613`, `:817`, `:1065` unchanged). Places: the parent's O13
  (`:567-571`), round 27's record (`:16357-16358`) and its "#2465 to #2472" list. Lane B also asks for an owed step in
  h1025's Remaining (tell the plan's arc, else the Overtoad). **What this session did**: at about 10:58Z it sent the
  answer and the ask to the peer session `recurrence-equities-apd-ml-002-closed-parent-agents-edited-Overtoad-items-next`
  by SendMessage; that session HELD it (another permission mode) and the hold EXPIRED undelivered; do not resend
  unprompted. The session then told the Overtoad directly, in its chat replies of about 11:00Z, that #2467 should not merge
  as it stands, or the plan's next version must narrow those three places. Record both; whether the branch also owes
  telling the arc is the Overtoad's call (Lane A).
- **Lane 16P-R28B's MINOR 3, re-derived.** Round 27's record (`:16408-16409`), "Every finding of both lanes is in text
  or tools that round 26 wrote": Lane 16P-R27B's MINOR 1 targets "records the ruling", absent at `c356c26c`, present at
  `1956d8d9` (round 25's pass), and its MINOR 2 r25rp's title (r25rp added by `1956d8d9`). The lane's text is the fix.
- **NITs, re-derived:** Lane B's NIT 1 = Lane A's NIT 3 (C6's round-27 cite on the canopy clause, where NIT 6 changed
  the P3-05 cite; parent `:512-516`); Lane B's NIT 3 ("in wider words": the A5 row at `:1065` names the trio's
  primaries, canopy, cascor and data, so it is other, not wider; places: parent `:564`, r25rp's banner `:11`, round 27's
  record).
- **NITs, not yet re-derived:**
  - Lane A's NIT 1: round 27's insertion before "(its NIT 5)", "(its NIT 6, as corrected above)" and "(its NIT 7)" in
    round 26's record (`:16285`, `:16287`, `:16289`) moved their antecedent to Lane 16P-R27A: name Lane 16P-R26A.
  - Lane A's NIT 2 = Lane B's NIT 7 (third): the builder described without "and its account of that move corrected"
    (pass docstring `:21`, record `:16376-16377`).
  - Lane A's NIT 4: "while #2454 merged" (`:16351`): it merged 2026-11-05 00:02:51Z.
  - Lane A's NIT 5 = Lane B's NIT 7 (second): the record's ask sweep "at 2026-11-06 09:48Z" (`:16360`) kept no file (it
    went to the console; the kept 10:17Z run is `tmp/phase16-round28/orch/r28_ask_sweep.txt`).
  - Lane A's NIT 6 = Lane B's NIT 7 (first): the builder test ran before the builds (about 09:59Z, to the console), but
    its kept output (`r27_test_builder_stdout.txt`, T1/T2 specs) is from 10:16:38Z, after the freeze; r27rp's
    verification command rewrote `tmp/phase16-round26/orch/r26_test_t{1,2}_spec.txt` at 09:47:46Z, identically. Record.
  - Lane A's NIT 7 = Lane B's NIT 4: r27rp's short lines `:43`, `:91`, `:92`, `:109`, `:111` (with its banner); the
    briefs' hand breaks as sent. Record.
  - Lane B's NIT 2: h1025 `:275`, "it runs `e2e_canopy_leg_restart.bash` (`:647`)": round 27 kept it as reading
    rightly; take the lane's text ("its `f008` step (`:647`) runs …") to end the churn.
  - Lane B's NIT 5: r25f's banner omits this repository's `origin/main` fetches (21:31:34Z, 22:08:22Z, 23:47:00Z,
    2026-11-05 00:06:54Z), which overtake its `:87`; r25f's and r26rp's banners omit the 2026-11-06 HEAD moves.
  - Lane B's NIT 6: the archive record's first-archive set-asides incompletely named (round 26's
    `o_archive_first/archived/2026-11-04_phase16_r26_o_r26_rebuild_and_gate.bash`, 23:46:32Z; round 27's
    `…/2026-11-06_phase16_r27_o_r27_rebuild_and_gate.bash`, 10:07:50Z, the defect itself); "whose third header line
    named round 26" → "which wrote round 26 into a hand copy's third header line".
  - Lane B's NIT 8: item 29's "which `:109` keeps from an inherited …" → "which `:109` takes from
    `JUNIPER_CANOPY_BUILD_DATE` when that is inherited" (ledger and h1025).
- **Owed besides:** the facts since the freeze (below); this file, bannered at the next freeze (`cp -p` it into
  `orch/` first), so h1025's Supersedes line goes to twenty-five, its recipe gains "and round 28 from that file too,
  its pass from" this file, and its Changed list and the PR body draft's Files name this file; the G5 account stays 97.

## Round 28's archive (for the record and the archive section)

- **Reports:** `o/r28_archive_reports.py`; Lane 16P-R28A 13,437 characters, Lane 16P-R28B 15,391; neither resumed.
- **Probes:** `o/r28_archive_lanes.py` (`--round 28 --date 2026-11-06`), the excludes from each Housekeeping (lane `a`:
  dirs `replay`, `bec1tree`, `bec1`, `c5e1`, `x1956`, `build27`, `testroot`, `testroot_mut`, `arch61`, `adhoc_c5e1`,
  `handoffs`, `rep4`, `r26o`, `g5rev`, `preg5`, `ban`, `sc`, `triage`, `pyc61`, `__pycache__`, copies `arch_*.py`,
  `pass_r2{5,6,7}.py`, `archiver.py`, `g5tool.py`, `prescreen.py`, `triage.py`, `show.py`, `p1wave.py`,
  `r26b_p01{,b}.py`; lane `b`: dirs `c5e1`, `bec1`, `ext_c5e1`, `replay`, `tools`, `r26o_frozen`, `r27o_frozen`,
  `__pycache__`, copy `pass27_copy.py`).
  - It printed `TOTAL archive=26 left-out-copies=0 excluded=6211 refused=0`, by the dry run and the run alike; the two
    outputs (`tmp/phase16-round28/r28_archive_{dryrun,run}.txt`) are byte-identical.
  - 16 and 10 probes, as `util/ad-hoc/2026-11-06_phase16_r28_{a,b}_*.py` (lane `b`'s `p03_g5_markers.py` written, not
    run). Blob listings: round 27's 38 and `c5e1a1bb`'s (`listings 39`; `tmp/phase16-round28/blobs/`).
- **By content:** 6,202 recognised and 9 not. **By blob** (`orch/listings/`, round 27's 13 and `c5e1a1bb`'s; links in
  `orch/lanes_as_r14/`): none of the 9 is a copy; all 9 are byte copies of scratch files (`tmp/phase16-round28/r28_unrecognised_cmp.txt`):
  lane `a`'s `build27/…/r19_wrap_{items,spans}.py`, `testroot/` and `testroot_mut/`'s `r22_spec_build.py` and
  `r26_spec_build.py`, and `preg5/`'s three round-27 pre-fix probes (`cites`, `reflogs`, `q01_reflogs`).
- **CodeQL fixer** (`--round r28`, `TMPDIR` set): 15 alerts in 7 files: lane `a`'s `count_probes` (1 unused global),
  `win_check` (2 unused locals); lane `b`'s `p02_pack_sim` (2 `open()` outside a `with`, 2 unused locals), `p04` (1
  `open()`), `p06` (3), `p07` (1), `p09` (3); pre-fix copies of all 26 in `orch/pre_codeql/`. The prescreen is then
  silent, and all 26 compile.
- **G5:** no literal line in the 26; the account stays 97. **G-TMP:** none.
- **Scans:** `detect-private-key` passed on the 26; the four new `reports/` files hold none of the ten markers whole
  (v6.0.0's copy); the email and secret scan: 30 paths, 0 and 0.

## Facts since the freeze (`c5e1a1bb`, 2026-11-06 10:14:43Z), at 11:08Z

- **juniper-ml `main` is `8d553b41`**, unchanged; canopy `af650373`, cascor `f3dfee8c`, data `28078558`, cascor-client
  `c4245a33`.
- **#2360:** head `0b256139`, OPEN, DIRTY, armed (squash). **#2467:** OPEN, head `22b2e481`.
- **Open PRs:** 63, none the branch's; 39 share a path with #2360.
- **Primaries and legs:** no HEAD moved after 09:55:01Z; the four legs listen, each guard's pid its listener's; the
  trio is down.

## Key context and traps

- **Name the lane, never "its"**, in any text inserted into a record before a run of "(its NIT n)": the antecedent
  moves (Lane 16P-R28A's NIT 1).
- **Keep every gate's output in a file before you cite it**: the builder test and the ask sweep ran to the console in
  round 27, so their records rest on outputs kept later.
- **A copied tool can hard-code its round in code** (round 27's `r26_archive_bash.py`): grep before archiving lane `o`.
- **The Cursor fleet opens PRs fast** (55 → 63 in 18 minutes): re-measure right before the final build.
- **Transcripts:** this session's lanes are under
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/4b76a357-19bf-45d3-a1b8-e27d34a55c12/subagents/`.
- **MEMORY.md** is 19,941 bytes (target 20 KB): retire entries into hubs, never strip hooks.

## The Overtoad questions still open

- **O13**, answered in part on 2026-10-30 (the stop), 2026-11-01 (who pulls the four primaries) and 2026-11-06 (the
  canopy primary stays open). Still open: whether and when the trio is restarted (it waits for P3-05); who made the
  pulls; the four legs' leave.
- **#2467 and O13's narrowing:** told to the Overtoad in this session's chat (about 11:00Z); whether the branch owes
  telling the plan's arc is the Overtoad's call.
- **The menu** for the 14 undated drivers' defaults (h1025's G-TMP step).
- Re-run the sweep before writing "still open".

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke
git log --oneline -1                     # c5e1a1bb
git status --short | wc -l               # 31 untracked: this file, 4 reports/ files, 26 probes
python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7   # 86 / 64 / 1 / 2 / 19
gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergeStateStatus,headRefOid --jq '{state,mergeStateStatus,headRefOid}'
gh pr view 2467 --repo pcalnon/juniper-ml --json state,headRefOid --jq '{state,headRefOid}'
gh api repos/pcalnon/juniper-ml/commits/main --jq .sha   # 8d553b41… at writing
ss -ltnpH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '   # the four legs only
python3 -B tmp/phase16-round27/o/r27_test_builder.py | tail -1   # PASS: 0 failure(s)
python3 -B util/ad-hoc/2026-10-05_codeql_python_prescreen.py util/ad-hoc/2026-11-06_phase16_r28_*.py | tail -1   # 0 predicted alert(s) in 26 file(s)
```

## Git state

- **Branch** `docs/canopy-e2e-phase16` is at `c5e1a1bb`: local and unsigned, with no remote branch and no PR.
  - Nothing is staged.
  - Untracked: the round-28 report archive and three briefs, the 26 archived probes, and this file.
- **Elsewhere:** juniper-ml `main` is `8d553b41`; #2360 is at `0b256139` (OPEN, DIRTY, armed); #2467 at `22b2e481`.

## Changed by this session

- **In the freeze `c5e1a1bb`** (76 files): the pass `util/ad-hoc/2026-11-06_phase16_ledger_round27_corrections.py`;
  its 8 files, `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`,
  `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`,
  `HANDOFF_2026-10-03_canopy-consolidated.md`, `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`,
  `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` and the banners of
  `HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md`,
  `HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md` and
  `HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md`; new:
  `HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md`, bannered; round 27's report archive and three
  briefs; its 32 lane probes; the orchestrator's 29 scripts, `util/ad-hoc/2026-11-06_phase16_r27_o_*.py`, and its gate
  script, `util/ad-hoc/2026-11-06_phase16_r27_o_r27_rebuild_and_gate.bash`.
- **New, untracked:**
  - `reports/e2e-canopy-2026-09-02/drafts/lane16PR28_common_brief.md`, `lane16PR28A_phase16_port_brief.md` and
    `lane16PR28B_phase16_port_brief.md`;
  - `reports/e2e-canopy-2026-09-02/consensus/2026-11-06_validator_reports_phase16_port_round28.md`;
  - `util/ad-hoc/2026-11-06_phase16_r28_{a,b}_*.py` (26: 15 CodeQL fixes in 7);
  - this file.
- **Scratch**, kept under the retention ruling: `tmp/phase16-round27/` (the pass's sources, gates, `pass_facts/`,
  `o_archive_first/`, `banner_first/`) and `tmp/phase16-round28/` (`o/`, the tools; `orch/`, the briefs' sources,
  `pass_facts`-style probes `r28_*`, the listings, `r28_pr2467_diff.txt`; the lanes' directories; the archive,
  CodeQL, G5 and scan outputs).
- **Outside the repo:** auto-memory: `project_canopy_e2e_validation_arc_2026-08-08.md` (a status block) and its
  `MEMORY.md` line.
