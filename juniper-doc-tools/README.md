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
| Same-file anchors | `[text](#some-heading)` | heading exists in the file |
| Cross-file anchors | `[text](other.md#some-heading)` | heading exists in the target markdown file (a sibling repository's under `--cross-repo check` only); an anchor into a file that is not markdown, such as a GitHub line anchor (`script.py#L10`), into a directory or into an ecosystem-root file is not checked |
| Cross-repo links | `../juniper-<repo>/path.md` | per the `--cross-repo {skip,warn,check}` policy |
| Ecosystem-root links | `../../notes/…` | per `--cross-repo` (unless `--strict-repo-boundary`) |

External URLs (`http`, `https`, `mailto`) and embedded images are skipped.

### Destination whitespace

Whitespace between the parentheses and the destination is not part of the path or the fragment. `validate_file` applies `str.strip()` before it splits on `#` and before it classifies a cross-repo link. The characters removed are those for which Python's `str.isspace()` is true. A space, a tab, and a non-breaking space (`U+00A0`) are among them. A carriage return, line feed, vertical tab, or form feed inside the parentheses is a line break: the file is split into lines first, the pattern does not match, and the checker reports nothing because it never read a link.

`[ok]( target.md#present-heading )` names `target.md` and the fragment `present-heading`. A tab before `../juniper-data/docs/api.md` is still a cross-repo link. With `--cross-repo skip`, that link is counted as skipped. In `check` mode with no ecosystem root, that link from a file at the repository root is `link resolves outside repository boundary`. From a file in `docs/` or in `juniper-doc-tools/`, one `../` stays inside the repository and the message is `file not found`.

A space in the middle of the path stays in the path. Angle brackets stay in the path. A quoted title stays on the fragment, so `target.md#present-heading "title"` is the fragment `present-heading "title"`. The pattern requires `](` with nothing between the brackets, so `[text] (file.md)` is not a link. After the strip, the fragment is compared as written: `#Present-heading` does not match the id `present-heading`.

A destination that is only whitespace becomes empty. With no fragment, the checker reports nothing for it. An external URL with surrounding whitespace is still skipped. The error text names the stripped destination. The bounds are in [Destination whitespace](../docs/REFERENCE.md#destination-whitespace).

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
