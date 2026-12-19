<!-- markdownlint-disable -->

# Phase 16 (the port) ledger validation, round 7 — validator reports (verbatim)

Two lanes reviewed the frozen local commit 9c285e55 (juniper-ml worktree distributed-giggling-clarke, branch docs/canopy-e2e-phase16), round 6's pass and what came with it: the 30 substitutions of util/ad-hoc/2026-10-26_phase16_ledger_round6_corrections.py, among them the reaper rule and the data venv in the new handoff's item 29, the parent's O13, A9 and new paragraph of turing's holders, the gc note and round 4's to 6's records; turing's 2026-10-25 freeze-check exchange, archived verbatim; round 6's 25 archived probes, two edited by the CodeQL fixer; the round-6 handoff with its SUPERSEDED banner; and Phase 16's PR body draft. Briefs: reports/e2e-canopy-2026-09-02/drafts/lane16PR7_common_brief.md and lane16PR7{A,B}_phase16_port_brief.md.

## Lane 16P-R7A — replay and re-derivation of round 6's pass, records and probes

*agent `aee567829474d610b` · round 1 · last-assistant-text (not resumed) · 16258 chars*

VERDICT: SOUND-WITH-FIXES

Round 6's pass replays byte for byte. Its `--check` is accurate, and the docstring's list of what lies outside the pass is complete. Nearly every figure the pass adds re-derives at source. The turing record matches its transcript character for character, and all 25 probes rebuild from their lane sources. The archive run and the triage both re-derive exactly.

There is one MAJOR. Round 6 wrote a new reaper gate into the parent's O13, and that gate lifts on the owner's answer with no condition on the four legs. This is the defect round 6 fixed everywhere else. There are also seven MINORs and six NITs.

**Names used below** (line numbers are at `9c285e55`):
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **parent**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md`
- **h1025**: `…/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **r4h**: `…/HANDOFF_2026-10-25_canopy-phase16-round4-next.md`
- **r6h**: `…/HANDOFF_2026-10-25_canopy-phase16-round6-next.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **turing record**: `reports/e2e-canopy-2026-09-02/phase16-port/turing_messages_2026-10-25.md`
- **port README**: `reports/e2e-canopy-2026-09-02/phase16-port/README.md`
- **pass**: `util/ad-hoc/2026-10-26_phase16_ledger_round6_corrections.py`
- **reaper**: `util/reap_pytest_orphans.bash`
- **round-6 archive**: `reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round6.md`

## Findings

### MAJOR 1 — the parent's O13 lifts the reaper gate without the legs
- **Claim.** parent:505-506: "Until then run the reaper only with `--dry-run`, and nothing that reaps (rounds 5 and 6 of Phase 16's review)."
- **Evidence.**
  - Every other statement of this gate makes the legs a condition: ledger:14518 ("until the owner rules on the trio and the legs are stopped"), ledger:14644-14645, h1025:147 and PR draft:19.
  - The legs are reapable now. My probe `p03` applies the reaper's `:89`, `:93-119`, `:123-129`, `:161` and `:207-214` read-only. All four legs (`:8052` pid 2902773, `:8053` 2913427, `:8058` 2913613, `:8059` 2913899) give `candidate_161=True` (`JuniperCanopy1`), parent 13362 (the reaper's `SYSTEMD_USER_PID`), P1=False, P2=False and `reapable=True`. That holds with `TMPDIR` unset and with it set to scratch.
  - The parent names the legs only at :502, as reapable. "Until then" ends at the owner's answer to O13.
  - So the parent lifts the gate while item 35 still needs the legs. h1025 calls the parent authoritative for P2, and Lanes B and C start from it. This is R6A's MAJOR 1 ("once O13 is answered, the rule lifts while the legs … are still exposed"), re-created in round 6's own new sentence.
- **Fix.** parent:505-506: replace "Until then run the reaper only with `--dry-run`, and" with "Until the owner rules and the four legs are stopped, run the reaper only with `--dry-run`, and".

### MINOR 1 — h1025 gives two end conditions for one gate
- **Claim.** h1025:145 says "**Nothing may reap while the trio or a leg is up.**" The same bullet at :147 says "Until the owner rules on the trio (O13) and the legs are stopped…", and :149 says "A restored pid file does not end this".
- **Evidence.**
  - O13 offers the owner rulings that keep the trio up (restored pid files, an `x` line). Such a ruling satisfies :147 and breaks :145.
  - The ledger (:14518, :14644-14648) and PR draft:19 use :147's form only. They treat a restored file as a limitation ("protects only … and only for ten days"), not as a bar.
- **Fix.** To match the ledger:
  - h1025:145: replace the bold headline with "**Nothing may reap until the owner rules on the trio and the legs are stopped.**";
  - h1025:149: replace "A restored pid file does not end this:" with "A restored pid file protects only some runs:".
  - The alternative is to carry h1025's stricter form into the ledger and the PR draft.

### MINOR 2 — O13's "restarted outside `/tmp`" protects nothing
- **Claim.** parent:503-505: "…or the trio is restarted outside `/tmp`, and it protects only a reaper run whose run directory resolves to `/tmp/juniper-e2e`".
- **Evidence.**
  - The reaper scans only two roots: `EXP_RUN_ROOT` (`:88`) and `${JUNIPER_E2E_RUN_DIR:-${TMPDIR:-/tmp}/juniper-e2e}` (`:89`), for `*.pid` files at depth 3 or less (`:93-105`).
  - The stack writes its pid files in its run directory (`util/isolated_stack.bash:115`, `:380`, `:412`, `:522`). The cascor's command line carries no root (P2=False).
  - So a trio restarted outside `/tmp` has no protection unless its run directory lies under `~/.local/state/juniper-experiments`. The launcher warns of exactly this class: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash:30-36`.
