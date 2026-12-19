# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_pre_h1025_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34, pre-launch pass (the orchestrator's fork): list the line cites of h1025 that a set of documents hold, so
that each can be judged against the line shifts the pass makes (its G-TMP paragraph loses some eighty lines).

For each document named, the text is read with every line break and the indentation after it turned into one space
(a cite and the name it belongs to are often on different lines), and every stretch is printed that starts at one of
the names h1025 goes by (``h1025``, ``this file``, its file name) and holds a backticked line cite, ``:N`` or
``:N-M``, within the next 160 characters, cut at the first of: 260 characters, or another document's name (the
ledger, the parent, the archive record, a script path with ``.py``, ``.bash`` or ``.yml``). For each cite it prints
the line the stretch starts on, the cite, the nearest ``at `<sha>``` within the stretch (a pin) or ``UNPINNED``, and,
from a line map (``old_first old_last new_lines shift_after`` rows, as ``r34_pre_fork_trial.py`` writes them), where
the cited line would be after the pass: inside a rewritten block, or shifted by how much. It reads only; a human then
reads each stretch, since a cite after ``this file`` may belong to a script named in between. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_pre_h1025_cites.py <line map> <document> [<document> ...]
"""

import re
import sys
from pathlib import Path

NAMES = re.compile(r"h1025|[Tt]his file|items-35-37-next\.md")
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")
PIN = re.compile(r"at `([0-9a-f]{8})`|`([0-9a-f]{8})`'s|there\)")
STOP = re.compile(r"the ledger's|the parent's|the archive record|O13 \(|\.py`|\.bash`|\.yml`|\.json`")


def load_map(path):
    rows = []
    for ln in Path(path).read_text(encoding="utf-8").splitlines()[1:]:
        a, b, n, s = ln.split("\t")[:4]
        rows.append((int(a), int(b), int(n), int(s)))
    return rows


def where(line, rows):
    shift = 0
    for a, b, _n, s in rows:
        if a <= line <= b:
            return f"IN BLOCK {a}-{b}"
        if line > b:
            shift = s
    return f"{line + shift} ({shift:+d})"


def main():
    rows = load_map(sys.argv[1])
    total = 0
    for doc in sys.argv[2:]:
        raw = Path(doc).read_text(encoding="utf-8")
        starts, flat, pos = [], [], 0
        for n, ln in enumerate(raw.split("\n"), 1):
            body = ln.strip()
            starts.append((pos, n))
            flat.append(body)
            pos += len(body) + 1
        text = " ".join(flat)

        def line_of(offset):
            lo = 0
            for p, n in starts:
                if p > offset:
                    break
                lo = n
            return lo

        seen = set()
        for m in NAMES.finditer(text):
            stretch = text[m.start() : m.start() + 260]
            cut = STOP.search(stretch, len(m.group(0)))
            if cut:
                stretch = stretch[: cut.start()]
            cites = [c for c in CITE.finditer(stretch) if c.start() < 160]
            if not cites:
                continue
            pin = PIN.search(stretch)
            for c in cites:
                key = (m.start() + c.start(), c.group(0))
                if key in seen:
                    continue
                seen.add(key)
                total += 1
                first = int(c.group(1))
                pinned = (pin.group(1) or pin.group(2) or "there") if pin else "UNPINNED"
                print(f"{Path(doc).name[:44]}:{line_of(m.start())}: {c.group(0)} pin={pinned} -> {where(first, rows)} | {stretch[:150]}")
    print(f"# {total} cites")


if __name__ == "__main__":
    main()
