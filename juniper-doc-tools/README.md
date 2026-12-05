# juniper-doc-tools

[![PyPI](https://img.shields.io/pypi/v/juniper-doc-tools)](https://pypi.org/project/juniper-doc-tools/)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

**A zero-dependency markdown link validator (CLI + library) for documentation CI.**

`juniper-doc-tools` checks that the links in your markdown actually resolve — relative file links,
same-file heading anchors, heading anchors in other markdown files, cross-repo links into sibling
repositories, and links into a parent
ecosystem directory. It ships the `juniper-check-doc-links` console script (also
`python -m juniper_doc_tools`) and a `juniper_doc_tools` library API. It is **pure stdlib — no runtime
dependencies** — so it installs into the slimmest CI image, and it is the single replacement for the
`scripts/check_doc_links.py` copy that used to be duplicated across the Juniper repositories.

> **Part of the Juniper platform.** juniper-doc-tools is the shared documentation-link gate of
> [Juniper](https://github.com/pcalnon/juniper-ml) — a multi-package ML research platform. It's a
> standalone tool with no Juniper dependencies; you can point it at any repo's docs.

## Install

```bash
pip install juniper-doc-tools          # direct
pip install "juniper-ml[doc-tools]"    # via the meta-package
```

## Quick start

CLI — the pattern every Juniper repo's docs lane uses (`tmp/` is each repo's gitignored scratch directory; an
excluded name matches at any depth, so a nested `tmp/` is skipped too):

```bash
juniper-check-doc-links --exclude templates --exclude history --exclude legacy --exclude tmp --cross-repo skip
```

Library:

```python
from pathlib import Path
from juniper_doc_tools import validate_directory

result = validate_directory(Path("."), exclude_dirs={"templates", "history", "tmp"}, cross_repo_mode="skip")
if not result.ok:
    for error in result.errors:
        print(error)
    raise SystemExit(1)
print(f"All {result.scanned_files} files OK ({result.cross_repo_skipped} cross-repo links skipped)")
```

Exit code `0` if all links are valid, `1` on broken links or invalid arguments.

## What it validates

Across `.md` / `.markdown` / `.rst` / `.txt` files:

| Link class | Example | Check |
|---|---|---|
| Relative file links | `[text](path/to/file.md)` | target exists on disk |
| Same-file anchors | `[text](#some-heading)` | fragment equals an id from a [heading marker](#heading-markers) in the file |
| Cross-file anchors | `[text](other.md#some-heading)` | fragment equals an id from a [heading marker](#heading-markers) in the target markdown file (a sibling repository's under `--cross-repo check` only); an anchor into a file that is not markdown, such as a GitHub line anchor (`script.py#L10`), into a directory or into an ecosystem-root file is not checked |
| Cross-repo links | `../juniper-<repo>/path.md` | per the `--cross-repo {skip,warn,check}` policy |
| Ecosystem-root links | `../../notes/…` | per `--cross-repo` (unless `--strict-repo-boundary`) |

### Heading markers

A heading the checker can link is one to six `#` at the start of the line, then whitespace, then the text. The separator is Python's `\s`: a space, a tab, or a non-breaking space. The fragment has to equal the id exactly: `#Real-heading` does not match `real-heading`.

| Line | Id |
|---|---|
| `###### Real heading` | `real-heading` |
| `##`, a tab, then `Tabbed heading` | `tabbed-heading` |

These lines add no id:

- `####### Not a heading` (seven hashes are ordinary text)
- `##No space` (no whitespace after the marker)
- `  ## Indented` (the hashes are not at column 0)
- `##` or `## ` (no heading text)
- a setext heading (a title line, then `===` or `---`)

`## Heading ##` is `heading`. The closing hashes are heading text, and the id drops them. A heading line inside a code fence is still an id. A link written inside a fence is not checked.

Same-file links and links into another `.md` or `.markdown` file use this set. The error text and the bounds are in [Heading markers](../docs/REFERENCE.md#heading-markers).

External URLs (`http`, `https`, `mailto`) and embedded images are skipped.

## Status

**Live** on PyPI, published independently of the meta-package on `juniper-doc-tools-v*` tags. Adopted
by all eight Juniper repositories' documentation-link CI lanes (the per-repo
`scripts/check_doc_links.py` copies were deleted). The current version is shown by the badge above;
see [`CHANGELOG.md`](./CHANGELOG.md). Pin `juniper-doc-tools>=0.1.0,<0.2.0`.

## Design

Part of the [Juniper](https://github.com/pcalnon) ML research platform. The PyPI-migration plan
(four-wave structure + per-repo PR references):
[`JUNIPER_2026-05-18_JUNIPER-ML_DOC-TOOLS-PYPI-MIGRATION-PLAN.md`](../notes/JUNIPER_2026-05-18_JUNIPER-ML_DOC-TOOLS-PYPI-MIGRATION-PLAN.md).

## License

MIT — see [LICENSE](./LICENSE).
