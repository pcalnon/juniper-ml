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
| Relative images | `![plot](images/plot.png)`, `![](images/plot.png)` | the image file exists; an empty alt text is still a link |
| Same-file anchors | `[text](#some-heading)` | the fragment names an id GitHub gives the file: a heading's, or an HTML `id` or `name` |
| Cross-file anchors | `[text](other.md#some-heading)` | the fragment names an id GitHub gives the target markdown file (a sibling repository's under `--cross-repo check` only); an anchor into a file that is not markdown is left alone, including a scanned `.rst` or `.txt` file, a GitHub line anchor (`script.py#L10`), a directory, or an ecosystem-root file |
| Cross-repo links | `../juniper-<repo>/path.md` | per the `--cross-repo {skip,warn,check}` policy |
| Ecosystem-root links | `../../notes/…` | per `--cross-repo` (unless `--strict-repo-boundary`) |

External URLs (`http`, `https`, `mailto`, `ftp`), `data:` URIs and protocol-relative `//` links are skipped. So are an HTML `<img>`, a reference-style image, a reStructuredText image directive, and a link or image inside a fence or inline code.

### Heading anchors

A fragment must name an id GitHub gives the rendered file, the way GitHub makes it. `_extract_headings` and `_heading_to_anchor` in [`check_doc_links.py`](juniper_doc_tools/check_doc_links.py) build the ids:

1. A heading is one to six `#` after at most three spaces, then a space, a tab or the end of the line, or a paragraph underlined with `=` or `-` in a markdown file, or either one inside a `>` block quote. A line ends at a line feed or a carriage return only. A heading inside fenced code, an HTML comment or an HTML block, and YAML front matter, add no id.
   An HTML comment block ends on a line holding `-->`, and a `--!>` line does not end it. In a line, a comment ends at its first `-->` or `--!>`, or where `<!-->` or `<!--->` stands, and what follows a `--!>` is HTML again.
   A fence closes on a run of its character at least as long, indented at most three spaces; a `>` line inside a fence opened outside a quote is code; and a line that starts with three backticks and holds another backtick is no fence.
2. The id is the heading's rendered text: markup removed (emphasis, a code span's backticks, a link's destination, an image, an HTML tag or comment, a closing `#` run), then lowercased. Letters keep their accents. Punctuation other than `-` and `_`, symbols such as emoji, and every whitespace character but the ASCII space are deleted, but the zero-width non-joiner and joiner (U+200C, U+200D) stay. Each space becomes one hyphen, and a hyphen at either end stays.
3. A repeated id gets `-1`, `-2`, and so on, in document order.
4. An HTML `id` or `name` (`<a id="x"></a>`, `<a name="x"></a>`) is reached by `#x`.

| Heading text | Id | Reported missing |
|---|---|---|
| `Café` | `café` | `#cafe`, `#Café` |
| `- Warning -` | `--warning--` | `#warning`, `#-warning`, `#warning-` |
| `🚀 Launch` | `-launch` | `#launch` |
| `Design & the model` | `design--the-model` | `#design-the-model` |
| `` `predict_merge.py` operator contract `` | `predict_mergepy-operator-contract` | `#predict_merge.py-operator-contract` |
| `Left`, a tab, `right` | `leftright` | `#left-right` |
| `Dup`, then `Dup` again | `dup`, then `dup-1` | `#dup-2` |

The fragment is compared as written, and percent-decoded as a browser does it, so `#caf%C3%A9` names the id `café`. A link's destination is stripped of whitespace at either end, a `<...>` destination is the path inside the brackets, and a `"title"` after the destination is not part of it.

The rules, the places the checker still differs from GitHub, and the error text are in [Heading anchors](../docs/REFERENCE.md#heading-anchors).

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
