#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10A (replay and re-derivation of round 9's pass, records, probes and docstring changes) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_pass_literal_split.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: ck -> _ck.
"""Lane 16P-R10A probe: for every round pass (`*_ledger_round<N>_corrections.py`) among the branch's files at a freeze,
split its G-TMP literal lines (#2360's checker's `literal_lines`) into: inside a substitution string (a str constant in
a module-level list/tuple assignment such as SUBS), inside the module docstring, and elsewhere (comments, code)."""
import ast
import importlib.util
import json
import re
import sys
from pathlib import Path

S = Path(__file__).resolve().parent
CHECKER = S / "dl_pr2360" / "tmp_path_literal_check_head.py"


def load_checker():
    spec = importlib.util.spec_from_file_location("tmp_path_literal_check", CHECKER)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["tmp_path_literal_check"] = mod
    spec.loader.exec_module(mod)
    return mod


def ranges(src):
    tree = ast.parse(src)
    subs, doc = [], []
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant):
        doc.append((tree.body[0].lineno, tree.body[0].end_lineno))
    names = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, (ast.List, ast.Tuple)):
            names.append(",".join(t.id for t in node.targets if isinstance(t, ast.Name)))
            for sub in ast.walk(node.value):
                if isinstance(sub, (ast.Constant, ast.JoinedStr)) and (not isinstance(sub, ast.Constant) or isinstance(sub.value, str)):
                    subs.append((sub.lineno, sub.end_lineno))
    return subs, doc, names


def main():
    _ck = load_checker()
    for tag in sys.argv[1:]:
        hits = json.loads((S / f"gtmp_branch_hits_{tag}.json").read_text())
        tree = S / ("tree76" if tag.startswith("76") else "tree0f")
        tot = {"all": 0, "subs": 0, "doc": 0, "other": 0}
        for rel in sorted(hits):
            if not re.search(r"_ledger_round\d+_corrections\.py$", rel):
                continue
            src = (tree / rel).read_text(encoding="utf-8")
            subs, doc, names = ranges(src)
            lines = hits[rel]
            n_subs = sum(1 for n in lines if any(a <= n <= b for a, b in subs))
            n_doc = sum(1 for n in lines if not any(a <= n <= b for a, b in subs) and any(a <= n <= b for a, b in doc))
            n_other = len(lines) - n_subs - n_doc
            tot["all"] += len(lines)
            tot["subs"] += n_subs
            tot["doc"] += n_doc
            tot["other"] += n_other
            print(f"{tag} {Path(rel).name}: {len(lines)} literal lines; in list strings ({names}) {n_subs}; docstring {n_doc}; other {n_other}")
        print(f"{tag} TOTAL passes: {tot}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