- **Fix.** Replace "or the trio is restarted outside `/tmp`, and it protects only a reaper run whose run directory resolves to `/tmp/juniper-e2e` (`util/reap_pytest_orphans.bash:89`)." with: "or the trio is restarted with its run directory under `~/.local/state/juniper-experiments` (the reaper's other root, `util/reap_pytest_orphans.bash:88`, which `TMPDIR` does not move); a file under `/tmp/juniper-e2e` protects only a reaper run whose run directory resolves there (`:89`), and one anywhere else protects nothing."

### MINOR 3 — the pass's docstring misquotes `/tmp`'s tmpfiles line
- **Claim.** pass:18: "``/tmp``'s tmpfiles line (``q /tmp 1777 root root 10d``)", given among the lines the docstring says were re-derived.
- **Evidence.**
  - `/usr/lib/tmpfiles.d/tmp.conf` holds `Q /tmp 1777 root root 10d`. The lowercase line, `q /var/tmp 1777 root root 30d`, is `/var/tmp`'s.
  - The stack's own comment (`isolated_stack.bash:356`) and R6B's MAJOR 1 both quote `Q`.
- **Fix.** Note it in round 7's record: "round 6's pass docstring quotes `/tmp`'s line as `q …`; it is `Q /tmp 1777 root root 10d`". Alternatively, edit pass:18; a docstring edit does not change the replay.

### MINOR 4 — round 6's record overstates Lane 16P-R6A
- **Claim.** ledger:14506: "The pass replays byte for byte, its figures re-derive, …"
- **Evidence.** The round-6 archive, line 13: "almost every figure it adds re-derives at source". The lane's NIT 1 (the 2026-11-03 date) and NIT 7 (h1025's line numbers) are figures that did not re-derive.
- **Fix.** Replace "its figures re-derive" with "almost every figure it adds re-derives".

### MINOR 5 — the port README's file table omits the turing record
- **Claim.** port README:8-14 lists five files. At `9c285e55` the directory holds six besides the README; the sixth is the turing record, new in round 6.
- **Fix.** Add this row after the `probe_archive_runs.md` row:
  `| `turing_messages_2026-10-25.md` | The 2026-10-25 freeze-check exchange with turing's Phase 17 session, verbatim with its timestamps: the Linux host's message and turing's reply (round 6 of Phase 16's review). | copied from the Linux-host session transcript `537acbf9-3e35-4f0c-987e-c0012459ad15` |`

### MINOR 6 — which rounds ran from r4h
- **Claim.** r4h:5 (its banner): "ran Phase 16's rounds from round 4 on, from this file". h1025:70: "(round 4 ran from `…round4-next.md`)".
- **Evidence.**
  - r6h:5: "ran round 6 from this file".
  - r6h:15 names r4h as its predecessor, and r6h:62-81 records rounds 4 and 5 as one session's work.
  - So rounds 4 and 5 ran from r4h. r4h's banner became false in round 6, and h1025 leaves out round 5.
- **Fix.**
  - r4h:5: replace "rounds from round 4 on, from this file" with "rounds 4 and 5 from this file, and round 6 from `HANDOFF_2026-10-25_canopy-phase16-round6-next.md`".
  - h1025:70: replace "(round 4 ran from" with "(rounds 4 and 5 ran from".

### MINOR 7 — turing's branch is not "#2263's head"
- **Claim.** parent:312: "turing's `docs/canopy-e2e-phase12` (#2263's head, …)".
- **Evidence.**
  - `gh api …/pulls/2263`: head sha `e6a463ac`, with two commits, `7d94577e` and `e6a463ac`.
  - `gh api …/commits/c626e847` and `…/190c896c` both return "No commit found".
  - GitHub holds `e6a463ac` and its ancestry, and neither Phase 12 freeze. So the branch that holds the freezes is turing's local branch of that name, not #2263's head.
- **Fix.** Replace the parenthetical with "(turing's local branch of #2263's head name; #2263's commits `7d94577e` and `e6a463ac` hold neither freeze; not the Linux host's branch of that name)".

### NITs
1. **ledger:14491, the reason "which people read and no tool parses".** R5B's NIT 9 itself says "which Lane 16P-R4A's own parser miscounted". Archived probes do parse the list: `2026-10-25_phase16_r3_a_cq_invert_fix.py:21` and `2026-10-25_phase16_r4_a_probes_p18_fix_header_tallies.py:19-21`. No review tool parses it. Write "which no review tool parses (only lanes' probes have; Lane 16P-R4A's miscounted it)".
2. **h1025:153-154, "…and `logs/juniper-data.log` was gone, the state the stack's own comment (`:355-360`) records".** The comment records only an earlier venv: "bin/ empty, no pyvenv.cfg, … zero files under twenty site-packages directories". It says nothing of the log. Today `bin/` itself is absent (`ls -laR`).
3. **"Only for ten days" (ledger:14647) and "`/tmp` ages it again after ten days" (h1025:149-150).** Per tmpfiles.d(5), the file is kept while its atime, mtime or ctime is newer than the age. `/proc/mounts` shows `/tmp` with neither `relatime` nor `noatime`, so every read refreshes atime, and the reaper reads each pid file it finds (`:100`). Write "for ten days after it was last read or written".
4. **h1025:141, "(today's `:380`, `:412`, `:522`)".** This is undated, and the file is unchanged on the branch. Write "(`f694a450`'s …)".
5. **r6h:98 and the turing record disagree on one send.** r6h gives "2026-10-26 ~06:55Z"; the turing record (:17) gives "sent 2026-10-26T06:41:08Z" for the same answer. r6h:9 also says "Written: 2026-10-25" while recording that send. I could not check which time is right.
6. **Attributions.** The docstring (pass:13-14) says "The lane that raised each change is named beside it", but two comments break it:
   - the Supersedes comment (pass:182) names the round-6 handoff's step 3 rather than a lane;
   - the PR draft's turing-exchange entry (pass:367-370) sits under a comment naming two lanes that did not raise it.

   Separately, ledger:14527 lists R6B's NIT 7 without "in another form".

