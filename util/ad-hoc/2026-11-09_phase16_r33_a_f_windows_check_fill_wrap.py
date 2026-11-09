# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/check_fill_wrap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A windows fork: were round 32's record, archive section and docstring filled before they were wrapped?

Checks, read-only on tmp/phase16-round32/orch/:
  - no ``@@NAME@@`` placeholder survives in the filled sources, the wrapped texts, the template or the frozen pass;
  - each wrapped text holds exactly its filled source's words (whitespace-split), so the wrap only reflowed;
  - each wrapped text's lines are within 118 and no line has an odd count of backticks;
  - the frozen pass (extracted to ../pass_r32.py) holds the wrapped record and archive section verbatim as its
    R32_RECORD and R32_ARCHIVE, and the wrapped docstring verbatim.

Usage (from the lane's f_windows directory): python3 -B check_fill_wrap.py
"""

import re
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
ORCH = WT / "tmp/phase16-round32/orch"
PASS = Path(__file__).resolve().parent.parent / "pass_r32.py"
PH = re.compile(r"@@[A-Z0-9_]+@@")


def words_of_source(text):
    out = []
    for raw in text.split("\n"):
        if not raw:
            continue
        key, _, body = raw.partition("|")
        if key == "=":
            out += body.split()
        else:
            # the --paras form of wrap_q has FIRST|REST|text
            if key.isdigit() or key == "q":
                if body.count("|") and (body.split("|", 1)[0].isdigit() or body.split("|", 1)[0] == "q") and "|" in body:
                    body = body.split("|", 1)[1]
            out += body.split()
    return out


def main():
    p = PASS.read_text(encoding="utf-8")
    for name in ["r32_record_src.txt", "r32_record_src_filled.txt", "r32_record_wrapped.txt", "r32_archive_src.txt", "r32_archive_src_filled.txt", "r32_archive_wrapped.txt", "template_doc_src.txt", "template_doc_filled.txt", "template_doc_wrapped.txt", "pass_r32_template.py.txt"]:
        t = (ORCH / name).read_text(encoding="utf-8")
        print(f"{name}: placeholders {sorted(set(PH.findall(t)))}")
    print(f"frozen pass: placeholders {sorted(set(PH.findall(p)))}")
    for stem in ("r32_record", "r32_archive"):
        filled = (ORCH / f"{stem}_src_filled.txt").read_text(encoding="utf-8")
        wrapped = (ORCH / f"{stem}_wrapped.txt").read_text(encoding="utf-8")
        a, b = words_of_source(filled), wrapped.split()
        lines = wrapped.rstrip("\n").split("\n")
        print(f"{stem}: words equal {a == b} ({len(a)} vs {len(b)}); lines {len(lines)}, widest {max(map(len, lines))}, odd-backtick lines {[i + 1 for i, x in enumerate(lines) if x.count('`') % 2]}")
        const = "R32_RECORD" if stem == "r32_record" else "R32_ARCHIVE"
        m = re.search(const + r' = """\n(.*?)"""', p, re.S)
        print(f"   pass's {const} == wrapped text (trailing newline stripped): {m is not None and m.group(1) == wrapped.rstrip(chr(10))}")
    doc_src = (ORCH / "template_doc_filled.txt").read_text(encoding="utf-8")
    doc_w = (ORCH / "template_doc_wrapped.txt").read_text(encoding="utf-8")
    a = []
    for raw in doc_src.split("\n"):
        if raw.startswith("=|"):
            a += raw[2:].split()
        elif raw:
            a += raw.split("|", 2)[2].split()
    b = doc_w.split()
    dl = doc_w.rstrip("\n").split("\n")
    print(f"docstring: words equal {a == b} ({len(a)} vs {len(b)}); lines {len(dl)}, widest {max(map(len, dl))} at line {max(range(len(dl)), key=lambda i: len(dl[i])) + 1}; odd-backtick lines {[i + 1 for i, x in enumerate(dl) if x.count('`') % 2]}")
    print(f"   pass holds the wrapped docstring verbatim: {doc_w.rstrip(chr(10)) in p}")
    over = [(i + 1, len(x)) for i, x in enumerate(dl) if len(x) > 118]
    print(f"   docstring lines over 118: {over}: {[dl[i - 1][:80] for i, _ in over]}")


if __name__ == "__main__":
    main()
