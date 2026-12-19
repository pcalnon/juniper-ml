# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/check_appends.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: the appended record and archive section, and the docstring.

- words of r31_{record,archive}_src_filled.txt == words of r31_{record,archive}_wrapped.txt (a wrap moves no word);
- every source item (a line beginning, after its indent, with "- ") starts a wrapped line at the same indent, and every
  wrapped continuation line is indented two more than its item; no wrapped line over 118; odd-backtick lines;
- the pass's R31_RECORD and R31_ARCHIVE (t1067's pass, by ast) equal "\\n" + the wrapped text (stripped of trailing
  newlines), and the docstring's words equal template_doc_filled.txt's;
- in 1067347f's ledger and archive record, the appended text sits where the pass puts it.

Usage: python3 -B check_appends.py   (from this directory)
"""

import ast
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORCH = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round31/orch"
PASS = HERE / "t1067/util/ad-hoc/2026-11-08_phase16_ledger_round31_corrections.py"


def items(path):
    out = []
    for ln in path.read_text(encoding="utf-8").split("\n"):
        if ln.strip():
            out.append(ln)
    return out


def main():
    tree = ast.parse(PASS.read_text(encoding="utf-8"))
    consts = {n.targets[0].id: n.value.value for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)}
    doc = ast.get_docstring(tree, clean=False)
    for name, const in (("r31_record", "R31_RECORD"), ("r31_archive", "R31_ARCHIVE")):
        src = (ORCH / f"{name}_src_filled.txt").read_text(encoding="utf-8")
        wr = (ORCH / f"{name}_wrapped.txt").read_text(encoding="utf-8")
        print(f"{name}: words equal: {src.split() == wr.split()}")
        s_items = [ln for ln in src.split("\n") if ln.strip()]
        w_lines = [ln for ln in wr.split("\n")]
        starts = [ln for ln in w_lines if ln.lstrip(" ").startswith("- ") or ln.lstrip(" ").startswith("## ")]
        print(f"   source non-blank lines {len(s_items)}, wrapped item/heading starts {len(starts)}")
        # indentation: each source item's indent kept; continuation = item indent + 2
        cur_ind = None
        bad = []
        for i, ln in enumerate(w_lines, 1):
            if not ln.strip():
                cur_ind = None
                continue
            ind = len(ln) - len(ln.lstrip(" "))
            body = ln[ind:]
            if body.startswith("- ") or body.startswith("## "):
                cur_ind = ind
                continue
            if cur_ind is None or ind != cur_ind + 2:
                bad.append((i, ind, cur_ind, ln[:50]))
            if len(ln) > 118:
                bad.append((i, "over", len(ln)))
        odd = [i for i, ln in enumerate(w_lines, 1) if ln.count("`") % 2]
        print(f"   indentation/width problems: {bad[:5]}; odd-backtick lines: {odd}; widest {max(len(x) for x in w_lines)}")
        # source items vs wrapped starts, by text
        s_first = [ln.strip()[:40] for ln in s_items]
        w_first = [ln.strip()[:40] for ln in starts]
        print(f"   item starts match the source's: {s_first == w_first}")
        val = consts[const]
        print(f"   pass {const} == '\\n' + wrapped.rstrip('\\n'): {val == chr(10) + wr.rstrip(chr(10))}; starts with {val[:3]!r}")
        if const == "R31_ARCHIVE":
            print(f"   R31_ARCHIVE starts with blank line + heading: {val.startswith(chr(10) + chr(10) + '## Round 31')}")
    dsrc = (ORCH / "template_doc_filled.txt").read_text(encoding="utf-8")
    print(f"docstring words == template_doc_filled words: {doc.split() == dsrc.split()}")
    led = (HERE / "t1067/notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md").read_text(encoding="utf-8")
    arc = (HERE / "t1067/reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md").read_text(encoding="utf-8")
    print("ledger holds 'requires round 31.' + R31_RECORD + '\\n\\n### Matrix':", led.count("requires round 31." + consts["R31_RECORD"] + "\n\n### Matrix effect and counts") == 1)
    print("archive record ends with R31_ARCHIVE + '\\n':", arc.endswith(consts["R31_ARCHIVE"] + "\n"))


if __name__ == "__main__":
    sys.exit(main())