## What I checked and found correct
- **The pass.**
  - `--check` reports 30 substitutions (8 / 10 / 6 / 5 / 1) and writes nothing; the hashes are unchanged.
  - The real run makes all five files byte-identical to `9c285e55`'s. A second run refuses with exit 1.
  - "Not part of this pass" is complete against the 37 paths of `git diff --name-only 78e5fd8f 9c285e55`.
  - The "sixteen hunks" are `-U0` at `78e5fd8f`. The Changed lists in h1025 and the PR draft name all 18 of the parent's hunks.
- **The reaper.**
  - Five of the seven listeners are reapable: the cascor and the four legs. The data service and the trio's canopy are not candidates.
  - The skill's `:155-158` and `ea_finish_cells.bash:52` both reap.
  - None of the cited tools changes on the branch.
- **The stack and the trio.**
  - `:115`, `:116`, `:355-363`, `:361-380`, `:380`, `:412` and `:522` are as cited. `do_up` has no port pre-check for the trio's ports, so `up` reaches `:361-363`.
  - The venv holds 0 files in 4 directories, and `logs/juniper-data.log` is absent.
  - Leg map: `:8052` and `:8053` run with demo flag `0` against `:8101`; `:8058` and `:8059` with demo flag `1` against `:9`. Working directories match h1025's map.
  - The legs started 2026-10-10 06:01-06:07 and the trio 2026-09-22 14:37-14:38, under `systemd --user`.
- **tmpfiles.** `/etc/tmpfiles.d/` holds only `screen-cleanup.conf`. The installed man page says `x` excludes a directory and its content; `X` would not.
- **canopy.**
  - The five full ids are right, and no branch contains any of them.
  - The rebase entries are at 2026-10-05T11:49:03Z and 2026-10-08T12:23:25Z, which plus 30 days give 11-04 and 11-07. The first freeze entry is 2026-10-04T21:04Z, which gives 11-03. The worktree HEAD reflogs agree.
  - The provenance refs were created 2026-10-25T21:36Z; three are on this host.
  - The reachability tool's fixed list has 33 entries (15 canopy, 18 ml) and holds none of the three.
  - The f035 worktree sits at `6f04da6e`. Both its reflogs name `eab7cf43` (commit 10:12:57Z, amend 10:23:10Z, 2026-09-10).
  - canopy#764 merged at 2026-10-25T22:35:47Z as `da08414f`, parent `afed03f0`; its five files are all gitleaks work. The local canopy clone has not fetched it: its `main` is `c25ca20c` and `origin/main` is `afed03f0`.
- **The turing record.**
  - Both messages are byte-equal to the transcript: line 1696 at 22:08:44.312Z and line 1716 at 22:11:37.310Z.
  - Addressee and sender are the bridge session.
  - All 14 commits it names are absent on this host. No email or secret shapes.
- **The round-6 record.**
  - Lane tallies are 1/7/7 and 2/7/9. The archive's character counts, 18,340 and 24,934, match its text.
  - Every lane finding is accounted for, taken or not taken. "Four" re-derives, and round 4's bullet checks against round 4's docstring and file list.
- **The probes.**
  - All 25 compile, and the prescreen is silent on them and on the 213.
  - All 25 rebuild exactly: 23 directly, and `p06` and `p12` via the prescreen plus the fixer's `fix_file`.
  - None holds a whole private-key marker.
- **The archive.**
  - All 17 listings verify against git objects.
  - 2,260 files give 25 / 0 / 2,235, every excluded file a recognised copy, and 0 unaccounted for.
  - "No gate reads" the PR draft holds: pre-commit's global exclude covers `reports/` and `prompts/`.
- **Shape.** The only mismatched table row is the pre-existing ledger:3584. No line the pass added is over 512 characters. The turing record's 530-character line 39 is inside the verbatim message.
- **Triage.** 86 / 64 / 1 / 2 / 19, with 0 open P0, 5 open P1 and 14 open P2.

**Changed:** no file in either repository.

