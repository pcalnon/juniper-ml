# Phase 16's port records — the 2026-10-10 checks re-derived against `main` (2026-10-23)

Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` records the live checks that the
Linux host's P2 Lane A session ran on canopy#731's merge, `25c5c887`, on 2026-10-10
(`../pacer-merged-live/`). That session's text, a local Phase 12 reviewed through ten rounds, never landed. This
directory holds what Phase 16 used to re-derive that text's claims against canopy `main` at `afed03f0` (2026-10-23).

| file | what it is | made by |
|---|---|---|
| `port_source_2026-10-10_text.md` | The 2026-10-10 text the port started from. It is lines 1–631 (Summary to Instruments) and 1286–1453 (Matrix effect and counts, Still owed) of that session's Phase 12 section at its round-10 freeze `a0c731e2`, followed by the lines its passes added before Phase 12 (the headers and Status bullets of F-CANOPY-016, -019, -055, -058 and -068, and F-CANOPY-067's cadence note). | Extracted from `git show a0c731e2:notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the commit is local to the Linux host, on branch `provenance/canopy-e2e-phase12-local-2026-10-10`). |
| `canopy_diff_U0_25c5c887_afed03f0.txt` | canopy's zero-context diff from the merge to `main` at the port, over `src`, `docs` and `CHANGELOG.md`. | `git -C <canopy> diff -U0 25c5c887 afed03f0 -- src docs CHANGELOG.md` |
| `relocation_25c5c887_to_afed03f0.jsonl` | One line per canopy line reference in the port source: its old range, its status (MOVED, UNCHANGED, SKIPPED, NOFILE, or PORT for a bare service port) and its range at `afed03f0`. The tally is 41 MOVED, 60 UNCHANGED, 20 SKIPPED, 12 NOFILE and 15 PORT, and 0 TOUCHED. The first version wrote no row for a NOFILE reference (round 1, Lane 16P-A) and was re-run. | `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py --diff canopy_diff_U0_25c5c887_afed03f0.txt --text port_source_2026-10-10_text.md` |
| `census_totals_rerun.jsonl` | The five 2026-10-10 census transcripts' totals, re-read with the archived reader. They reproduce the 2026-10-10 figures. It was first run on 2026-10-23, and re-run for this file at 00:00 CDT on 2026-10-24 with the same output. Its last line, `TOTAL …`, is the reader's summary, not JSON. | from the repository root, `python3 util/ad-hoc/2026-10-10_pacer_census_totals.py` with the five files named in its rows, each as `reports/e2e-canopy-2026-09-02/pacer-merged-live/f058-census-….json` |

## Reading the relocation

- **Heuristic file attribution.** A bare `:N` reference inherits the last file named in its paragraph. That works
  for most of the text, but it is not a parser of the prose.
- **Known misattributions**, which Phase 16 did not move, and which its text cites correctly (round 1, Lanes 16P-A
  and 16P-C):
  - three MOVED rows attributed to `CHANGELOG.md` (`:474`, `:2500`, `:4747-4750`), and one SKIPPED row there
    (`:4761`), which are `dashboard_manager.py` at `4f69524b`;
  - four UNCHANGED rows attributed to `metrics_panel.py` (`:474`, `:2500`, `:4747-4750`, `:4761`), the same parent
    lines in F-CANOPY-073's paragraph;
  - two `dashboard_manager.py` rows (`:3527-3529`, `:3748-3750`) read at the 0.7.0 and 0.8.0 tags;
  - the manual's `:175` attributed to `dashboard_manager.py`, and its `:157-162` to `DEMO_MODE_QUICK_START.md`;
  - `canopy_constants.py:476-491`, F-CANOPY-067's Phase 10 citation, made before canopy#731;
  - one row whose `rev` reads `:966`, the qualifier pattern having read "called at `:966`" as a revision.
- **NOFILE rows** (12) are bare references whose paragraph names no file before them. By hand, seven are lines of the
  merge (`dashboard_manager.py:588` and `:2893-2900`, both unchanged in content at `afed03f0`, the second moved +2; the
  manual's `:175`, `:176`, `:321` twice and `:168`, unchanged), and five were read elsewhere (`:474`, `:2491` and
  `:4762` at `4f69524b`; the 0.8.1 manual's `:171-172` and `:276`).
- **PORT rows** (15) are the legs' and the trio's ports, not line references.
- **SKIPPED rows** were read at another revision (`4f69524b`, `v0.8.1`), or are the renderer's
  `dash_renderer.dev.js`, which is not canopy's.
- **A file the diff does not name** is unchanged between the two commits, so its references read UNCHANGED.
- **TOUCHED would mean** that a hunk of the diff overlapped the cited lines; no reference was.

## What Phase 16 read by hand

- **F-CANOPY-019's dialog**, at `afed03f0`: the seeding callback's States (`dashboard_manager.py:6420-6428`), the open
  handler (`:6599-6644`) and Confirm's re-stage guard (`:6864`). canopy#760's hunks sit between these lines.
- **canopy's manual**, at `afed03f0`: `:39`, `:155-176`, `:321` and `:1449`.
- **canopy's CHANGELOG**, at `afed03f0`: the `[0.9.0]` heading (`:90`), canopy#731's account of the model-switch path
  (`:314-316`), and the full-history expectation (`:332`).
- **`canopy_constants.py:500-506`**, at `afed03f0`.
- **The merge against `v0.9.0`** (`bd001153`): `src/` differs in two version strings, and `pyproject.toml` and
  `conf/requirements_ci.txt` differ in pins.
