#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10A (replay and re-derivation of round 9's pass, records, probes and docstring changes) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_gtmp_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R10A probe: re-count the G-TMP exposure of branch docs/canopy-e2e-phase16 with juniper-ml#2360's own
checker (util/tmp_path_literal_check.py at the PR head, downloaded read-only), at 76d5f2c7 and at 0f552d03.

The checker's `tracked()` runs `git ls-files` in its root; here the root is a `git archive` extraction of each
freeze's scope directories, so `tracked()` is replaced by the freeze's own `git ls-tree -r` listing (in-scope blobs).
Everything else (`in_scope`, `literal_lines`, `readable`, `scan`, `check`) is the checker's own code.

Also counts the literal lines that fall inside a round pass's SUBS strings (AST line ranges of the string constants
in the SUBS list)."""
import ast
import importlib.util
import io
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path

S = Path(__file__).resolve().parent
CHECKER = S / "dl_pr2360" / "tmp_path_literal_check_head.py"
BASELINE = S / "dl_pr2360" / "baseline_head.json"


def load_checker():
    spec = importlib.util.spec_from_file_location("tmp_path_literal_check", CHECKER)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["tmp_path_literal_check"] = mod
    spec.loader.exec_module(mod)
    return mod


def ls_tree(path):
    out = []
    for line in path.read_text().splitlines():
        meta, name = line.split("\t", 1)
        mode, typ, _sha = meta.split()
        if typ == "blob":
            out.append((mode, name))
    return out


def branch_files(path):
    out = []
    for line in path.read_text().splitlines():
        st, name = line.split("\t", 1)
        if st[0] in "AM":
            out.append(name)
    return out


def subs_ranges(src):
    tree = ast.parse(src)
    ranges = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SUBS" for t in node.targets):
            for sub in ast.walk(node.value):
                if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                    ranges.append((sub.lineno, sub.end_lineno))
                elif isinstance(sub, ast.JoinedStr):
                    ranges.append((sub.lineno, sub.end_lineno))
    return ranges


def main():
    ck = load_checker()
    baseline = json.loads(BASELINE.read_text())["files"]
    for tag, tree, lst, br in (
        ("76d5f2c7", S / "tree76", S / "lstree76.txt", S / "branch76_ns.txt"),
        ("0f552d03", S / "tree0f", S / "lstree0f.txt", S / "branch0f_ns.txt"),
    ):
        blobs = ls_tree(lst)
        in_scope_all = sorted(n for _m, n in blobs if ck.in_scope(n))
        symlinks = sorted(n for m, n in blobs if m == "120000" and ck.in_scope(n))
        rels = ck.readable(tree, in_scope_all)
        found = ck.scan(tree, rels)
        bfiles = [n for n in branch_files(br) if ck.in_scope(n)]
        bfound = {n: found[n] for n in bfiles if n in found}
        blines = sum(len(v) for v in bfound.values())
        listed = sorted(n for n in bfiles if n in baseline)
        dirs = sorted({str(Path(n).parent) for n in bfound})
        exts = sorted({Path(n).suffix for n in bfiles})
        print(f"== {tag}: in-scope tracked {len(in_scope_all)} (symlinks {len(symlinks)}), readable {len(rels)}; "
              f"files with literal lines {len(found)}, lines {sum(len(v) for v in found.values())}")
        print(f"   branch in-scope files {len(bfiles)} (suffixes {exts}); with literal lines {len(bfound)}, lines {blines}; dirs {dirs}")
        print(f"   branch files listed in #2360's baseline: {len(listed)} {listed[:5]}")
        # Pass substitution strings.
        passes = sorted(n for n in bfound if "_phase16_ledger_round" in n and n.endswith("_corrections.py"))
        in_subs_total = 0
        for p in passes:
            src = (tree / p).read_text(encoding="utf-8")
            rng = subs_ranges(src)
            hits = bfound[p]
            in_subs = [h for h in hits if any(a <= h[0] <= b for a, b in rng)]
            in_subs_total += len(in_subs)
            print(f"   pass {Path(p).name}: literal lines {len(hits)}, inside SUBS strings {len(in_subs)}")
        print(f"   passes {len(passes)}: literal lines in passes {sum(len(bfound[p]) for p in passes)}, inside SUBS strings {in_subs_total}")
        # Whole-scope check, as CI's step would run it, with tracked() replaced by the freeze's listing.
        ck.tracked = lambda root, _names=in_scope_all: list(_names)
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = ck.check(tree, BASELINE, [])
        out = buf.getvalue().splitlines()
        fails = [ln for ln in out if ln.startswith("FAIL  ")]
        fails_branch = [ln for ln in fails if ln.split()[1] in bfiles]
        notes = [ln for ln in out if ln.startswith("NOTE  ")]
        summary = [ln for ln in out if ln.startswith("summary:")]
        print(f"   whole-scope check rc={rc}; FAIL files {len(fails)} (of them branch files {len(fails_branch)}); NOTE {len(notes)}")
        for ln in summary:
            print("   " + ln)
        nonbranch = [ln for ln in fails if ln.split()[1] not in bfiles]
        for ln in nonbranch[:10]:
            print("   non-branch " + ln)
        (S / f"gtmp_check_{tag}.txt").write_text("\n".join(out) + "\n")
        (S / f"gtmp_branch_hits_{tag}.json").write_text(json.dumps({k: [h[0] for h in v] for k, v in sorted(bfound.items())}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