## Housekeeping
- **Scripts**, all in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad/lane16PR7A/`:
  - `p01_turing_msgs.py`, `p02_turing_peer.py`, `p03_reaper_view.py`, `p04_leg_env_two.py`;
  - `p05_unbatch.py`, `p06_compile.py`, `p07_rebuild.py` (edited once by `sed`, to load the fixer under its real name), `p08_markers.py`;
  - `p09_rawdiff_vs_listing.py`, `p10_archive_census.py`, `p11_table_shape.py`, `p12_email_secret_scan.py`, `p13_report_chars.py`.
- **Leave out of any archive** (each under `…/lane16PR7A/`):
  - `replay/`, `before/` and `after/`: copies;
  - `ext/`: extractions, including `ext/workflows/` and two copies of the fixer;
  - `frozen_probes/`: the 238 archived probes;
  - `rebuild_prefix/`: reconstructions;
  - `triage/`;
  - the root-level `pass_r6.py`, and every root-level `*.txt`, `*.json`, `*.tsv`, `*.bin`, `*.md` and `*.diff` file.
- **Read beyond the listed sources, read-only:**
  - `~/.local/state/juniper-experiments` pid files, as booleans and counts only;
  - `ps -eo pid=,user=,cmd=` inside `p03`, never printed;
  - `/proc/mounts`, `findmnt` and `/usr/lib/tmpfiles.d/tmp.conf`;
  - in juniper-ml, `git ls-tree` and `git grep` on frozen commits;
  - in canopy, `git diff --raw` against the empty tree;
  - `p01` printed the 50-character summary field of the archived SendMessage, which is that message's own opening.

  My `ls`, `find` and `os.walk` of `/tmp/juniper-e2e` refreshed its directories' atimes, because `/tmp` is mounted with full atime updates.
- **Could not check:**
  - r6h's ~06:55Z, and the turing record's three "Not archived" timestamps and the session name "canopy": the brief limits the transcript to the two archived messages;
  - "byte-identical to its copies" and "as its dry run had": round 5's copies and the dry-run output are not permitted sources;
  - whether the reachability tool prints 29 / 4 today: it needs canopy `cat-file` and `merge-base`;
  - turing's refs and worktrees;
  - any data-service request.
- **Refused by the shell guard:** one compound `git ls-tree … && …; for r in …; do grep …; done`. I re-ran it as a plain git command and a separate loop.

---

## Lane 16P-R7B — adversarial on round 6's changes: the reaper rule, the trio, the holders and the landing

*agent `a0388c5ce928bd095` · round 1 · last-assistant-text (not resumed) · 24916 chars*

VERDICT: SOUND-WITH-FIXES

Round 6 answered all 33 of round 6's findings: 23 as proposed, 7 in another form or in part, 1 by recording it, and 2 left with a sound reason. The turing record matches the session transcript exactly, and A9 now holds every canopy worktree that A6 names as a holder. Main has moved 29 commits since the base and shares no path with this branch. Two owed actions are still wrong, though, so §4 of `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires a round 8:

- **The reaper rule.** It still ends on the owner's ruling rather than on protection, and one of O13's options leaves the trio unguarded (MAJOR 1).
- **Item 29's canopy cleanup.** It goes through a procedure that pulls the trio canopy's own source tree (MAJOR 2).

