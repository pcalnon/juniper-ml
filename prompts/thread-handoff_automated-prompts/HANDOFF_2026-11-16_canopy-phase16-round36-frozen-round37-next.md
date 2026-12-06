# HANDOFF 2026-11-16 — P2 canopy Lane A (the Linux host): round 36 archived and its pass frozen as `31f33080` (41 substitutions in 6 files; Lane 16P-R36A's MAJOR 1 taken); next: round 37's pre-launch pass, briefs and two Opus lanes

**Written**: 2026-11-16 about 09:50Z (03:50 in America/Chicago) by session `5c37c94e-9a2c-4de6-aa9e-ac88b413998a`, in
juniper-ml worktree `.claude/worktrees/distributed-giggling-clarke` on the Linux host (started in
`lovely-watching-shannon`; entered here by `EnterWorktree` at about 08:10Z). It took its task from
`HANDOFF_2026-11-15_canopy-phase16-round36-prelaunch-frozen-reports-in-archive-next.md` (h1115s), which round 36's
freeze took into the tree with its SUPERSEDED banner, with h1115g. Times are UTC.
**Scope**: Phase 16's consensus rounds and its landing.
**Merge approval**: granted in this session's task prompt ("merge approval granted"). It does not carry across
sessions: confirm with the Overtoad before the first merge.
**This file** is untracked in the worktree. It takes a SUPERSEDED banner at round 37's pass freeze and joins the
branch then, with its successor. Never open a PR to `main` for a round handoff.

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A on the Linux host. Round 36's pass is frozen as the local commit `31f33080` (2026-11-16 09:42:47Z,
tree `c84df279`, parent `b35c3e5e`, the pre-launch freeze): `util/ad-hoc/2026-11-16_phase16_ledger_round36_corrections.py`,
41 substitutions in 6 files (the ledger, h1025, the PR body draft, the probe-archive record, the parent and h1115f,
whose banner's merge times it labels). It answers all 43 of round 36's findings (Lane 16P-R36A: 1 MAJOR, 7 MINORs, 12
NITs; Lane 16P-R36B: 7 MINORs, 16 NITs), each re-derived at source by the pass's drafting fork. Lane A's MAJOR 1, an
owed action, is taken: round 35's `r35_tail_transcript.py` is archived by hand as
`util/ad-hoc/2026-11-16_phase16_r35_o_r35_tail_transcript.py`. A check fork checked the orchestrator's additions and
the first final values (1 MAJOR, 3 MINORs, 4 NITs, all taken or recorded); what came after it no fork checked, as
round 36's record lists it. Round 36 changed an owed action, numbers and records, so round 37 follows (§4 of the
consensus procedure), after its own pre-launch pass (the Overtoad's "Every round"). Start from
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-16_canopy-phase16-round36-frozen-round37-next.md`
(untracked in worktree `.claude/worktrees/distributed-giggling-clarke`, branch `docs/canopy-e2e-phase16`; switch in
with `EnterWorktree(path=…)`). Read it in full, then for the forms: round 36's pre-launch inline commands
(`tmp/phase16-round36/orch/r36_inline_cmds_6d72.md`), its launch record (`r36_launch_record.md`), the ledger's round-36
pre-launch record and round 36's record (the last two entries before "### Matrix effect and counts"), and this
session's commands (`tmp/phase16-round36/orch/r36_inline_cmds_5c37.md`).

## Steps

1. **Verify** (commands below); `ListAgents`, `git worktree list --porcelain` (no `locked` line) and the newest file
   times here: no other live session works in this worktree.
2. **Round 37's pre-launch pass**, as round 36's was (session `6d72d0f4`, `r36_inline_cmds_6d72.md`):
   - scratch `tmp/phase16-round37/`; the copy tool `o/r37_copy_tools.py` from round 36's `o/r36_copy_tools.py`
     (114 `.py` and two `.bash` in round 36's `o/`); then check every moved path with a copy of
     `o/r36_dead_paths.py` and `o/r36_was_now.py`, and repoint a dead or misdirected one to its tool's HOME round
     (the round of its archived original), never the newest round where a same-named file exists (the check fork's
     MAJOR);
   - facts `pre1` (`o/r37_facts.py`, its reflog dates moved on), the two ask sweeps, the open PRs (`--limit 200`);
   - the known slips below, and anything the reads show false, folded in by ONE fork that drafts, builds, gates and
     stages the pass; the orchestrator freezes its staged tree; the same fork rebuilds the briefs on the freeze;
   - launch two `general-purpose` lanes, `model: opus`, with pointer prompts (round 36's form), and read each report
     as its transcript's last assistant text (`o/r37_last_report_text.py`).
3. **Then** archive round 37 and write its pass as this session did round 36's, and keep going; land Phase 16 by
   h1025's Remaining step 1 once a round changes nothing.

## Known slips (for round 37's pre-launch pass)

- Round 36's record and the archive section's Round 36 paragraph say `r36_repoint_paths.py` moved "26 dead paths" /
  "26 such paths": 25 were dead and one, `r36_fb_cite_check.py:4`, was live, naming round 36's different script (the
  tool's `EXTRA`; `tmp/phase16-round36/orch/r36_repoint_apply.txt`).
- Look again at what the session wrote after the check fork returned (round 36's record's list): the final read's
  account of `main`, the siblings and the fetches; `CHECKFORK`, `GATES` (six runs), `OFIX`, `OEXTRA`, `OTOOLSRAN`'s
  closing sentence; h1025's `LMARGIN` sentence; h1115s's banner's PR facts.

## Key context and traps

- **The pass must carry no `/tmp` literal**: a value that quotes a probe's search string puts a G-TMP line into the
  pass itself (round 36's final 2; reworded before final 3). Grep the built pass for `/tmp` before each gate.
- **A banner-only fill key** must also stand in a fill template, or `r36_fill_json.py` refuses it ("keys in no
  template"); the refusal writes nothing.
- **Lane `o` is archived before the pass's last edits**: any later edit to an `o/` tool must go into its archived
  copy too (`util/ad-hoc/2026-11-16_phase16_r36_o_*`), checked by `tail -n +4 <archived> | cmp - <o/ tool>`.
- **The CodeQL fixer refuses a `from` import** and then writes nothing: edit that file by hand (a header line saying
  so; rounds 34 and 36), then rerun it.
- **Sizes**: round 36's `LBYTES`/`LENC`/`LMARGIN` stand in h1025 alone, so the ledger did not depend on them; keep
  every ledger size out of `GATES` and `CHECKFORK`, or predict it (round 35's method).
- **Two agents at a time** (the Overtoad's ruling of 2026-11-15 00:11:51Z); Fable is spent until 2026-11-19 03:00Z.
- **The worktree guard** refuses compound Bash that names git and heredocs with braces holding commas; `jq` fills
  values cleanly (`jq -s '.[0] * .[1]'`, `split(…) | join(…)` for literal edits).
- **Transcripts move at their session's exit** to the primary's slug: this session's forks (tools
  `a185933860dd853d5`, drafting `a8f7650bab6e5430e`, check `aab589df44a05cbdf`) are under this worktree's slug,
  `5c37c94e-…/subagents/`, until then.
- **Since round 36's launch**: juniper-ml `main` moved to `445ebf4e` (#2593 at 08:47:07Z, #2596 at 09:30:09Z), none of
  its paths the branch's; `AGENTS.md` counts 261 suites; the four sibling mains moved this morning (canopy `d50ab8b8`,
  cascor `a011f21e`, data `3904f581`, cascor-client `217e9a68`); no primary's HEAD moved after 2026-11-15 11:54:34Z
  (the juniper-ml primary at `eeb5c694`); open PRs #2595 and #2597; the four legs listen on their guards' pids,
  `:8211` with no pid; the trio stays stopped.

## The Overtoad questions still open

- **The drivers' defaults menu** (h1025's G-TMP step): the session that takes the ruling opens a juniper-ml issue.
- **O13's standing parts:** the trio's restart (P3-05 and the 2026-11-13 probe record), who made the 2026-11-15 02:04Z
  pulls, who may pull the canopy primary, and the four legs' leave.
- **Gate G-TMP's placeholder pattern:** not this arc's.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke
git log --oneline -1                     # 31f33080
git rev-parse 'HEAD^{tree}'              # c84df279…
git status --short | wc -l               # 1: this file (untracked)
python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7   # 86 / 64 / 1 / 2 / 19
python3 -B util/ad-hoc/2026-11-16_phase16_ledger_round36_corrections.py --check   # refuses: applied
tail -2 tmp/phase16-round36/orch/pass_facts/r36_pack_sim_final.txt   # 6347 REST in 80 groups; ledger 1,770,791 bytes
cat tmp/phase16-round36/orch/r36_precommit_status.txt                # exit 0 at 09:41:48Z
gh api repos/pcalnon/juniper-ml/commits/main --jq .sha   # 445ebf4e… at 09:43Z, or later
ss -ltnpH | command grep -E ':(8051|8052|8053|8058|8059|8101|8202|8211) '   # the four legs, and :8211 with no pid
```

## Git state

- **Branch** `docs/canopy-e2e-phase16` at `31f33080` (parent `b35c3e5e`): local and unsigned, no remote branch, no
  PR. Nothing is staged.
- **Untracked (1):** this file.
- **Elsewhere, as read at 09:43Z:** juniper-ml `main` `445ebf4e`; 2 open PRs; the four legs on their guards' pids.

## Changed by this session

- **Committed in `31f33080`** (203 paths: 197 added, 6 modified): the pass and the six files it edits,
  `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`,
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`,
  `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`,
  `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`,
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md` and
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-15_canopy-phase16-round34-frozen-round35-next.md`; the report
  archive `reports/e2e-canopy-2026-09-02/consensus/2026-11-16_validator_reports_phase16_port_round36.md`; the three
  `lane16PR36*` briefs; h1115g and h1115s with their banners; 65 lane probes, lane `o`'s 114 scripts, its two gate
  scripts, round 35's tail script and the check fork's eight probes under `util/ad-hoc/2026-11-16_phase16_*`.
- **New, untracked:** this file.
- **Scratch**, kept under the retention ruling, in `tmp/phase16-round36/`: the archive's outputs, `o/` (round 36's
  tools, `blobs` a link), `orch/` (the values files `r36_fill_values_{trial,final1,final2,final3,final3b,final3c,final}.json`,
  the gate outputs, `fork_drafts/`, `fork_rd/`, `fork_tools/`, `fork_check/`, `pre_home/`, `pre_repoint/`, `pre_move/`,
  `pre_codeql{,_o}/`, `r36_inline_cmds_5c37.md`), and the lanes' `lane16PR36A/` and `lane16PR36B/`.
- **Outside the repo:** auto-memory `project_canopy_e2e_validation_arc_2026-08-08.md` (its round-36 pass status block)
  and its `MEMORY.md` hook.
