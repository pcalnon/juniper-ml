# Changelog

All notable changes to the `juniper-doc-tools` package are documented in this
file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] - 2026-12-29

### Changed

- **An anchor into another markdown file is checked.** A link such as `other.md#some-heading` was checked for the
  file only, so an anchor that named no heading passed. A census of the nine Juniper repositories on 2026-11-29
  (juniper-ml's `util/ad-hoc/2026-11-29_flood4_s19_cross_file_anchor_census.py`) found 1,061 such links (it
  printed 1,146: it read each AGENTS.md twice, once through its CLAUDE.md symlink), 4 of them broken;
  juniper-ml#2709, juniper-canopy#849 and juniper-data-client#276 fixed them. The target's headings
  come from the function that checks same-file anchors, read once per target file per run. A sibling
  repository's file is checked under `--cross-repo check` only. An anchor into a file that is not markdown (a
  GitHub line anchor such as `script.py#L10`), into a directory or into an ecosystem-root file is not checked.
  A link that passed 0.1.2 can therefore fail this version: a repository whose docs carry a broken cross-file
  anchor fails its doc-links lane once that lane runs it. juniper-ml's Cursor flood-4 ruling 51 (2026-11-30;
  section 8 of juniper-ml's `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`).
  - **Tests**: `tests/test_cross_file_anchors.py` (21 cases). Against 0.1.2's checker 10 of them fail; the
    other 11 pin what does not change (a present heading, non-markdown targets and directories, a missing
    file, same-file anchors, the verbose OK line, the `skip` and `warn` modes, which read no sibling, and an
    ecosystem-root target).