**Names used below** (all at `9c285e55` unless stated):
- **ledger**: `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`
- **parent**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md`
- **h1025**: `…/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`
- **h1021**: `…/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`
- **r6h**: `…/HANDOFF_2026-10-25_canopy-phase16-round6-next.md`
- **PR draft**: `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`
- **record**: `reports/e2e-canopy-2026-09-02/phase16-port/turing_messages_2026-10-25.md`
- **pass**: `util/ad-hoc/2026-10-26_phase16_ledger_round6_corrections.py`
- **r6 archive**: `reports/e2e-canopy-2026-09-02/consensus/2026-10-26_validator_reports_phase16_port_round6.md`
- **procedure**: `notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md`
- **reaper**: `util/reap_pytest_orphans.bash`
- **stack**: `util/isolated_stack.bash`
- **launcher**: `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`

**Changed:** no file in either repository.

## Findings

### MAJOR 1 — The reaper rule ends on a ruling, not on protection; O13's "restart outside `/tmp`" leaves the trio unguarded; the guard every run reads is missing

**The claims**
- h1025:147: "Until the owner rules on the trio (O13) and the legs are stopped, run the reaper only with `--dry-run`".
- The ledger says the same at :14644-14645, and in the record at :14518. PR draft:19 has the same condition.
- Parent O13 (:503-506): "A restored file ages out again unless that directory is excluded from aging (an `x /tmp/juniper-e2e` line …) or the trio is restarted outside `/tmp`, and it protects only a reaper run whose run directory resolves to `/tmp/juniper-e2e` … Until then run the reaper only with `--dry-run`, and nothing that reaps".

**The evidence**
1. **Any ruling ends the rule, whatever it rules.**
   - Suppose the owner answers O13 with "keep the trio; restore its pid files". The body's condition is then met once the legs stop.
   - Yet h1025's own next sentence (:149-151) and reaper `:89` and `:95-103` show that such a file protects only runs whose run directory resolves to `/tmp/juniper-e2e`, and only for about ten days.
   - h1025's heading (:145), "Nothing may reap while the trio or a leg is up", states the right condition. The body contradicts it.
2. **The parent drops the legs.** O13's "Until then" ends on the owner's answer alone. h1025, the ledger and the PR draft all add "and the legs are stopped".
3. **A restart outside `/tmp` protects nothing from a default reaper run.**
   - The stack and the reaper share `JUNIPER_E2E_RUN_DIR` (stack `:115`, reaper `:89`).
   - A trio restarted with that variable pointing outside `/tmp` writes its pid files there (stack `:380`, `:412`, `:522`).
   - The reaper scans only `EXP_RUN_ROOT` and `E2E_RUN_DIR` (`:95`), so a run with the variable unset never sees them.
   - The cascor's command line names no run root. Probe p03 printed `candidate_161=True p2_tmp_e2e=False p2_exp_root=False`, and its parent is 13362, which is `systemd --user`.
4. **The missing option is the experiment root.**
   - The reaper also scans `EXP_RUN_ROOT="${JUNIPER_EXP_RUN_ROOT:-${HOME:-}/.local/state/juniper-experiments}"` (`:88`), to depth 3 (`:103`), whatever `TMPDIR` is. `/tmp`'s aging line, `Q /tmp 1777 root root 10d`, never reaches it.
   - The repository already guards long-lived processes this way: `util/soak_run_probe.py:329-342` writes `…/juniper-experiments/soak-probes/soak-probe-<pid>.pid`, and `util/systemd/juniper-soak-probe.service:58-61` sets the root for that reason.
   - The root exists and holds 17 pid files. `util/experiments/list_runs.py --prune` removes only run directories with the launcher's naming convention.
   - A guard file there needs no root access, no restart and no stop, and it is the only remedy that survives both hazards: aging and `TMPDIR`.
5. **None of O13's remedies refills the data venv.** An `x` line stops further aging and a guard covers pid files. Only restarting the data service restores its dependencies.
6. **The `x` line itself is correct.** Per `tmpfiles.d(5)`, `x` excludes the path and its contents from age-based cleaning.

**The fix**
- **Parent O13:** replace the text from "A restored file ages out again…" through "…and nothing that reaps" with:
  > "A pid file restored to `/tmp/juniper-e2e` ages out again unless that directory is excluded from aging (an `x /tmp/juniper-e2e` line in `/etc/tmpfiles.d/`), and protects only a reaper run whose run directory resolves there (`util/reap_pytest_orphans.bash:89`). A guard pid file under the experiment root (`~/.local/state/juniper-experiments/<dir>/`, `:88`), as `util/soak_run_probe.py` writes for its probes, never ages, and every reaper run reads it, with no root and no restart. A trio restarted outside `/tmp` is guarded only if its run directory is under that root: anywhere else its pid files are in neither directory the reaper scans. None of these refills the data venv; only restarting the data service does. Until the trio and the four legs are each stopped or so guarded, run the reaper only with `--dry-run`, and nothing that reaps"
- **h1025:147 and ledger:14644-14645:** replace "Until the owner rules on the trio (O13) and the legs are stopped" with:
  > "Until the trio's cascor and each leg is stopped or guarded by a pid file under the experiment root (`~/.local/state/juniper-experiments`, the reaper's `:88`), which every run scans whatever `TMPDIR` is and `/tmp` never ages (the cascor's guard is the owner's, O13)"
- **PR draft:19:** make the same substitution.

### MAJOR 2 — Item 29's canopy cleanup goes through juniper-ml's procedure, which pulls the canopy primary under the trio's canopy and fetches in canopy while five cited commits are unheld

**The claim**
- h1025:110 says "Item 29, on this host, per [procedure]". That covers the canopy verify worktrees (:112-114).
- Exceptions are stated for this worktree (:120-126) and for the branch (:117-119), but none for canopy.
- This instruction is inherited from the original item 29 (ledger:12135-12137), not added by round 6.

**The evidence**
- **What the procedure runs in canopy:**
  - Step 3: `git fetch origin` (:75);
  - Step 15: `git fetch --all && git checkout main && git pull --ff-only origin main` (:303);
  - Phase 7, headed "(always)", Step 16: `git checkout main` and `git pull --ff-only origin main` in the primary checkout (:308-322). For a canopy worktree, that is `/home/pcalnon/Development/python/Juniper/juniper-canopy`.
- **The trio's canopy runs from that checkout.** Pid 2858037 (`:8051`, started 2026-09-22 14:38) has its working directory at `…/juniper-canopy/src` (probe p03).
- **The pull would move the trio canopy's source.** The primary's `main` is at `c25ca20c` (canopy#739; `git -C … worktree list`), and GitHub's `main` is `da08414f`. The pull would bring in canopy#740 to #764 under the running canopy. The parent reserves this for the owner: O13 asks "who pulls primaries under the freeze" (:500-501), and so does C6 (:483-486).
- **A fetch or pull can start `git gc --auto`.**
  - Both run auto-maintenance, which starts a gc once the loose-object or pack thresholds are exceeded.
  - The parent's `gc` note (:317-321) says such a gc drops the entries of canopy's five reflog-only commits, which have no hold, and can then prune them.
  - O2 calls itself "urgent before any cleanup or `gc`" (:494-495).
  - Whether a fetch would start a gc today depends on canopy's object counts, which I could not read.
- **The chain is asymmetric.** It declines the protective canopy write (the holds) because "no canopy write is made without the owner's yes" (ledger:14493-14494), yet sends an agent to make these destructive ones.

**The fix:** append to h1025:114 and to the ledger's item 29 canopy bullet (:14635-14637):
> "Remove each with `git -C /home/pcalnon/Development/python/Juniper/juniper-canopy worktree remove <path>` alone, never through the procedure: its Step 3, sync and Phase 7 steps fetch and pull in canopy, and Phase 7 ('always') fast-forwards the canopy primary, which is the trio canopy's source (`:8051` runs from `juniper-canopy/src`) and O13's to pull; any fetch or pull can also start `git gc --auto` while canopy's five reflog-only commits have no hold (O2)."

### MINOR 1 — The tooling that kills the trio or the legs is still named incompletely

**The claims**
- h1025:147-149: "the service-smoke skill's teardown … and `util/ad-hoc/2026-08-10_ea_finish_cells.bash:52` both do".
- ledger:14645-14646 names only the service-smoke skill's teardown, although its record (:14517) names both tools.

**The evidence**
- **The ui-test-author skill also reaps.** `.claude/skills/ui-test-author/SKILL.md` says so in its description (:3, "Teardown (… SIGTERM→SIGKILL reap) always runs") and at :18, :78, :92-101 and :129. Its teardown is "Identical discipline to the `service-smoke` Skill … reuse … `util/reap_pytest_orphans.bash` (`--dry-run` first)". It boots canopy in `JuniperCanopy1` (:34), the same environment the legs run in.
- **Both skills fall back to killing every python.**
  - Their last resort is `util/kill_all_pythons.bash` (service-smoke :158-159; ui-test-author :100-101). Its line `:4` runs `sudo kill -9` on every python on the host.
  - That includes the trio's data service and canopy, which no reaper touches and no pid file protects.
  - `util/juniper_worker_kill.bash:4` runs `kill -KILL` on every process of the user that matches `juniper`.
- **Mitigation.** Both skills set `disable-model-invocation: true` (:8), so only the owner can start them. No unit or CI job runs any of these tools: CI runs only on `ubuntu-latest` and `macos-latest`, and the reaper's test stubs `/proc` and `kill` (`tests/test_reap_pytest_orphans.py:99-100`).

**The fix**
- **h1025:147-149:** replace the list with:
  > "run nothing that reaps or kills by pattern: the service-smoke and ui-test-author skills' teardowns (`.claude/skills/service-smoke/SKILL.md:155-159`, `.claude/skills/ui-test-author/SKILL.md:92-101`), their last resort `util/kill_all_pythons.bash`, `util/juniper_worker_kill.bash` and `util/ad-hoc/2026-08-10_ea_finish_cells.bash:52` all do."
- **ledger:14646:** carry the same list.

### MINOR 2 — The data-venv claim is true but wrongly limited, and item 35 never carries it

**The claims:** h1025:154-157 ("A dependency it has not yet imported cannot load … treat a data error on either as possibly this") and parent:502-503.

**The evidence**
- **The facts hold.**
  - `.venv-data` holds 0 files and 0 symlinks in 4 directories.
  - `bin/python`, `pyvenv.cfg` and `logs/juniper-data.log` are absent, and `/tmp/juniper-e2e` holds 0 pid files.
  - The directory's modification time is 2026-10-20 23:28, the same as `smoke-venv*/` and `broken-venv/`. That suggests that day's tmpfiles run emptied it (an inference).
- **The leg map holds** (probe p03, two environment variables only):
  - `:8052` and `:8053` read `http://127.0.0.1:8101`, with `DEMO_MODE=0`;
  - `:8058` and `:8059` read `http://127.0.0.1:9`, with `DEMO_MODE=1`.
