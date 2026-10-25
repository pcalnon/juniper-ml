#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5/g5_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): re (from `import re`); renamed: home -> _home.
"""Check the G5 rewrite's second version on every archived 2026-10-10 probe at the freeze.

Usage: g5_check.py <rewrite.py> <adhoc_5b6f> <adhoc_3050> <adhoc_a0c7> <adhoc_486e>

For each util/ad-hoc/2026-10-10_phase12_r[0-9]*_*.py at the freeze:
  - holds the marker?  holds the needle?
For each holding the marker:
  1. reverse(freeze blob) == 3050eaec blob, byte for byte; and 3050eaec blob == a0c731e2 blob;
  2. a line diff of 3050eaec -> freeze: only the marker, the added import and rewritten assignments may change, and
     each rewritten assignment must be the rewrite's exact form of its original line;
  3. each rewritten value equals its original on this host (str: ==, a trailing / included; Path: == and str ==);
  4. the marker sits above the 2026-10-10 header block, after a shebang when there is one;
  5. the header reads "unmodified" or "modified 2026-10-10 only for CodeQL";
  6. against 486e05ba: what changed between rounds (expected: the marker, and the two trailing-slash constants).
"""
import ast
import difflib
import glob
import importlib.util
import os
import pathlib
import sys
from collections import Counter

rw_path, d5, d30, da0, d48 = sys.argv[1:6]
spec = importlib.util.spec_from_file_location("rw", rw_path)
rw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rw)

files = sorted(glob.glob(os.path.join(d5, "2026-10-10_phase12_r[0-9]*_*.py")))
print("probes matching r[0-9]* at the freeze:", len(files))
marker_files = []
needle_no_marker = []
for f in files:
    t = pathlib.Path(f).read_text(encoding="utf-8")
    if rw.MARKER in t:
        marker_files.append(f)
    elif rw.NEEDLE in t:
        needle_no_marker.append(f)
print("holding the marker:", len(marker_files))
print("holding the needle without the marker:", needle_no_marker)

_home = pathlib.Path.home()


def eval_rhs(line, ns):
    tree = ast.parse(line.strip())
    node = tree.body[0]
    assert isinstance(node, ast.Assign), line
    return eval(compile(ast.Expression(node.value), "<rhs>", "eval"), ns)  # noqa: S307 - our own probe lines


stats = Counter()
headers = Counter()
problems = []
assign_count = 0
for f in marker_files:
    name = os.path.basename(f)
    new = pathlib.Path(f).read_text(encoding="utf-8")
    old = pathlib.Path(d30, name).read_text(encoding="utf-8")
    a0 = pathlib.Path(da0, name)
    a0t = a0.read_text(encoding="utf-8") if a0.exists() else None
    r = rw.reverse(new)
    if r != old:
        problems.append((name, "reverse != 3050eaec"))
    else:
        stats["reverse==3050"] += 1
    if a0t is None:
        problems.append((name, "absent at a0c731e2"))
    elif a0t != old:
        problems.append((name, "3050eaec != a0c731e2"))
    else:
        stats["3050==a0c7"] += 1
    # line diff
    ol = old.splitlines(keepends=True)
    nl = new.splitlines(keepends=True)
    sm = difflib.SequenceMatcher(a=ol, b=nl, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        if tag == "insert":
            for ln in nl[j1:j2]:
                if ln == rw.MARKER:
                    stats["marker inserted"] += 1
                elif ln == rw.ADDED:
                    stats["import inserted"] += 1
                else:
                    problems.append((name, "unexpected inserted line", ln[:100]))
            continue
        if tag == "replace":
            new_side = []
            for ln in nl[j1:j2]:
                if ln == rw.MARKER:
                    stats["marker inserted"] += 1
                elif ln == rw.ADDED:
                    stats["import inserted"] += 1
                else:
                    new_side.append(ln)
            if len(new_side) != (i2 - i1):
                problems.append((name, "unpairable replace", ol[i1:i2][:2], nl[j1:j2][:3]))
                continue
            for o, n in zip(ol[i1:i2], new_side):
                ob, nb = o.rstrip("\n"), n.rstrip("\n")
                m = rw.STR_FORM.match(ob)
                kind = None
                if m:
                    want = f'{m["lead"]}str(Path.home()) + "/{m["rest"]}"{m["tail"]}'
                    kind = "str"
                else:
                    m = rw.PATH_FORM.match(ob)
                    if m:
                        want = f'{m["lead"]}Path.home() / "{m["rest"]}"{m["tail"]}'
                        kind = "path"
                if kind is None or nb != want:
                    problems.append((name, "unexpected replaced line", ob[:90], nb[:90]))
                    continue
                assign_count += 1
                stats["assign-" + kind] += 1
                ns = {"Path": pathlib.Path, "str": str}
                vo = eval_rhs(ob, ns)
                vn = eval_rhs(nb, ns)
                if kind == "str":
                    ok = isinstance(vo, str) and isinstance(vn, str) and vo == vn
                    if m["rest"].endswith("/"):
                        stats["trailing-slash str kept"] += int(vn.endswith("/"))
                else:
                    ok = vo == vn and str(vo) == str(vn)
                if not ok:
                    problems.append((name, "VALUE DIFFERS", ob[:80], repr(vo)[:60], repr(vn)[:60]))
                else:
                    stats["value equal"] += 1
            continue
        problems.append((name, "unexpected opcode", tag, ol[i1:i2][:2], nl[j1:j2][:2]))
    # marker position and header
    lines = new.splitlines()
    mi = lines.index(rw.MARKER.rstrip("\n"))
    first = lines[0]
    if first.startswith("#!"):
        if mi != 1:
            problems.append((name, "marker not right after the shebang", mi))
        else:
            stats["marker after shebang"] += 1
    else:
        if mi != 0:
            problems.append((name, "marker not first line", mi))
        else:
            stats["marker first line (no shebang)"] += 1
    hdr_idx = next((k for k, ln in enumerate(lines) if ln.startswith("# ARCHIVED VERBATIM, 2026-10-10")), None)
    if hdr_idx is None or not (mi < hdr_idx):
        problems.append((name, "marker not above the 2026-10-10 header", mi, hdr_idx))
    else:
        stats["marker above header"] += 1
    head = "\n".join(lines[:16])
    if "the lane's file, unmodified" in head:
        headers["unmodified"] += 1
    elif "modified 2026-10-10 only for CodeQL" in head:
        headers["modified 2026-10-10 only for CodeQL"] += 1
    else:
        headers["other"] += 1
        problems.append((name, "header reads neither"))
    # against 486e05ba
    p48 = pathlib.Path(d48, name)
    if p48.exists():
        t48 = p48.read_text(encoding="utf-8")
        d = [x for x in difflib.unified_diff(t48.splitlines(), lines, lineterm="", n=0) if x.startswith(("+", "-")) and not x.startswith(("+++", "---"))]
        rest = [x for x in d if x != "+" + rw.MARKER.rstrip("\n")]
        if rest:
            stats["486e->5b6f other changes in file"] += 1
            print("486e05ba -> freeze, beyond the marker:", name, rest)

print("rewritten assignments:", assign_count)
print(dict(stats))
print("headers:", dict(headers))
print("PROBLEMS:", problems if problems else "none")
