#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_gtmp_figures.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p01: re-derive the G-TMP figures at 76d5f2c7, 0f552d03, 6a098df8 and 4dcd0cd7.

Reads #2360's checker (downloaded as .txt) with ast only, never executing it, to take PATTERN and PRAGMA, and
re-implements its literal_lines (:125-133) and in_scope (:120-122) verbatim. For each freeze, counts the literal lines
in the branch's in-scope files (``git diff --name-status f694a450 <freeze>``, saved to names_<f>.txt) read from a
``git archive`` of util/ad-hoc (tars/adhoc_<f>.tar), then splits the round passes' lines by the token that holds the
match: a string other than the module docstring, the module docstring, or a comment.

Usage (from the lane directory): python3 p01_gtmp_figures.py
"""

import ast
import io
import re
import sys
import tarfile
import tokenize
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKER = HERE / "dl2360" / "tmp_path_literal_check.py.96c54b9f.txt"
BASELINE = HERE / "dl2360" / "tmp_path_literal_baseline.json.96c54b9f.txt"
FREEZES = [("76d5f2c7", "76d5"), ("0f552d03", "0f55"), ("6a098df8", "6a09"), ("4dcd0cd7", "4dcd")]
PASS_RE = re.compile(r"^util/ad-hoc/(2026-10-10_phase12_ledger_round(\d+)_corrections\.py|2026-10-2\d_phase16_ledger_round(\d+)_corrections\.py)$")


def checker_constants():
    tree = ast.parse(CHECKER.read_text(encoding="utf-8"))
    consts = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name == "PATTERN":
                consts[name] = node.value.args[0].value
            elif name in ("PRAGMA", "SCOPE_DIRS", "SCOPE_SUFFIXES"):
                consts[name] = ast.literal_eval(node.value)
    return consts


C = checker_constants()
PATTERN = re.compile(C["PATTERN"])
PRAGMA = C["PRAGMA"]


def in_scope(rel):
    parts = rel.split("/")
    return len(parts) > 1 and parts[0] in C["SCOPE_DIRS"] and rel.endswith(C["SCOPE_SUFFIXES"])


def literal_lines(data):
    found = []
    for number, raw in enumerate(data.split(b"\n"), 1):
        if b"tmp" not in raw:
            continue
        text = raw.decode("utf-8", "replace")
        if PATTERN.search(text) and PRAGMA not in text:
            found.append((number, text.strip()))
    return found


def module_docstring_span(src):
    tree = ast.parse(src)
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(getattr(tree.body[0], "value", None), ast.Constant) and isinstance(tree.body[0].value.value, str):
        return (tree.body[0].lineno, tree.body[0].end_lineno)
    return None


def classify(src, lines):
    """For each literal line, the token class holding its first match: 'string', 'docstring' or 'comment'."""
    doc = module_docstring_span(src)
    toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    text_lines = src.split("\n")
    out = {}
    for number, _t in lines:
        m = PATTERN.search(text_lines[number - 1])
        col = m.start()
        hit = None
        for tok in toks:
            (sr, sc), (er, ec) = tok.start, tok.end
            if (sr, sc) <= (number, col) < (er, ec):
                hit = tok
                break
        if hit is None:
            out[number] = "none"
        elif hit.type == tokenize.COMMENT:
            out[number] = "comment"
        elif hit.type in (tokenize.STRING,) or tokenize.tok_name[hit.type].startswith("FSTRING"):
            if doc and doc[0] <= hit.start[0] and hit.end[0] <= doc[1]:
                out[number] = "docstring"
            else:
                out[number] = "string"
        else:
            out[number] = tokenize.tok_name[hit.type]
    return out


def main():
    import json

    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))["files"]
    for sha, short in FREEZES:
        rows = [ln.rstrip("\n").split("\t") for ln in (HERE / f"names_{short}.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
        paths = {r[-1]: r[0] for r in rows}
        scope = sorted(p for p in paths if in_scope(p))
        with tarfile.open(HERE / "tars" / f"adhoc_{short}.tar") as tf:
            blobs = {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile() and m.name in paths}
        missing = [p for p in scope if p not in blobs]
        per_file = {p: literal_lines(blobs[p]) for p in scope if p in blobs}
        per_file = {p: v for p, v in per_file.items() if v}
        total = sum(len(v) for v in per_file.values())
        passes = sorted(p for p in paths if PASS_RE.match(p))
        pass_hits = {p: per_file.get(p, []) for p in passes}
        holding = {p: v for p, v in pass_hits.items() if v}
        cls_tot = {}
        print(f"== {sha}: in-scope paths {len(scope)} (missing blobs {len(missing)}); literal lines {total} in {len(per_file)} files; round passes {len(passes)}, holding {len(holding)} with {sum(len(v) for v in holding.values())} lines")
        mod = [p for p in scope if paths[p].startswith("M")]
        print(f"   modified (not added) in-scope paths: {mod}; of them in #2360's baseline: {[p for p in mod if p in baseline]}")
        print(f"   branch files listed in #2360's baseline: {sorted(p for p in scope if p in baseline)}")
        for p in sorted(holding):
            src = blobs[p].decode("utf-8")
            cls = classify(src, holding[p])
            counts = {}
            for k in cls.values():
                counts[k] = counts.get(k, 0) + 1
                cls_tot[k] = cls_tot.get(k, 0) + 1
            extra = ""
            if "comment" in counts:
                extra = " comment lines " + str([n for n, k in cls.items() if k == "comment"])
            print(f"   {p.split('/')[-1]}: {len(holding[p])} {counts}{extra}")
        print(f"   split over the passes: {cls_tot}")
        nonpass = {p: len(v) for p, v in per_file.items() if p not in passes}
        print(f"   outside the passes: {sum(nonpass.values())} lines in {len(nonpass)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