- **The limit is wrong.**
  - The stack installs juniper-data editable from the primary checkout (stack `:86`, `DATA_DIR="${PROJECT_DIR}/juniper-data"`; `:368`, `pip install -q -e`).
  - So a `juniper_data` module it has not yet imported still loads, from that checkout as it is now, which has moved since the launch (parent C6).
  - The interpreter path it was started with, `.venv-data/bin/python`, is gone, so anything that re-runs it fails.
  - This is inferred from the stack's code; I did not inspect the process.
- **The guidance is in the wrong place.** It sits under item 29. Neither h1025's item 35 (:158-173) nor the ledger's item 35 (:14661-14693) mentions it, although item 35 chooses "the merge and its parent (the four 2026-10-10 legs)", and the ledger is the authoritative queue (parent:34-36).

**The fix**
- **h1025:154 and parent:503:** replace "a dependency it has not yet imported cannot load" with:
  > "a third-party module it has not yet imported cannot load, nor can anything that re-runs its interpreter (`bin/python` is gone); a `juniper_data` module it has not yet imported loads from the juniper-data checkout as it is now (installed editable from there, `util/isolated_stack.bash:86`, `:368`; moved since the launch, C6)"
- **h1025's item 35 "two commits" bullet and the ledger's item 35 "Environments" bullet:** add:
  > "The service-mode legs `:8052` and `:8053` read the trio's data service, whose venv has aged out (item 29): fix whether a drive needs juniper-data before its run, and if it does, check that a dataset request answers, or point the leg at a data service of its own."

### MINOR 3 — h1021's RENUMBERED note is now false, by the evidence round 6 itself recorded

