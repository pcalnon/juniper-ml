# Lane 16P-C — records, consistency, conventions and hygiene (Phase 16, round 1)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16P_common_brief.md`,
which is the only working-tree file you may read. Your scratch directory is `…/scratchpad/lane16PC/`.

Your entry point is **the commit itself**: what it changes, what it lands, and whether the text is consistent with
itself, with its records and with the ledger's conventions.

1. **What lands unchanged.**
   - The freeze claims to land 289 files restored unchanged from the 2026-10-10 work. That is every path changed
     between `2a69b817` and `1c38266a`, except the ledger and
     `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-08_canopy-pacer-731-landed-phase12-owed.md`.
   - Show that each of the 289 has the same blob at `3050eaec` as at `1c38266a`.
   - Show that the four census instruments `main` also has (`util/ad-hoc/2026-10-04_f058_census_v2_live.py`,
     `…_shim.py`, `2026-10-05_f058_census_v2_release_trace.py`, `2026-10-05_f058_watchdog_alias_replay.py`) were
     unchanged on `main` between `2a69b817` and `f694a450`, so the freeze adds exactly the 2026-10-10 changes.
   - Show that nothing else in the freeze differs from `f694a450` except the ledger,
     `reports/e2e-canopy-2026-09-02/phase16-port/` and the relocator.
2. **The edits outside Phase 16 (E1–E8).**
   - Placement: Status bullets newest first, as each entry already orders them; E2 at the end of Phase 1 segment 10's
     account of F-CANOPY-019; E8 under Phase 12's heading.
   - The triage's parse: FIXED inside the last 170 characters of F-CANOPY-016's header; F-CANOPY-019 open P1; each of
     F-CANOPY-070 to -073 P2 and OPEN.
   - That no edit broke the surrounding markdown: lists, tables, blockquotes. A newline inside a table cell ends the
     table.
3. **Phase 16's internal consistency.**
   - Every figure that appears more than once in Phase 16, its Status bullets, the F-CANOPY-025 paragraph, the counts
     and the items must agree everywhere. Build the list and check it.
   - The id and item mapping table must agree with how the text uses each id and item.
   - The section names Phase 16 cross-references ("The cost", "Full-history refetches", "What this phase adds to
     Phase 12's record" and the rest) must exist.
4. **Conventions.**
   - The phase heading's form against Phases 12–15.
   - Every file path the text cites must exist at `3050eaec`, and every cited canopy commit must resolve in canopy.
   - Line length at most 512.
   - The ledger's habit of naming documents by filename.
   - Run `util/ad-hoc/e2e_finding_triage.py` on the frozen ledger.
5. **The phase16-port records.**
   - Re-create `canopy_diff_U0_25c5c887_afed03f0.txt` with the README's command, and compare it byte for byte.
   - Re-run the relocator and the census totals, and compare each with the archived output.
   - Check the README's claims, including its list of known misattributions: are there others?
6. **Hygiene.**
   - Scan all 296 changed paths for secrets, tokens and email addresses, printing file names and counts only, never
     the matches.
   - Run `util/ad-hoc/2026-10-05_codeql_python_prescreen.py` over every `.py` file the freeze adds or changes
     (expect 0).
   - Check that the restored 2026-10-10 handoffs are marked as superseded or historical where a reader could take
     them as current. Their own merge-approval and "Remaining" sections are not: note what is owed.
