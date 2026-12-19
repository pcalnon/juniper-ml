# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_build_common_brief.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Assemble round 36's common brief: its new head and "Since the freeze", then round 35's tail (from "## Sources you
may read") with the edits of ``tmp/phase16-round36/orch/r36_common_tail_src.md``. Round 35's tool (written whole by
the fork of session 71f42d9f that built round 35's briefs), moved one round on by hand by the fork of session 6d72d0f4
that built round 36's: the brief it reads the tail from and the brief it writes (built from string pieces, so the copy
tool did not move them), the stale phrases it refuses, and this paragraph; its copied form is
``tmp/phase16-round36/orch/pre_hand/r36_build_common_brief.py.copied.txt``.

Round 34's builder carried its edits as Python strings matched against round 33's wrapped text. This one reads them
from a source file of blocks, so that a long new item is written once, as one line, and no home-directory path
stands in a script (gate G5). Each block is one of:

- ``PHRASE``: an item found by its first line's prefix (``--- start``), its lines joined into one (its first line's
  indent kept, each continuation line stripped and joined with a space), then one exact phrase replaced
  (``--- old`` by ``--- new``), the old phrase required to occur once in the joined item;
- ``ITEM``: an item found by its prefix, replaced whole by ``--- new``;
- ``RAW``: one exact text (``--- old``, which may span lines) replaced by ``--- new``, required to occur once;
- ``INSERT``: ``--- new`` inserted before the one line that starts with ``--- before``.

An item ends, as ``r36_rewrap_item.py`` ends it, before the next line at its own or a shallower list indent, a blank
line or a heading. A prefix must start exactly one line of the tail. Round 34's tail carries its "## Since the
freeze" section between "## Sources you may read" and "## Rules"; this round's (``orch/r36_common_since.md``) replaces
it. The new items stay one line each until ``r36_rewrap_common.py`` wraps them. Refuses to overwrite the brief unless
``--replace`` is given, so that a brief built before the launch is rebuilt only on purpose. Run from the juniper-ml
worktree root:
    python3 -B tmp/phase16-round36/o/r36_build_common_brief.py [--replace]
"""

import re
import sys
from pathlib import Path

REPLACE = "--replace" in sys.argv[1:]
ORCH = Path("tmp/phase16-round36/orch")
D = Path("reports/e2e-canopy-2026-09-02/drafts")
R34 = D / ("lane16PR" + "35_common_brief.md")
OUT = D / ("lane16PR" + "36_common_brief.md")


def parse(path):
    """The blocks of the tail-edit source: (kind, label, {section: text})."""
    blocks, cur, sec = [], None, None
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line.startswith("=== "):
            if line == "=== END":
                break
            kind, label = line[4:].split(" ", 1)
            cur = (kind, label, {})
            blocks.append(cur)
            sec = None
        elif line.startswith("--- ") and cur is not None:
            sec = line[4:]
            cur[2][sec] = []
        elif cur is not None and sec is not None:
            cur[2][sec].append(line)
    out = []
    for kind, label, secs in blocks:
        texts = {k: "\n".join(v).rstrip("\n") for k, v in secs.items()}
        out.append((kind, label, texts))
    return out


def find_one(lines, prefix, label):
    hits = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
    if len(hits) != 1:
        sys.exit(f"{label}: prefix starts {len(hits)} lines, not one: {prefix[:60]!r}")
    return hits[0]


def span(lines, i):
    lead = len(lines[i]) - len(lines[i].lstrip(" "))
    j = i + 1
    while j < len(lines) and lines[j].strip() and not lines[j].startswith("#") and not re.match(r"^ {0,%d}(- |\d+\. )" % lead, lines[j]):
        j += 1
    return j


def main():
    text = R34.read_text(encoding="utf-8")
    tail = text[text.index("## Sources you may read") :]
    for kind, label, sec in parse(ORCH / "r36_common_tail_src.md"):
        if kind == "RAW":
            old, new = sec["old"] + "\n", sec["new"] + "\n"
            if tail.count(old) != 1:
                sys.exit(f"{label}: RAW text occurs {tail.count(old)} times")
            tail = tail.replace(old, new)
            print(f"{kind} {label}: done")
            continue
        lines = tail.split("\n")
        if kind == "INSERT":
            i = find_one(lines, sec["before"], label)
            lines[i:i] = sec["new"].split("\n")
        else:
            i = find_one(lines, sec["start"], label)
            j = span(lines, i)
            if kind == "ITEM":
                lines[i:j] = sec["new"].split("\n")
            elif kind == "PHRASE":
                joined = lines[i] + "".join(" " + ln.strip() for ln in lines[i + 1 : j])
                if joined.count(sec["old"]) != 1:
                    sys.exit(f"{label}: phrase occurs {joined.count(sec['old'])} times in the joined item")
                lines[i:j] = [joined.replace(sec["old"], sec["new"])]
            else:
                sys.exit(f"unknown block kind {kind}")
        tail = "\n".join(lines)
        print(f"{kind} {label}: done")
    cut, rest = tail.index("## Since the freeze"), tail.index("## Rules")
    since = (ORCH / "r36_common_since.md").read_text(encoding="utf-8")
    if not since.endswith("\n\n"):
        sys.exit("this round's 'Since the freeze' must end with a blank line")
    tail = tail[:cut] + since + tail[rest:]
    out = (ORCH / "r36_common_head.md").read_text(encoding="utf-8") + "\n" + tail
    if "@@" in out:
        sys.exit("a placeholder is left in the brief")
    if out.count("\n## Rules\n") != 1:
        sys.exit("the '## Rules' heading does not stand on its own line once")
    if "phase16-round35/<your lane>" in out or "worktrees-distributed-giggling-clarke/71f42d9f" in out or "Of this round's session's transcript, of each of its plain-string" in out:
        sys.exit("a round-35 phrase the edits should have moved is left")
    if OUT.exists() and not REPLACE:
        sys.exit(f"refusing to overwrite {OUT} (give --replace to rebuild it)")
    OUT.write_text(out, encoding="utf-8")
    print("wrote", OUT, len(out.split("\n")), "lines")


if __name__ == "__main__":
    main()