**The claim:** h1021:11-13 (this branch's text): "keep its branch, the only ref holding Phase 15's freezes".

**The evidence**
- turing's reply says "added local refs on turing: provenance/canopy-e2e-phase12-freezes through provenance/canopy-e2e-phase15-freezes". That is record:53, and it matches the transcript exactly, received 2026-10-25T22:11:37Z (probe p04).
- A6 now says the same (parent:310-314).
- Round 6 declined the h1021 edit for that very reason (ledger:14539-14540), which leaves the note false where it lands.

**The fix:** replace the clause with:
> "keep its branch, which, with turing's local `provenance/canopy-e2e-phase15-freezes` (added 2026-10-25; the parent's § Context A6), holds Phase 15's freezes (`6f933d07`, `f65541a5`, `71417d33`)"

### MINOR 4 — The legs' restored pid files go into the directory the trio's own `--down` empties

**The claim:** h1025:130-138 and ledger:14639-14642 write each leg's pid back to `/tmp/juniper-e2e/canopy-<port>.pid`, then stop the leg by that file.

**The evidence**
- Stack `do_down()` (:593) stops the trio by port, then runs `rm -f "${RUN_DIR}"/*.pid` (:608). That deletes the legs' files too.
- O13 asks who may stop the trio. If it is stopped that way during item 35, the launcher's `down` again prints "no pid file … nothing to stop" while the leg keeps serving.

**The fix**
- Write the legs' files to `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-<port>.pid`.
- Stop each leg with `CANOPY_VERIFY_RUN_DIR=$HOME/.local/state/juniper-experiments/e2e-legs-2026-10-10 bash util/ad-hoc/2026-09-04_canopy_verify_instance.bash down <port>` (launcher :53, :133-155).
- This also removes the ten-day rewrite and the `TMPDIR` blind spot (MAJOR 1).

### MINOR 5 — A further round's gates depend on scripts that live only in tmpfs

**The claim**
- r6h:50-54 runs gates that count every touched table's cells and scan every path for emails and secrets. h1025:67-70 makes those steps live for later rounds.
- r6h:129-134 says the helpers (`rederive/table_cells.py`, `rederive/email_secret_scan.py` and `r5_archive.py`) are in a tmpfs scratchpad: "re-create the helpers" if they are lost.

**The evidence**
- None of the three is in the tree (`git ls-tree -r 9c285e55 -- util/`).
- juniper-ml's AGENTS.md § Script placement, marked mandatory, forbids `/tmp/` as the home of a script that analyzes repository content.

**The fix:** archive the three under `util/ad-hoc/` with the next pass, and name them in that round's record and in h1025's Remaining step 1.

### NITs

1. **R6A's NIT 3 is filed under "Not taken"** (ledger:14543-14545), but it asked only to be recorded, which is what round 6 did. Move it to "What round 6 changed".
2. **"a row of its cleanup table"** (h1025:246; PR draft:35). The parent has no cleanup table; the row is in "Dispositioned / closed items" (:597). Write "the f054 row of its Dispositioned / closed items table".
3. **The pass's docstring (:18) quotes `q /tmp 1777 root root 10d`.** `/usr/lib/tmpfiles.d/tmp.conf` reads `Q /tmp …`, as stack:356 and ledger:7700 also quote it.
4. **The new turing paragraph (parent:310-314) sits directly above "[VERIFIED 2026-10-03: canopy refs …]" (:316).** That tag now reads as if it verified a paragraph that says it is "not verified". Move the paragraph after the `gc` note.
5. **"turing's `docs/canopy-e2e-phase12` (#2263's head, …)"** (parent:312). #2263's head was the remote branch at `e6a463ac`, deleted after the merge (`gh api …/pulls/2263`). It held signed uploads, not the freezes. Write "(named like #2263's head, …)".
6. **Two send times disagree.** r6h:98 dates the second message to turing "~06:55Z"; record:16-17 says it was "sent 2026-10-26T06:41:08Z". Under the brief I did not print that transcript entry.
7. **h1025:69-70's "leaving out its one-time banner and Supersedes edits" is right only for r6h.** A later round that writes its own round handoff needs both a SUPERSEDED banner and a Supersedes entry. Say so.
8. **h1025:91 gives no recipient address.** It says only "the name `ListAgents` shows". The record and r6h:92 give `bridge:session_011j1znxy4Jepp12tWeSU5VT`; add it as the last known address. No `ListAgents` tool was available to this lane.

## Round 6, finding by finding (r6 archive)

**Lane 16P-R6A**
- **MAJOR 1:** taken in another form. Stopping the legs is sound. The trio's end condition is still incomplete (MAJOR 1 above).
- **MINORs 1 to 7:** taken. MINOR 6 was taken without the lane's list of four.
- **NITs 1, 2, 5 and 7:** taken. I re-derived each:
  - Phase 10's rebase entry is 2026-10-05T06:49:03-05:00, which gives 11-04;
  - Phase 11's is 2026-10-08T07:23:25-05:00, which gives 11-07;
  - the earliest entry is 2026-10-04T16:04:43-05:00, which gives 11-03;
  - the reachability tool's list has 33 quoted tokens and none of the three.
- **NIT 3:** recorded as asked, but misfiled (NIT 1 above).
- **NIT 4:** recorded rather than edited. Sound.
- **NIT 6:** left. The reason is true: pre-commit's global `exclude` holds `reports/.*`, and CI's markdown lint runs only through pre-commit. Run directly, markdownlint 0.42.0 does fail the draft (MD041, MD013 at 583, MD034), but no gate runs it there.

**Lane 16P-R6B**
- **MAJOR 1:** taken, but the list of tools is incomplete (MINOR 1) and the end condition and O13's options are wrong (MAJOR 1).
- **MAJOR 2:** taken with a narrower claim, and the narrowing is correct (probe p03). Its limitation is incomplete (MINOR 2).
- **MINORs 1, 2, 4, 5 and 6:** taken. The five full canopy ids resolve to commits.
- **MINOR 3:** taken in another form. The reply is archived verbatim and the PR-open message asks turing to keep the refs, but h1021 was left false (MINOR 3).
- **MINOR 7:** taken in another form (NIT 7).
- **NIT 1:** taken in the ledger; r4h was left, which is fine since it is superseded.
- **NITs 2, 3 (taken in a stronger form), 4, 5, 6 and 8:** taken.
- **NIT 7:** taken in R6A's NIT 2 form.
- **NIT 9:** left with a sound reason.

**Errors introduced by the corrections:** the O13 option and the end condition (MAJOR 1), h1021 (MINOR 3), and NITs 1 to 4.

## What I checked and found correct

- **The turing record.** Both messages equal the transcript strings exactly: the Linux host's at 22:08:44.312Z, sent by SendMessage with `to` equal to the recorded address, and turing's reply at 22:11:37Z. The A6 paragraph and round 5's corrected record say what the reply says. No email-shaped token appears in the record, h1025, r6h or the r6 archive.
- **The process table.** All seven listeners are up with the recorded pids. The cascor and the four legs are reaper candidates under `systemd --user`, with no protection key. The trio's data service and canopy are not candidates.
- **The cited lines all hold:** reaper `:88-89`, `:95-103`, `:161`; stack `:115-116`, `:355-368`, `:380`, `:412`, `:522`; launcher `:78`, `:97`, `:113`; service-smoke `:155-158`; ea_finish_cells `:52`. `/etc/tmpfiles.d/` holds only `screen-cleanup.conf`.
- **A9 and the holders.**
  - A9 now holds every canopy holder worktree that A6 names. The "eligible" control worktree's HEAD reflog is one entry, at `3a6dea95`.
  - The reflog of `docs/canopy-e2e-phase12` is 14 linear entries, all reachable from `1c38266a`. This worktree's HEAD reflog holds only that branch's, this branch's and main's commits.
  - `worktree-agile-napping-popcorn` holds no local-only commit.
  - No instruction deletes a held ref, or rebases or resets a cited branch. The push tool only reads locally; `safe_merge.py` and `update-branch` act server-side.
  - Canopy has no `gc.*` or `maintenance.*` configuration, and no `refs/heads/provenance` ref blocks the hold names.
- **The landing commands match their tools and the API.** That covers `git/refs` POST, the push tool's `--base`/`--subject` (`:83-110`), `gh pr create`, `update-branch` with `expected_head_sha`, `wait_for_checks --pr`, `safe_merge --pr --execute` (defaults juniper-ml, squash), and the GraphQL fields. The messages match h1021, A2 and the reply.
- **The landing lists.**
  - The diff is 577 paths, 569 added and 8 modified, all covered by h1025's "Changed by this session" and the PR draft.
  - The counts re-derive:
    - `util/ad-hoc/`: 13 instruments and run wrappers, 10 passes, 182 probes, 4 review tools, 4 repairs, 6 round passes, and 238 archived probes (55, 51, 40, 46, 21 and 25);
    - `reports/`: 25 + 19 briefs plus 2 PR drafts, 16 report archives, 38 evidence files, and 7 files in `phase16-port/`.
  - The parent's 18 hunks match its list.
  - The frozen triage prints 86/64/1/2/19, with 5 open P1 and 14 open P2.
- **Main since `f694a450`.**
  - Main is at `278c6139` (09:40Z), 29 commits and 120 paths ahead, with no path shared and no cited line moved.
  - The recorded snapshots re-derive: 11/67, 14/75 and 25/111.
  - Main's `.gitleaks.toml`, run with gitleaks 8.24.3 over the 577 files, finds 0. A fabricated control finds 2, so the scan is not vacuous.
  - CI's exact doc-link step passes on the freeze (1,642 files).
  - canopy#764 (`da08414f`) changed only gitleaks files, CI, CHANGELOG (+49 lines) and one test.

## Housekeeping

- **Scripts I wrote**, all in `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad/lane16PR7B/`:
  - `p01_changed_paths.py`, `p02_main_overlap.py`, `p03_proc_view.py`, `p04_turing_record_check.py`;
  - `p05_doclinks_run.py`, `p06_stage_branch_files.py`, `p07_gitleaks_control.py`.
- **Leave out of any archive** (each under `…/lane16PR7B/`):
  - `out/`: git, gh and ss outputs, plus copies of `.py` and `.bash` tools (`e2e_finding_triage.py`, `pass_r6.py`, `push_tool.py`, `reachability_tool.py`, `safe_merge.py`, `wait_for_checks.py`, `reaper.bash`, `isolated_stack.bash`, `launcher.bash`, `chop_all.bash`);
  - `mdlint/`: copies of the drafts;
  - `gl/`: main's gitleaks configuration and `ci.yml`, and redacted reports.
- **Already deleted:**
  - `ext/`: the `git archive` extractions of `9c285e55` and `f694a450`;
  - `gl/stage/`: copies of the 577 files;
  - `gl/control/`: a deliberate control holding a fabricated token.
- **Read beyond the listed sources, read-only:**
  - `git archive`, `git grep`, `git ls-tree`, `git branch -v` and `git worktree list` in juniper-ml;
  - `/proc/<pid>/exe`, as a "deleted" boolean only;
  - `/usr/lib/tmpfiles.d/tmp.conf`, the `/etc/tmpfiles.d` listing and `systemctl list-timers`;
  - the pre-commit cache's markdownlint 0.42.0 and gitleaks 8.24.3 binaries, and its `db.db` read-only;
  - whether the experiment root exists, and a count of its pid files;
  - `df`;
  - `gh api` GETs on juniper-ml and canopy.
- **Could not check:**
  - turing's refs and worktrees;
  - the transcript's other entries, including r6h's "~06:55Z";
  - canopy's object counts, so whether a fetch would start a gc today;
  - which modules the data service holds, and whether any request fails;
  - the juniper-data checkout;
  - whether the landing session will have `ListAgents`;
  - the `MEMORY.md` timing: at this lane's start its line still read "5 rounds done, round 6 next".
- **Refused by the shell guard:** one `python3` call with a variable path (`$S`), re-run with literal paths.

---
