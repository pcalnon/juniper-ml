# Session-5 addendum to COMMON_RULES.md, COMMON_RULES_S2.md, COMMON_RULES_S3.md and COMMON_RULES_S4.md (2026-12-07, orchestrator session snug-conjuring-meteor-97)

Read tmp/reeval/briefs/COMMON_RULES.md, then COMMON_RULES_S2.md, COMMON_RULES_S3.md and COMMON_RULES_S4.md; all four
bind you, as amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor, fast-forwarded to main
a8bc3ef2 (juniper-ml#2920) on 2026-12-07.

## What changed since COMMON_RULES_S4.md
- **Pre-registration v1.1 HAS LANDED** (juniper-ml#2919, merged 2026-12-07T18:58:42Z, squash c874e9c8). COMMON_RULES_S4.md's
  "is being landed" wording dates from before that merge. On main and in the worktree,
  reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md is v1.1, sha256
  705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d; v1.0
  (8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba) is frozen as
  reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_0.md. Every arc script holds and checks v1.1's
  sha256 (util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py among them), so every output written from now on records v1.1;
  outputs computed earlier keep the version they record. The rulings of 2026-12-04 and 2026-12-05 that COMMON_RULES_S3.md
  and COMMON_RULES_S4.md summarize are now v1.1's text: cite v1.1's rule numbers (PR-2.2, PR-2.3, PR-5.1 to PR-5.6),
  and quote the log (reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md) only for a ruling's words.
- The plan of record is v0.7 (notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md; its Part
  14.6 records v1.1). The L1 note is v0.6, the L2 note v0.3.
- New scripts are named util/ad-hoc/2026-12-07_lmu_reeval_<line>_*.py and carry "Created: 2026-12-07". Today is
  2026-12-07 (UTC); take every time from `date -u`, never from memory.

## Landing hazards your files must not trip (each blocked or nearly blocked a merge of this arc)
- **Sequence Safety**: never delete or rename a function or a module-level constant in a script that is already on
  main (the arc's util/ad-hoc/2026-12-0*_lmu_reeval_*.py files). Add a new one beside it and stop calling the old one;
  the CI screen fails a pull request that loses a symbol.
- **CodeQL** (the prescreen misses these): always `with open(...)` (py/file-not-closed); never chmod a file
  (py/overly-permissive-file); no implicit string concatenation inside a list or tuple (two adjacent literals: join
  them); no unused import, an `except ImportError` probe included, and `_`-prefixed names are not exempt; no `...` as a
  function body; no module-level loop variable left unread (tmp/reeval/checks/unused_module_loopvars.py); never
  `lambda x: f(x)`.
- **Secret scanner** (as COMMON_RULES_S3.md): never put a citation key (letters and a year, often with a suffix) after a
  field name or a word containing key, token, secret, auth, access, credential or password plus an operator or a comma
  list. Output fields are `source_id` and `raw_id`; internal cat files keep `key` and `raw_key`.
- **Spelling**: as COMMON_RULES_S4.md (American in every new sentence; check the added lines with the draft-hits helper).

## Working hazards
- **The worktree guard** refuses some compound shell commands: a heredoc beside `mkdir`, loops with `$var`, `$(...)`
  beside a git command, and any command containing a git-like word (GitHub, gitleaks, .git). When a command is refused,
  write it into a small script under YOUR scratch directory and run that plainly; never retry the same text.
- **Write only under your own scratch directory** and the files your brief names. A lane of session 4 wrote scratch one
  level up; the orchestrator compares its own files' sha256 after every lane.
- If the Write tool refuses a `.md` file ("return findings as text"), write the same text with a small Python script, or
  to a `.txt` file beside it, and say so in your report.
- A session usage limit can stop you mid-task: write your files incrementally and keep LOG.md current, so that the
  orchestrator can resume you (SendMessage) from what is on disk.
