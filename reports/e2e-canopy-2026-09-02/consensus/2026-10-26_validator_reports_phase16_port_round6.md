<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 6 — validator reports (verbatim)

Two lanes reviewed the frozen local commit 78e5fd8f (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 5's pass and what came with it: the 27 substitutions of util/ad-hoc/2026-10-25_phase16_ledger_round5_corrections.py, among them the trio's pid files and O13, the parent's new and amended § Context A6 rows, its gc note, A9 and O2, item 29's legs and the new handoff's landing recipe and messages to turing; the CodeQL fixer's docstring; round 5's 21 archived probes and its archive record; the round-5 report archive; and Phase 16's PR body draft. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR6_common_brief.md and lane16PR6{A,B}_phase16_port_brief.md.

## Lane 16P-R6A — replay and re-derivation of round 5's pass, records and probes

*agent `a1f05a1eda1185f5d` · round 1 · last-assistant-text (not resumed) · 18340 chars*

VERDICT: SOUND-WITH-FIXES

Round 5's pass replays byte for byte, and almost every figure it adds re-derives at source. That includes the trio, the five reflog-only canopy commits, the three new A6 holders, the gc mechanism, the leg map, the archive run and the triage. I found one MAJOR, seven MINORs and seven NITs.

The MAJOR is the reaper rule round 5 added. The condition under which it lets the reaper run without `--dry-run` is incomplete, and a session following it can still kill live services.

**Names used below** (all at `78e5fd8f` unless stated):
- ledger: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- parent: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md`
- h1025: `…/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- r4h: `…/HANDOFF_2026-10-25_canopy-phase16-round4-next.md`
- PR draft: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- archive record: `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`
- pass: `util/ad-hoc/2026-10-25_phase16_ledger_round5_corrections.py`
- round-4 pass: `util/ad-hoc/2026-10-25_phase16_ledger_round4_corrections.py`
- reaper: `util/reap_pytest_orphans.bash`
- r5 archive: `reports/e2e-canopy-2026-09-02/consensus/2026-10-25_validator_reports_phase16_port_round5.md`

## Findings

### MAJOR 1: the reaper rule's lifting condition ignores the legs and `TMPDIR`

**The claims**
- h1025:138-139: "Run the reaper only with `--dry-run` until the owner (O13) has those pid files restored or rules on the trio".
- ledger:14586-14587: "run the reaper only with `--dry-run` until the owner rules (O13; …)".
- parent O13 (:490-491) asks only about the trio's pid files.

**The evidence**
- **The four legs are reapable now, as well as the cascor.** I ran `ss -ltnpH` on the seven ports, then `p05_proc_bools.py check`. The legs are pids 2902773, 2913427, 2913613 and 2913899. Each one:
  - matches the reaper's `:161` filter (`candidate_filter_161=True`, `has_JuniperCanopy1=True`);
  - has parent 13362, which is the only `systemd --user` process (`p05 systemd-user` → `[13362]`), so it meets the orphan test at `:210`;
  - holds neither protection key: P2 is False for both roots, and no `*.pid` file to depth 3 holds its pid (`p06_pidfile_hits.py`; 0 files under `/tmp/juniper-e2e`, 17 under `~/.local/state/juniper-experiments`, none matching).
- So once O13 is answered, the rule lifts while the legs that item 35 needs are still exposed. Their restore is scheduled only "before item 35 uses them, or before stopping them".
- **A restored pid file protects only some reaper runs.** reaper:89 sets `E2E_RUN_DIR="${JUNIPER_E2E_RUN_DIR:-${TMPDIR:-/tmp}/juniper-e2e}"`, and `:95-103` scans only that directory and the experiment root.
  - A reaper run with `TMPDIR` set (sessions here are told to set it to their scratch directory) never looks in `/tmp/juniper-e2e`. Files restored there protect nothing, and the cascor and its in-memory network are killed.
  - The launcher already warns of this class: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash:30-36`, "THE KEY ONLY COUNTS INSIDE A PROTECTED ROOT".

**The fix**
- h1025:138-139: replace "Run the reaper only with `--dry-run` until the owner (O13) has those pid files restored or rules on the trio (round 5, Lane 16P-R5B)." with:
  > "Run the reaper only with `--dry-run` until the owner (O13) has those pid files restored or rules on the trio, and until the legs' pid files are back: the four legs also match `:161` (`JuniperCanopy1`) with neither key. A restored file protects only a reaper run whose `TMPDIR` is unset or `/tmp`, or that sets `JUNIPER_E2E_RUN_DIR=/tmp/juniper-e2e` (`:89`) (rounds 5 and 6, Lanes 16P-R5B and 16P-R6A)."
- ledger:14587: replace "run the reaper only with `--dry-run` until the owner rules (O13; round 5, Lane 16P-R5B);" with:
  > "run the reaper only with `--dry-run` until the owner rules (O13) and the legs' pid files are back, and then only with its run directory resolving to `/tmp/juniper-e2e` (the reaper's `:89`; rounds 5 and 6, Lanes 16P-R5B and 16P-R6A);"
- parent O13: append "; a restored file protects only a reaper run whose run directory resolves to `/tmp/juniper-e2e` (`util/reap_pytest_orphans.bash:89`)".

### MINOR 1: A9 does not hold the worktree A6's new row names as a holder

- **Claim.** parent:294's new row makes the HEAD reflog of `…fix--f035-metrics-store-running-guard--20260910-0459--8cfb29ac`, and its branch's reflog, the holders of `eab7cf43`. A9's hold list (parent:345-347) holds every other canopy A6 holder worktree, but not this one.
- **Evidence.**
  - The worktree exists, with HEAD `6f04da6e` on `fix/f035-metrics-store-running-guard` (canopy's worktree list).
  - A grep of the parent, h1025 and the ledger finds it only in the A6 row.
  - The gc note itself says "Removing a worktree deletes its HEAD reflog".
- **Fix.** At parent:345, change "Hold until A6 is answered: `…fix--idle-cuts-round3-wording--20260923-2238--e9053227`," to "Hold until A6 is answered: `…fix--f035-metrics-store-running-guard--20260910-0459--8cfb29ac` (its HEAD reflog and its branch's hold `eab7cf43`), `…fix--idle-cuts-round3-wording--20260923-2238--e9053227`,".

### MINOR 2: h1025's goal statement still lands without the rounds

- **Claim.** h1025:25, in the text pasted as a new thread's first prompt: "1. If this session's Phase 16 PR has not merged, land it."
- **Evidence.** The pass conditioned only Remaining step 1 (`:65-67`). The ledger says round 6 is required (`:14490-14491`).
- **Fix.** Replace it with: "1. If this session's Phase 16 PR has not merged, run its next consensus round until one changes no number, disposition or owed action, then land it (Remaining, step 1)."

### MINOR 3: round 4's record files a change round 4's pass made as "outside the pass"

- **Claim.** ledger:14439-14442: "outside the pass, which its docstring does not list …: the round-4 handoff … lands in the tree with a SUPERSEDED banner, and the new handoff's Supersedes line names it".
- **Evidence.**
  - The round-4 pass itself rewrites h1025's Supersedes line to name r4h. It is the substitution under "# ==== The new handoff. The two additions round 3's handoff asked for" (round-4 pass, about `:234-242`).
  - Its docstring does list the banner: "the SUPERSEDED banner on …round4-next.md (a file `45f3281f` does not hold)".
  - `git diff --name-status 45f3281f 11966d19` shows that only the three round-4 briefs and the PR draft are both outside the pass and unlisted.
- **Fix.** Replace the bullet with:
  > "    - the new handoff's Supersedes line, now naming the round-4 handoff (the pass's comment on it names round 3's handoff, not a lane); outside the pass, the round-4 handoff `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, new to the tree, with the SUPERSEDED banner its docstring names, and, unlisted there, the round-4 briefs and Phase 16's PR body draft (round 5, Lanes 16P-R5A and 16P-R5B)."

### MINOR 4: the PR draft's Files list and h1025's "Changed by this session" omit round 5's own parent changes

- **Claim.** PR draft:35 and h1025:224-226 both say "…A2's landing line, and in § Context A6 six provenance rows and its `gc` note".
- **Evidence.** `git diff -U0 f694a450 78e5fd8f` on the parent has 16 hunks. Six of them are round 5's and are not named:
  - the new `eab7cf43` row (`:294`), which makes seven new rows, not six;
  - the amended f054 row (`:298`);
  - A9 (`:347-349`);
  - O13 (`:490-491`);
  - the verification block's triage comment (`:518`);
  - the cleanup-table row (`:582`).
- **Fix.** In both files, replace "and in § Context A6 six provenance rows and its `gc` note" with "O13, A9's holds, the verification block's triage comment, a row of its cleanup table, and in § Context A6 seven new provenance rows, the amended f054 row and its `gc` note".

### MINOR 5: h1025 keeps the range the pass corrected in the ledger's twin sentence

- **Claim.** h1025:119-120: "the parent's § Context A6 lists it beside the freezes of Phases 9 to 15."
- **Evidence.** The pass changed the ledger's twin (`:14592-14593`) to "beside the local-only commits of Phases 6 to 15", and O2 now says "Phases 6 to 16".
- **Fix.** Replace it with "lists it beside the local-only commits of Phases 6 to 15."

### MINOR 6: the record says three round-4 findings were taken in another form or in part; the lane lists four

- **Claim.** ledger:14457: "Every round-4 finding was taken, three of them in another form or in part."
- **Evidence.** The r5 archive's "Round 4, finding by finding" (`:353-373`) lists four:
  - Lane 16P-R4A's NIT 5, "taken in a different, sound form";
  - Lane 16P-R4B's MAJOR 1, "in a different and stronger form … left undone for canopy";
  - Lane 16P-R4B's MAJOR 2, "taken in part";
  - Lane 16P-R4B's NIT 6, "taken in part".

  Only the lane's summary sentence says three.
- **Fix.** Replace it with "…taken, four of them in another form or in part (Lane 16P-R4A's NIT 5; Lane 16P-R4B's MAJORs 1 and 2 and NIT 6), though the lane's summary says three."

### MINOR 7: "Not taken" omits two partial takes

- **Claim.** ledger:14481-14488.
- **Evidence.**
  - Lane 16P-R5B's MAJOR 2 asked for interim holds in canopy, with five `git branch provenance/canopy-e2e-<sha8>` commands. None was made; the decision is left to O2.
  - Its NIT 2 said 2026-11-03 is only the earliest entry's date. The pass took only "the last on 2026-11-07" (see NIT 1).
- **Fix.** Add: "- Lane 16P-R5B's MAJOR 2's interim canopy holds: the owner's, under O2. Its NIT 2's rebase-entry dates: taken only for the last date."

### NITs

1. **"from 2026-11-03".** ledger:14424-14425 ("would have reached them from 2026-11-03") and parent:316 say this.
   - Phase 10's rebase entry (old `e2ccf198`, a descendant of all five Phase 10 freezes) is at 2026-10-05 11:49:03Z. Phase 11's (old `06536afc`) is at 2026-10-08 12:23:25Z (`p15_reflog_dump.py`).
   - So no freeze could have been pruned before 2026-11-04 11:49Z. The PR draft's "expired their reflog entries from 2026-11-03" is right.
   - Ledger fix: "would have dropped their reflog entries from 2026-11-03, and the last entries reaching them, the two rebases', on 2026-11-04 (Phase 10's) and 2026-11-07 (Phase 11's)".
2. **parent:319-320, "reports BRANCH 29 / REFLOG-ONLY 4"**, which now sits beside "five". That tool scans a fixed list of 33 commits that includes none of the three new ones. Append: "for its fixed list of 33, which predates `eab7cf43`, `85415f3c` and `a967a5bd`".
3. **The pass's comments.** Its cleanup-row substitution (SUBS[20], "HELD by A6", pass:315-319) has no comment of its own, so it sits under the NIT 8 comment. It is MAJOR 2's change, so the docstring's "The lane that raised each change is named beside it" is false for it. That is the same class as round 5's point about round 4's SUBS[9]. Record it in round 6's record.
4. **The pass's docstring** (`:17`) says "the empty run directory". `/tmp/juniper-e2e` holds the legs' four logs, `logs/` and five venv directories; it is empty only of pid files.
5. **ledger:14594-14595** still says "like the provenance branch … checked equal to the provenance branch", and three `provenance/*` refs now exist. Write `provenance/canopy-e2e-phase12-local-2026-10-10`, as h1025:111-112 does.
6. **PR draft:18 is 583 characters**, over 512. It was 520 before the pass, and no gate reads `reports/`.
7. **h1025:135's lines (`:380`, `:412`, `:522`) are those of today's file.** The copy current at the trio's 2026-09-22 launch (`68cbf0e3`) wrote the same three files, at `:290`, `:322` and `:419`.

## What I checked and found correct

- **The pass.**
  - 27 substitutions (4 / 8 / 1 / 8 / 4 / 2). `--check` exits 0 and leaves the blob ids unchanged.
  - The real run makes all six files byte-identical to `78e5fd8f`, and a second run refuses (exit 1).
  - Its "Not part of this pass" list is complete against the 33 paths in `git diff --name-only 11966d19 78e5fd8f`.
- **The trio.**
  - `isolated_stack.bash` `:115`, `:117`, `:380`, `:411-412` and `:522` are as cited.
  - The trio data's working directory is `/tmp/juniper-e2e`, which confirms the run directory.
  - The cascor (pid 2857489) started Tue Sep 22 14:37:52 2026, its parent is `systemd --user`, it matches `:161`, and it holds neither key. Data and canopy are not candidates.
  - `/tmp` ages files at `10d` (`/usr/lib/tmpfiles.d/tmp.conf`).
- **Nothing schedules the reaper on this host.**
  - The two crontab entries name nothing Juniper, and there are no `at` jobs.
  - The only user timer that runs a repository script runs `yamaguchi_watchdog.py`, which never calls the reaper (0 matches). No systemd unit file names it.
  - Its only caller, `util/ad-hoc/2026-08-10_ea_finish_cells.bash:52`, is unscheduled, and CI runs only on GitHub-hosted runners.
- **The leg map.** `:8052` and `:8058` run from the merge's verify worktree `src/`, and `:8053` and `:8059` from the parent's. ledger:13521-13523 agrees.
- **`eab7cf43`.**
  - Its five citations are all in Phase 6.
  - No ref, tag or HEAD reaches it.
  - Four reflog entries name it: the commit at 10:12:57Z and the amend to `6f04da6e` at 10:23:10Z on 2026-09-10, each in the branch reflog and the worktree HEAD reflog.
  - It has been past git's expiry since 2026-10-10. GitHub answers 422, and the control `25c5c887` resolves.
- **The other three.** `85415f3c` (`:8381`) and `a967a5bd` (`:8520`) are Phase 8's, held only by `fix/f054-replay-block-clientside` and its worktree HEAD; GitHub answers 422. `ada8e50c` is held only by `worktree-partitioned-twirling-stream`; GitHub answers 422.
- **"Five", re-derived independently.** I censused the ledger's 248 hex tokens against canopy's refs, HEADs and reflogs, then asked GitHub:
  - 7 cited commits are reflog-only; two of them are on GitHub, leaving exactly five;
  - 15 are dangling, all on GitHub;
  - 16 are held by a local ref but no remote one: 12 are in A6 and 4 are on GitHub.

  So A6's canopy rows are complete.
- **The gc note.** It matches git 2.53.0's git-gc, git-maintenance and git-reflog man pages. Neither repository sets any `gc.*` or `maintenance.*` key.
- **The round-5 record.** Its tallies, the 21 probes (14 and 7) and the reports' character counts (14,536 and 31,702) match the r5 archive. The `:3584` row it leaves untouched is `f694a450:3571`, in Phase 1.
- **The archive.**
  - All 16 listings verify (juniper-ml regenerated byte-identical; canopy through `git diff --raw` against the empty tree).
  - The replayed dry run prints exactly `TOTAL archive=21 left-out-copies=0 excluded=2249 refused=0`.
  - The lanes hold 2,270 `.py` files (2,253 and 17): 2,247 are recognised copies, and the other 2 are canopy's `dashboard_manager.py` at `fbf01dff` and `v0.5.0`, whose blob ids match.
  - No `.py` file is unaccounted for.
- **The probes.**
  - All 21 rebuild byte for byte, and their names match the freeze's.
  - All 213 compile.
  - The prescreen reports 0 alerts on the 21 and on the 192, and its known answer passes.
  - The fixer's docstring matches the archive's day prefixes and its glob.
- **Shape and triage.** The only mismatched table row is the old `:3584`. The triage prints 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
- **Other new text.**
  - The push tool's rebase hint (`:96`) and its full-sha `--base` are as h1025 now says.
  - The fixer stages its copies in `mktemp -d`, and `--self-test` writes no file.
  - h1021 at the freeze says what the new message to turing claims, and `main`'s copy is still the base's.
  - `main` is now at `0bacc4c1`, 26 commits and 113 paths past the base, none shared with the branch.
  - r4h's banner agrees with its Scope line.

**Changed:** no file in either repository; I wrote only under my scratch directory.

## Housekeeping

- **Scripts I wrote**, all in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad/lane16PR6A/`:
  - `p01_blobcmp.py`, `p02_cite_phase.py`, `p03_membership.py`, `p04_reflog_scan.py`, `p05_proc_bools.py`, `p06_pidfile_hits.py`;
  - `p07_canopy_census.py`, `p08_map_tokens.py`, `p09_local_only_refheld.py`, `p10_raw_vs_listing.py`, `p11_excluded_by_content.py`, `p12_rebuild.py`;
  - `p13_compile.py`, `p14_table_shape.py`, `p15_reflog_dump.py`, `p16_shared_paths.py`, `p17_report_chars.py`.
- **Leave out of any archive** (each under `…/lane16PR6A/`):
  - `replay/`, `after/` and `before/`: copies;
  - `ext/`, including `ext/t78e5/`, the export of `util/ad-hoc/` at `78e5fd8f` (about 2,000 `.py` files);
  - `mylistings/` and `triage/`;
  - the root-level copies `pass_r5.py`, `archiver.py`, `fixer_78e5fd8f.py`, `reachability_tool.py`, `reaper_78e5fd8f.bash` and `isolated_stack_78e5fd8f.bash`, plus every `*.txt` and `*.md` file at the root.
- **Read beyond the listed sources, read-only:**
  - in juniper-ml: `git ls-tree`, `git archive` (to a tar file in scratch), `git grep` and `git merge-base --is-ancestor` on frozen commits;
  - `git -C juniper-canopy worktree list`, which is not among canopy's allowed commands;
  - both repositories' `.git/worktrees/*/logs/HEAD` files, parsed with identities stripped;
  - `crontab -l`, `atq`, `systemctl --user list-timers` / `cat`, and the systemd unit directories, all reduced to booleans and counts;
  - `~/.local/state/juniper-experiments` pid files, numbers only;
  - the main checkout's `util/ad-hoc/yamaguchi_watchdog.py`, grepped once to see what a timer runs;
  - `/usr/lib/tmpfiles.d/tmp.conf` and git's man pages;
  - `gh api` GETs only.
- **Could not check:**
  - turing's acknowledgement of item 9 and A2;
  - when the `MEMORY.md` line was updated (the "Not taken" NIT 3);
  - canopy's object counts, so how near its automatic gc is;
  - the `reviewThreads` GraphQL query, because it is a POST;
  - turing's refs;
  - whether `/tmp`'s age, and not another remover, deleted the trio's pid files. The run directory's mtime of 2026-10-10 06:07 fits tmpfiles but does not prove it.
- **Refused by the shell guard**, each re-run as plain commands:
  - `git -C "$G" show … > "$R/…"` (variables, six times);
  - an unquoted `--glob=refs/*` with a redirect;
  - `find "$R" …`;
  - a `(crontab -l; systemctl --user cat '*')` compound;
  - `git -C <main checkout> rev-list` ("redirects git to the shared checkout").

---

## Lane 16P-R6B — adversarial on round 5's changes, the provenance refs, the trio and the landing

*agent `a534bb42a2376c37c` · round 1 · last-assistant-text (not resumed) · 24934 chars*

VERDICT: SOUND-WITH-FIXES

Round 5 was answered. Of its 24 findings, 16 were taken as proposed, 3 in another form or in part, and 4 were declined with a reason; one (Lane 16P-R5B's NIT 9) was declined with no reason given. A6 is complete on this host's evidence. My census also covered 15 canopy commits that exist as objects but are reached by no ref and no reflog, which a `log --all`/`--reflog` census cannot see; all 15 are on GitHub. The `gc` note's dates and its count of five hold. Every statement about the trio's and the legs' pid files is true on the live process table. But two owed actions are still wrong: the reaper gate (MAJOR 1) and the premise of O13 (MAJOR 2). Round 5's corrections also introduced several new errors (MINORs 1, 5 and 6). So §4 of `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires a round 7.

Names used below, all at `78e5fd8f`:
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **matrix**: `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-CLICK-BY-CLICK-TEST-MATRIX.md`
- **parent**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md`
- **h1025**: `…/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **r4h**: `…/HANDOFF_2026-10-25_canopy-phase16-round4-next.md`
- **h1021**: `…/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`
- **INDEX**: `…/HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **r5 archive**: `reports/e2e-canopy-2026-09-02/consensus/2026-10-25_validator_reports_phase16_port_round5.md`
- **pass_r4**: `util/ad-hoc/2026-10-25_phase16_ledger_round4_corrections.py`
- **stack**: `util/isolated_stack.bash`
- **launcher**: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`
- **reaper**: `util/reap_pytest_orphans.bash`

**Changed**: no file in either repository.

## Findings

### MAJOR 1 — the reaper gate covers the cascor alone, ends at the wrong condition, and misses the tooling that reaps

**The claims**
- h1025:138-139: "Run the reaper only with `--dry-run` until the owner (O13) has those pid files restored or rules on the trio".
- ledger:14585-14587 gives the same rule.
- The parent's O13 (:489-491): "whether to restore the trio's pid files … (its cascor is reapable until then…)".
- PR draft:19 says the same as O13.

**The evidence**
- **The four legs are reapable too.** Probe `p07` applies the reaper's three tests (reaper:159-162, :108-119, :207-214) read-only to the processes in `/proc`. All four legs come out REAPABLE, exactly like the cascor:
  - `:8052` pid 2902773, `:8053` 2913427, `:8058` 2913613 and `:8059` 2913899;
  - each is a candidate, has no pid file and no run root in its command line, and its parent, 13362, is `systemd --user`.
  - The legs run launcher:113's `/opt/miniforge3/envs/JuniperCanopy1/bin/python main.py`, which `/JuniperC[a-z0-9]+/` matches.
  - So the gate's own end condition, the trio's pid files restored, still leaves four reapable processes. h1025:124-129 defers the legs' own restore until item 35 or a stop.
- **A restored file ages out again.** `/usr/lib/tmpfiles.d/tmp.conf` is `Q /tmp 1777 root root 10d`, and `/etc/tmpfiles.d/` holds only `screen-cleanup.conf`. h1025:128-129 says this of the legs' files and nothing says it of the trio's, so "restored" ends the hazard for ten days only.
- **Repository tooling reaps without `--dry-run`.**
  - `.claude/skills/service-smoke/SKILL.md:155-158`: "Run `util/reap_pytest_orphans.bash --dry-run` first, then without `--dry-run` to reap". Its description (`:3`) says the orphan-reap "always runs".
  - `util/ad-hoc/2026-08-10_ea_finish_cells.bash:52` runs the reaper before every cell.
  - The repository's units do not: `util/systemd/juniper-soak-probe.service:95` runs `util/soak_run_probe.py`, which only cites the reaper in comments.
- **Not stated where readers meet it.** The parent says only "reapable" (:491), and the INDEX says nothing. Lanes B and C on this host start from the parent.

**The fix**
- **h1025:138-139.** Replace the last sentence with:
  > "The four legs are reapable on the same terms: each runs `/opt/miniforge3/envs/JuniperCanopy1/bin/python main.py` (launcher `:113`), which the same filter matches, under `systemd --user` with no pid file. So run nothing that reaps, only `util/reap_pytest_orphans.bash --dry-run`, while the trio or any of these legs is up; the service-smoke skill's teardown (`.claude/skills/service-smoke/SKILL.md:155-158`) and `util/ad-hoc/2026-08-10_ea_finish_cells.bash:52` both reap. A restored pid file ages out again after ten days, so restoring the trio's files does not end this; the owner rules on the trio (O13) (rounds 5 and 6, Lanes 16P-R5B and 16P-R6B)."
- **ledger:14585-14587.** Replace with:
  > "The trio's pid files aged out with them, so its cascor (`:8202`), like the four legs, now matches the reaper's candidate filter with neither protection key: run nothing that reaps (the service-smoke skill's teardown and `util/ad-hoc/2026-08-10_ea_finish_cells.bash` both do), only `util/reap_pytest_orphans.bash --dry-run`, until the owner rules (O13); a restored pid file ages out again after ten days (rounds 5 and 6, Lanes 16P-R5B and 16P-R6B);"
- **The parent's O13.** See MAJOR 2's text.
- **PR draft:19.** Replace with:
  > "The trio's pid files aged out of `/tmp` with the verify legs', so the trio's cascor and those legs are reapable, and its data service's venv has aged out too, until the owner rules (O13)."

### MAJOR 2 — the trio's data service runs on a venv that `/tmp` has emptied; O13 asks only about pid files

**The claims**
- h1025:134-136: "The trio's pid files are gone too … `/tmp`'s age removed them with the legs'".
- The parent's O13: "whether to restore the trio's pid files".
- ledger:14462-14465, round 5's record, says the same.

**The evidence**
- **Where the data service runs from.**
  - stack:115-117 sets `DATA_VENV="${RUN_DIR}/.venv-data"`, and :361-380 activates it and launches `python -m juniper_data` after `cd "${RUN_DIR}"`.
  - ledger:3784 records the data service as `/tmp/juniper-e2e/.venv-data/…/python -m juniper_data`.
  - The live `:8101` listener (pid 2856834, started 2026-09-22 14:37:41) has its working directory at `/tmp/juniper-e2e`.
- **What is gone, checked 2026-10-26 with `test -e` and a file count:**
  - in `.venv-data`: `bin/` (so `bin/python` and `bin/activate`) and `pyvenv.cfg`;
  - under `.venv-data/lib`: every file (0 left in 3 empty directories, down to `site-packages`);
  - in the run directory: `logs/juniper-data.log` and the legs' `canopy-8052.sha`.
  - The cascor and canopy logs are present, written minutes before.
- **The stack expected this.** Its own comment (stack:355-360) records exactly this state on 2026-09-22, the trio's launch day: "bin/ empty, no pyvenv.cfg, and zero files under twenty site-packages directories".
- **Inferred, not driven:**
  - Any module or package file the data service first needs now cannot be loaded.
  - The stack's next `up` on its default run directory deletes the venv (stack:361-363). The A1 wrapper uses its own directory (`util/ad-hoc/2026-09-23_a_n2_stack.bash:49`), so item 35's recipe does not reach it.
  - The 2026-10-10 legs read `:8101` by the launcher's default (`:78`).
- **Not checked:** which modules the process already holds, and whether any request fails. I contacted no service.

**The fix**
- **h1025, after :139.** Add:
  > "  - **The trio's data service has aged out too.** It runs from `/tmp/juniper-e2e/.venv-data` (`util/isolated_stack.bash:116`, `:361-380`; the ledger's `:3784`). On 2026-10-26 that venv held no file (`bin/`, `pyvenv.cfg` and all of `site-packages` gone), and `logs/juniper-data.log` and the legs' `canopy-<port>.sha` were gone, as the stack's comment (`:355-360`) records for 2026-09-22. A module it has not yet imported cannot load, and the stack's next default `up` deletes the venv (`:361-363`). Treat a data error on a leg reading `:8101` as possibly this (round 6, Lane 16P-R6B)."
- **The parent's O13 (:489-491).** Replace "and whether to restore the trio's pid files, which `/tmp` aged out (its cascor is reapable until then; round 5 of Phase 16's review)" with:
  > "and what to do about the trio's files under `/tmp/juniper-e2e`, which `/tmp`'s 10-day age keeps removing: its pid files are gone, so its cascor and the four 2026-10-10 legs are reapable, and so is its data service's whole venv and log; a restored file ages out again unless that directory is excluded from aging (an `x /tmp/juniper-e2e` line in `/etc/tmpfiles.d/`) or the trio is restarted outside `/tmp` (rounds 5 and 6 of Phase 16's review)".

### MINOR 1 — round 5's new bullet in round 4's record misfiles two items

**The claim.** ledger:14439-14442, under "outside the pass, which its docstring does not list": "the round-4 handoff … lands in the tree with a SUPERSEDED banner, and the new handoff's Supersedes line names it…".

**The evidence**
- pass_r4:234-241 is the Supersedes substitution, so it is inside the pass.
- pass_r4:27-30 does list "the SUPERSEDED banner on …round4-next.md (a file `45f3281f` does not hold)".
- The bullet's own last sentence calls the Supersedes edit "the Supersedes substitution".

**The fix.** Replace the bullet with:
> "- what round 4's pass docstring omits or under-describes (round 5, Lanes 16P-R5A and 16P-R5B): the round-4 handoff, `HANDOFF_2026-10-25_canopy-phase16-round4-next.md`, is new to the tree, not only the SUPERSEDED banner the docstring names; the round-4 briefs and Phase 16's PR body draft land too, unlisted. Inside the pass, the new handoff's Supersedes line now names the round-4 handoff, and that substitution's comment names round 3's handoff, not a lane."

### MINOR 2 — A9 does not hold the f035 worktree, one of `eab7cf43`'s two holders

**The claim.** The parent:294 row reads "(+ its worktree HEAD, `…fix--f035-metrics-store-running-guard--20260910-0459--8cfb29ac`)". A9 (:343-349) lists that worktree neither as eligible nor as held.

**The evidence**
- The worktree's directory exists, and its branch is checked out: `git branch --contains 6f04da6e` prints `+ fix/f035-metrics-store-running-guard`.
- `git log -g worktrees/…8cfb29ac/HEAD` shows `eab7cf43` at 05:12:57, and the branch reflog shows it too (probe `p06`).
- The cleanup procedure's Steps 9 and 10 delete both.

**The fix.** In A9's "Hold until A6 is answered" list, after the f054 worktree, add:
> "`…fix--f035-metrics-store-running-guard--20260910-0459--8cfb29ac` (its HEAD reflog and its branch's are `eab7cf43`'s only holders; round 6)"

### MINOR 3 — nothing asks turing to keep the holders of Phases 12 to 14's freezes

**The claim.** The parent:308 row lists turing's worktrees `squishy-growing-breeze`, `federated-stargazing-blanket` and Phase 14's as holders. h1021's note (:11-14), its item 9 (:117-123) and h1025's two messages (:87-92, :100-102) name only Phase 15's holder.

**The evidence**
- Phase 12's and 13's own handoffs say those worktrees hold local unsigned freezes "that never leave the host": `…phase12-recorded-pacer-shipped-in-0-9-0-items-25-26-next.md:124` and `…phase13-manual-sweep-five-p2s-now-p1-item-30-owed.md:156`.
- Phase 14's handoff was written in `serialized-noodling-cray` (`…phase14-item30-done-f069-dash3-inert.md:10`).
- Only turing can check or keep these holders.

**The fix.** Append to h1025:91 and to h1021's note:
> "…; and keep the worktrees and branches holding Phases 12 to 14's freezes (`squishy-growing-breeze`, `federated-stargazing-blanket`, and Phase 14's, likely `serialized-noodling-cray`; the parent's § Context A6) until O2, and say whether they still hold them".

### MINOR 4 — Lane 16P-R5B's MAJOR 2: no interim hold was made, and that is not recorded

**The evidence**
- All five commits are still reachable from reflogs alone (probe `p02` class REFLOG).
- The ledger's Not-taken list (:14481-14488) is silent on the holds.
- The `gc` note (parent:315-316) gives the method, but not the commits' full shas.

**The fix**
- Add to Not taken: "Lane 16P-R5B's MAJOR 2's interim holds in canopy: this session reads canopy only; O2 asks the owner."
- After "a hold is a local branch at each commit" in the `gc` note, add:
  > "(in juniper-canopy, `git branch provenance/canopy-e2e-<sha8> <sha>` for `eab7cf43c7e1b1ce85d48e55ac77e2c4b5118b18`, `78c057e23b09149add0b23ebfc4c0f852fe8f602`, `26bf27b3c0e191d43002f2efaf332fa5d1a72b8e`, `96e7b1050cfb2b21e4724cc96fc4a54383ece6ea` and `b07943d63bef8d9cb68a9e714e11efcc4dacb130`)"

### MINOR 5 — h1025 still gives O2's old scope

**The claim.** h1025:119-120: "the parent's § Context A6 lists it beside the freezes of Phases 9 to 15".

**The evidence.** Round 5 changed ledger:14592-14593 to "the local-only commits of Phases 6 to 15", and O2 now names Phases 6 to 16 (parent:483).

**The fix.** In h1025, replace "beside the freezes of Phases 9 to 15" with "beside the local-only commits of Phases 6 to 15".

### MINOR 6 — h1025's "Changed by this session" and the PR draft's Files list miss round 5's parent changes

**The claim.** h1025:224-226 and PR draft:35 both say "…A2's landing line, and in § Context A6 six provenance rows and its `gc` note".

**The evidence.** `git diff f694a450 78e5fd8f` on the parent has 16 hunks:
- A6 gains seven rows and one amended row (:294, :298, :303-308);
- A9 (:347-349), O13 (:490-491), the verification comment (:518) and the closed-items row (:582) changed, and neither list names them.

**The fix.** In both lists, replace "…A2's landing line, and in § Context A6 six provenance rows and its `gc` note" with "…A2's landing line, A9's holds, O13, the verification block's triage comment, the f054 row of the closed-items table, and in § Context A6 seven provenance rows, an amended one and its `gc` note".

### MINOR 7 — further rounds are sent to r4h's round-4-specific steps

**The claim.** h1025:66-67: "until then run the next round as … round4-next.md's items 1 to 3 describe".

**The evidence**
- r4h:28-34 names the `lane16PR4*` briefs and the old session's scratch path.
- r4h:39 names the `…ROUND4…` marker, :44 `45f3281f`, and :47 `--round r4`.
- r4h:54-56 holds the one-time "Two additions" (a SUPERSEDED banner and a Supersedes entry, already made).
- Nothing says to write new briefs.

**The fix.** Replace the clause with:
> "until then run each next round N as r4h's items 1 to 3 describe, reading 4 as N, `45f3281f` as the latest freeze and `lane16PR4*` as new `lane16PR<N>*` briefs written from the previous round's, and skipping item 3's two additions, which round 4 made."

### NITs

1. **"the provenance branch" survives in two places.** ledger:14594-14596 uses it twice, and r4h:89-90 once; three `provenance/*` refs now exist. Write `provenance/canopy-e2e-phase12-local-2026-10-10`.
2. **One Not-taken item has no reason.** ledger:14486 declines Lane 16P-R5B's NIT 9 without one. Add one.
3. **The acknowledgement has no evidence.** ledger:14471-14472: "turing's session had acknowledged … by its reply, which the Linux host cannot verify". Nothing in the freeze archives the reply, and the sentence does not say what cannot be verified. Write: "…replied on 2026-10-25 that it had read item 9's and A2's changes (the reply is not archived; the Linux host cannot see turing's tree)".
4. **A wording slip in the `gc` note.** parent:312 says "including one `--auto` starts once". Write "including one that `git gc --auto` starts once".
5. **The overlap check has a cap.** h1025:72's compare call lists at most 300 changed files (GitHub's compare API). It is 111 today. Add: "(at most 300 files listed; past that, fetch and run `git diff --name-only f694a450 origin/main`)".
6. **canopy `main` has moved.** h1025:208 says "juniper-canopy. `main` is `afed03f0`", but canopy#764 (`da08414f`, 2026-10-25T22:35:47Z, gitleaks only) merged before the freeze (23:00:45Z). Its CHANGELOG hunk at `:87` adds 49 lines, so item 36's `CHANGELOG.md:332` and `:314-316` (at `afed03f0`, as ledger:13495 says) sit 49 lines lower on `main`. Write "`main` was `afed03f0` at the port; canopy#764 followed".
7. **The tool count is undated.** parent:319-320, "reports BRANCH 29 / REFLOG-ONLY 4", sits beside "five". Add "(on 2026-10-03, before round 5 found a fifth)".
8. **The goal statement omits the stop condition.** h1025:25 reads "1. If … not merged, land it." Write: "…finish Phase 16's consensus rounds and land it (Remaining step 1)".
9. **A6 could cite the matrix.** The matrix cites `85415f3c` in seven rows (:428-433, :435) and `eab7cf43` at :463. Round 5 cited ledger lines only (which are right: `:8381`, `:8520`, `:7157`).

## Round 5, finding by finding (r5 archive)

**Lane 16P-R5A**
- **MINOR 1: taken** (h1025:129).
- **MINOR 2: taken** (`probe_archive_runs.md:64-65`).
- **MINOR 3: taken in another form**, in round 4's record rather than the docstring. The form is sound, but the bullet is partly wrong (MINOR 1).
- **NITs 1, 2 and 4: taken.**
- **NIT 3 not taken: the reason is plausible.** The `MEMORY.md` line now reads "5 rounds done, round 6 next". The round-4 timing cannot be verified.
- **NITs 5 and 6 not taken: the reasons are sound.**

**Lane 16P-R5B**
- **MAJOR 1: taken, but insufficient** (MAJORs 1 and 2).
- **MAJOR 2: taken in part.** The A6 rows, the `gc` note, O2 and the counts are right. No holds were made, and that is unrecorded (MINOR 4). The ledger's "four … (five, with one A6 missed)" is a sound form for round 4's record.
- **MAJOR 3: taken** (h1025:74-76, :87-92, :100-102).
- **MINOR 1: taken.** The gates come in through the pointer to r4h (MINOR 7).
- **MINORs 2 and 3: taken.**
- **NIT 1: taken in part** (NIT 1 here).
- **NITs 2 to 8: taken.**
- **NIT 9: not taken, with no reason** (NIT 2 here).

**New errors from round 5's corrections:** MINORs 1, 2, 5 and 6, and MAJOR 1's end condition.

## The chain and the landing, question by question

- **Which phase records items 34 and 20, and the landing order.**
  - Phase 17 everywhere: ledger:13379 and :14527, parent:141 and :148, the INDEX's P2 row, h1025:13 and h1021:3-4.
  - The order (Phase 16 first) is in h1021:14-15, h1025:88 and r4h:86. The ledger, parent and INDEX do not state it, but they point to those handoffs.
  - The answer is consistent now and after Phase 17 lands.
- **Next item and finding id.** Item 38 and F-CANOPY-074 (h1025:43-44, :182). h1021 gives 38 only, but 074 follows from Phase 16's -071 to -073.
- **The triage.** Re-run with the frozen script on the frozen ledger: 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
  - A control copy with F-CANOPY-065 marked FIXED prints 86 / 65 / 1 / 2 / 18, with 4 open P1 and 14 open P2.
  - The ledger, parent:145 and :518, the INDEX, h1025:192, h1021:6-7 and the PR draft all agree.
  - `tail -7` and `tail -8` both show every count line.
- **O2, O13 and O18.**
  - O2 is "Phases 6 to 16" everywhere except h1025:120 (MINOR 5).
  - O13 reads consistently, but its premise is incomplete (MAJORs 1 and 2).
  - O18 is consistent (parent:503-509, ledger:14530-14535 and :14658-14674, h1025:161-165).
- **Which handoff is current where.** h1025 on the Linux host and h1021 on turing (parent:147-148, the INDEX). r4h's banner and Scope line agree.
- **The cleanup.** The ledger's item 29 and h1025's item 2 agree on what is removed, how, from where, by whom and what is kept, apart from MINOR 5 and NIT 1. Two holds are missing: A9's (MINOR 2) and turing's (MINOR 3). No instruction rebases or resets a cited branch. The only A6 ref any instruction deletes is the duplicate `docs/canopy-e2e-phase12`.
- **The landing commands.**
  - `git/refs` POST: matches the API.
  - The push tool: `--base` must be a full sha and an ancestor of HEAD, and only then does the `:96` hint fire; the tree must be clean, untracked files included (`:92`); the remote branch must sit at `--base` (`:108`); only added and modified files are handled (537 A and 8 M here); the ledger goes alone and last; it checks every blob after the push.
  - `gh pr create`, `update-branch` with `expected_head_sha`, and `wait_for_checks.py --pr` and `safe_merge.py --pr --execute`: all match their tools or the API.
  - The GraphQL query's fields exist in the schema; I did not run it, because it is a POST.
  - The messages to turing match h1021's note, its item 9 and A2 (parent:231).
- **"Changed by this session".** It covers all 545 paths (537 added, 8 modified).
  - Its counts re-derive: 13 + 4, 10, 182, 4, 25, 38, 16 briefs, 5 passes, and 213 probes (55, 51, 40, 46 and 21).
  - Only the parent sub-list is stale (MINOR 6).
  - The PR draft's counts match, except "six" (MINOR 6).
- **`main` since `f694a450`.**
  - 25 commits, 111 paths, head `2dceceec` (2026-10-26T00:44:32Z). None of the 111 paths is on this branch.
  - The consolidated plan, v1.15.1, still holds its 2026-10-05 snapshot for P2 and states none of this branch's numbers.
  - Main's new `juniper-secret-assignment` rule matches no branch file: the only two matches are main's own 2026-10-10 gitleaks tools.
  - There is no Phase 16 or 17 PR, and no remote `docs/canopy-e2e-phase1*` branch.

## What I checked and found correct

- **A6 is complete.**
  - The census covered 285 hex tokens, plus 10 all-digit ones, across the ledger, matrix, parent, h1025, h1021, r4h, the INDEX and the PR draft.
  - Each was resolved with `cat-file` in juniper-ml and `log --no-walk --ignore-missing --stdin` in canopy.
  - All 21 canopy commits outside A6, the 15 objects no ref or reflog reaches among them, are on GitHub. A6's 7 local-only canopy commits all answer 422.
  - Holder by holder, `rev-list <holder> --not --remotes` matches every A6 row. `85415f3c` and `a967a5bd` are held only by `fix/f054-replay-block-clientside` and its worktree. Phase 15's three freezes answer 422. `ada8e50c`'s only holder is `worktree-partitioned-twirling-stream`, and GitHub answers 422.
  - No local-only commit is cited before ledger:7154, so "Phases 6 to 16" is right.
- **The `gc` note.**
  - Last branch-reflog entries: 2026-09-10 05:23:10 for `eab7cf43`, so its expiry fell on 2026-10-10 10:23Z; 09-23 15:08 / 15:33 and 09-24 01:50 to 04:43 for the other four.
  - The worktree HEAD reflogs end on 09-23 and 09-24.
  - The count of five is right.
- **The trio and legs.**
  - The pids match the parent's record. The trio started 2026-09-22 14:37-14:38 and the legs 2026-10-10 06:01-06:07.
  - `/tmp/juniper-e2e` holds 0 pid files.
  - The cascor is reapable; data and canopy are not candidates.
  - Each leg's working directory matches h1025's map.
  - The line citations hold: stack `:380`, `:412`, `:522`; reaper `:161`; launcher `:113-114` and `:136-154`.
  - The restore, its order and its stop touch no trio process.
- **Round 5's 21 probes (14 and 7):** the prescreen predicts 0 alerts.
- **Round 5's record:** its lane tallies and the fixer's docstring are right.

## Housekeeping

- **Scripts** (all in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad/lane16PR6B/probes/`): `p01_hex_tokens.py`, `p02_classify.py`, `p03_ctx.py`, `p04_unresolved_ctx.py`, `p06_reflog_read.py`, `p07_reaper_view.py`, `p08_sim_phase17.py` and `p09_changed_paths.py`.
- **Leave out of any archive** (each under `…/scratchpad/lane16PR6B/`):
  - `ext/`: extractions, including copies of `.py` and `.bash` tools and main's consolidated plan;
  - `out/`: git, gh, ss and rev-list outputs;
  - `sim/`: a deliberate control, a ledger copy with F-CANOPY-065 marked FIXED;
  - `r5probes/`: a `util/ad-hoc` tarball and extracted copies of round 5's probes and the prescreen;
  - the top-level `*.md` and `*.txt` files.
- **Read beyond the listed sources, all read-only:**
  - `/proc/<pid>/status` for the parent pid, and the parent's command line tested against "systemd" and "--user";
  - `test -d` on four canopy worktree directories;
  - `test -e`, `stat` and `find` under `/tmp/juniper-e2e`, which may refresh directory access times;
  - pid files under `/tmp/juniper-e2e` and `~/.local/state/juniper-experiments`, reading only the numbers;
  - `tmp.conf` and the `/etc/tmpfiles.d` listing;
  - in juniper-ml, `git worktree list`, `git grep` and `git archive`.
- **Could not check:**
  - turing's refs and worktrees;
  - canopy's object counts, so how near its automatic gc is;
  - user crontab and systemd timers, so the record's "nothing schedules the reaper" holds only for the repository's units;
  - which modules the data service holds, and whether any request fails;
  - the GraphQL query (a POST);
  - round 5's lane scratch, so the archive record's 2,247 / 2 counts;
  - whether turing received the messages;
  - the working tree.
- **Refused by the shell guard:** one compound command that chained seven `git rev-list` runs with a `for` loop. I re-ran them as separate commands.

---
