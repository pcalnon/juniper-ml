# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Extract every line-number cite from round 31's added text (Lane 16P-R32A fork, item 7 (4)).

Usage: python3 -B cites.py <git diff -U0 file> <new tree root> <pass copy> [--files path ...]

Joins each file's ADDED runs (by the zero-context diff) into paragraphs (consecutive added lines, '> ' stripped), and
also the pass's docstring and its SUBS comment lines, and prints each cite with its context: forms ``:N``, ``:N-M``,
``line(s) N``, ``lines N to M``, ``lines N and M``, ``its line N``. Only the two new handoffs' banners (their first
blockquote) count as round 31's own text in those files.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from short_added import added_lines  # noqa: E402

CITE = re.compile(r"(?<![\w/.-]):(\d{1,5})(?:-(\d{1,5}))?(?![\d:])|\blines? (\d{1,5})(?:(?: to | and |-)(\d{1,5}))?\b")
NEW = {
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
}


def runs(nums):
    out, cur = [], []
    for n in sorted(nums):
        if cur and n != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(n)
    if cur:
        out.append(cur)
    return out


def emit(label, text):
    for m in CITE.finditer(text):
        s, e = max(0, m.start() - 150), min(len(text), m.end() + 60)
        ctx = text[s:e].replace("\n", " ")
        print(f"{label} | {m.group(0)!r} | ...{ctx}...")


def main():
    added = added_lines(sys.argv[1])
    root = Path(sys.argv[2])
    pass_text = Path(sys.argv[3]).read_text(encoding="utf-8")
    files = [p for p in added if p.endswith(".md") and "validator_reports" not in p and "drafts/lane16PR31" not in p]
    for p in sorted(files):
        lines = (root / p).read_text(encoding="utf-8").split("\n")
        nums = added[p]
        if p in NEW:
            # only the banner: the first run of '>' lines
            ban = [i for i, ln in enumerate(lines, 1) if ln.startswith(">")]
            first = runs(ban)[0]
            nums = set(first)
        for r in runs(nums):
            text = "\n".join(ln[2:] if ln.startswith("> ") else ln for ln in (lines[i - 1] for i in r))
            emit(f"{Path(p).name}:{r[0]}-{r[-1]}", text)
    # the pass's docstring and its SUBS comment lines
    doc = pass_text.split('"""', 2)[1]
    emit("PASS-DOCSTRING", doc)
    for i, ln in enumerate(pass_text.split("\n"), 1):
        if ln.strip().startswith("# ===="):
            emit(f"PASS-COMMENT:{i}", ln)


if __name__ == "__main__":
    main()