- **A fragment is checked against the ids GitHub gives the rendered file.** The checker kept its own heading
  rules, and they differed from GitHub's: it folded accents (`## Café` was `#cafe`, GitHub's id is `#café`),
  trimmed a hyphen at either end (`## 🚀 Launch` was `#launch`, GitHub's is `#-launch`), gave a repeated heading
  no `-1`, counted a heading inside fenced code, and knew no `<a id>` or `<a name>` target. The Overtoad's rulings
  S22-Q3 (2026-12-10) and S22-Q6 (2026-12-11, "Follow GitHub") in juniper-ml's Cursor flood-4 arc replace them with
  GitHub's: a repeated id gets `-1`, `-2` (github-slugger's numbering); an HTML `id` or `name` is a target; a
  heading inside fenced code, an HTML comment or block, or YAML front matter adds no id; a heading may be indented
  up to three spaces, sit in a `>` block quote, or be underlined with `=` or `-` (in a markdown file); the marker
  needs a space or a tab after it, so a non-breaking space no longer makes a heading; the id is the heading's
  rendered text (markup removed), lowercased with its accents kept, with every whitespace character but the space
  deleted and no hyphen trimmed, but the zero-width non-joiner and joiner kept (GitHub keeps them, github-slugger does
  not). A fence closes as GitHub's does: a `>` line inside a fence opened outside a quote is code, a closing fence is
  indented at most three spaces, and a backtick fence's first line holds no other backtick. An HTML comment ends as
  GitHub ends it: a comment block on a line holding `-->`, looked for from the start of its first line, and a comment
  in a line at its first `-->` or `--!>`, or where `<!-->` or `<!--->` stands. A line ends only at a line
  feed or a carriage return, a link label is at most 1000 bytes (cmark-gfm), and a parenthesized title holds no
  unescaped `(`. The scan's work grows linearly with a line: the code review of this change found lines on which it
  was quadratic (a 40 KB line took 17.6 s). A percent-encoded fragment is decoded, a `<...>` destination is the path
  inside the brackets, and a `"title"` after a destination is not part of it. The new ids equal the ones GitHub renders
  for 528 markdown files of the ten Juniper repositories and for juniper-ml's `docs/REFERENCE.md` as of 2026-10-18
  (457 headings); a count over every repository's `main` on 2026-12-11 found no link that breaks and none that
  newly passes. Where it still differs from GitHub is listed in juniper-ml's `docs/REFERENCE.md` (Heading anchors).
  - **Tests**: `tests/test_github_heading_ids.py` (new, 85 cases, each named for one of GitHub's rules and checked
    against GitHub's rendering, with juniper-ml#2805's letter test carried and juniper-ml#2810's three tests inverted);
    `tests/test_heading_scan_work_bounds.py` (new, 17 cases: the scan's work at four times a line's length is at
    most five times the work, counted in executed lines, or a line long enough that quadratic work runs for
    minutes); `tests/test_heading_anchor_fold.py` (juniper-ml#2801's two pins inverted: `#café` and `#--warning--`);
    `tests/test_link_destination_isspace.py` (the quoted-title pin inverted); `tests/test_destination_pattern_bounds.py`
    (three of juniper-ml#2815's five tests, and a pin of the link scan's line split: `str.splitlines` ends a line at
    a vertical tab, a form feed or U+2028, where GitHub keeps them in a link's destination, a difference
    juniper-ml's `docs/REFERENCE.md` lists).

### Fixed

- **The sdist carries the test suite's fixtures.** setuptools puts `tests/test*.py` in an sdist by default and nothing
  else from `tests/`, and the package had no `MANIFEST.in`. 0.1.2's sdist therefore shipped its test modules without
  `tests/conftest.py` (the `make_repo` fixture) and `tests/__init__.py`, and every test that builds a repository
  errored with `fixture 'make_repo' not found` when run from it (178 of 211 for an sdist built from `main` on
  2026-12-29). `MANIFEST.in` now includes every Python file under `tests/`, and the package's CI build job fails when
  the sdist lacks a tracked file under `tests/`. This fix does not change the wheel.

## [0.1.2] - 2026-08-30

### Fixed

- `ECOSYSTEM_REPOS` was missing **`juniper-recurrence`** and **`juniper-slacker`**,
  two repos added to the polyrepo after the set was written. Drift here is silent
  and misattributed: a repo absent from the set is never classified as a cross-repo
  link, so `../juniper-recurrence/notes/x.md` is resolved as an ordinary intra-repo
  path, fails, and is reported as a **broken link** — blaming the link rather than
  the stale roster. Nothing tested the set; juniper-ml's
  `tests/test_doc_tools_drift.py` now pins it against
  `util/release_train/registry.yaml` (the same authority the claude.yml fan-out
  uses), so the next repo added to the ecosystem cannot drift in silence.

### Changed

- CI now enforces a **blocking per-file coverage gate** via
  `juniper-coverage-gap-map --enforce` (from `juniper-ci-tools>=0.6.0`):
  every source file must reach >=90% statement coverage and the package's
  pooled (statement-weighted) coverage must reach >=95%. Expanded the test
  suite with targeted tests for `check_doc_links.py` (file-argument and
  out-of-tree scan paths, `data:`/`//` links, the cross-repo symlink-escape
  boundary check, verbose OK/SKIP tracing) and `cli.py` (the `--cross-repo
  check` discovery branches) plus an in-process `runpy` smoke test for the
  `__main__` entry shim, lifting measured coverage from 87.33% to 99.33%
  pooled. Per-file coverage rollout C-3 (juniper-ml
  notes/JUNIPER_2026-06-30_JUNIPER-ECOSYSTEM_PER-FILE-COVERAGE-ROLLOUT-SCOPING.md).
  No runtime or behavioral change.

## [0.1.1] - 2026-05-19

### Fixed

- CLI summary line "FOUND N broken link(s) in M file(s)" -- the M count
  now matches the inline-script behavior it replaced. The 0.1.0 CLI
  estimated M by string-deduping error prefixes, which double-counted
  any markdown file that had *both* a broken-anchor error (prefixed
  with the absolute ``Path``) and a broken-link error (prefixed with
  the path relative to ``repo_root``). The count is now tracked at
  iteration time in :func:`validate_directory` and exposed on
  :class:`ValidationResult` as the new ``files_with_errors`` attribute.
- Programmatic consumers gain access to the file count via
  ``ValidationResult.files_with_errors`` (additive; existing fields
  unchanged).

No behavioral change beyond the summary line: the per-error output and
the exit code are unchanged.

## [0.1.0] - 2026-05-18

### Added

- **First public release.** Packages the Juniper documentation link
  validator (previously a per-repo `scripts/check_doc_links.py` script) as
  a single PyPI distribution with a stable CLI surface and a small Python
  library API.
- `juniper-check-doc-links` console script (plan §8.2).
- `python -m juniper_doc_tools` module-form invocation (plan §8.3).
- `--strict-repo-boundary` flag for opt-out of ecosystem-root link
  classification (plan §3.4.1 / §8.4). Default is off; ecosystem-root
  links like `../../CLAUDE.md` are subject to the `--cross-repo` policy.
- `--repo-root` flag for explicit repository-root resolution (helpful in
  CI matrix runners that may not run from the repo root).
- `--version` flag for printing the package version.
- Public library API: `ValidationResult` dataclass, `validate_directory`,
  `validate_file`, `discover_ecosystem_root`.
- Constants and regex helpers extracted into a separate
  `juniper_doc_tools._ecosystem` module (`ECOSYSTEM_REPOS`,
  `ECOSYSTEM_ROOT_ITEMS`, `CROSS_REPO_PATTERN`, `ECOSYSTEM_ROOT_PATTERN`,
  `CROSS_REPO_MODES`, `MAX_TRAVERSAL_DEPTH`) so future ecosystem-wide
  tools can reuse them.

### Behavior parity with `juniper-ml/util/check_doc_links.py` v0.7.0

This first release is **functionally equivalent** to the v0.7.0 standalone
script that shipped on 2026-05-18 to fix the immediate CI failure. The
only intentional behavior addition is the `--strict-repo-boundary` flag;
default-on ecosystem-root classification is unchanged.

### Notes

- Pure stdlib; no runtime dependencies.
- Tests use pytest (plan §8.1) for parity with the rest of the Juniper
  ecosystem.
