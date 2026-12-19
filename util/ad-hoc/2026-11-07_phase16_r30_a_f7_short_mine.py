# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f7/short_mine.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""My own short-line detector (independent of r29_short_lines.py). A line L is "short" when the next line N continues
L's paragraph or list item (both non-blank, outside fences, same quote state, N not opening an item, heading, table
row, comment or field label, N indented as L's continuation) and N's first unit fits after L: its first word, or, when
N begins with a whole code span, that span with what is attached to it. Two widths are reported: the rule width (117
for a "> " line, 118 otherwise) and the paragraph's own width (the longest line of the paragraph, if wider). A line
with an odd number of backticks (a span left open) is reported as SPLIT. Only lines in the ADDED set are reported
when a diff is given.

Usage: python3 -I short_mine.py [--diff <diff -U0> --path <repo path>] <file>
"""

import re
import sys
from pathlib import Path

ITEM = re.compile(r"^(\s*)(?:[-*+] |\d+\. )")
OPENER = re.compile(r"^(?:[-*+] |\d+\. |#|\||>|```|<!--|\*\*[^*]+\*\*:)")


def added_lines(diff_path, repo_path):
    keep = set()
    cur = None
    newno = 0
    for line in Path(diff_path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("+++ "):
            cur = line[6:]
            continue
        m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
        if m:
            newno = int(m.group(1))
            continue
        if line.startswith("+") and not line.startswith("+++") and cur == repo_path:
            keep.add(newno)
            newno += 1
    return keep


def first_unit(body):
    """The first unit a wrap could move up: the first word, extended through any code span it opens (a span is never
    broken), with what is attached after the span's close."""
    rest = body.lstrip(" ")
    word = rest.split()[0]
    if word.count("`") % 2 == 0:
        return word
    start = rest.index("`")
    close = rest.find("`", start + 1)
    if close < 0:
        return rest  # the span runs past the line: the whole rest
    tail = rest[close + 1:].split(" ", 1)[0]
    return rest[: close + 1] + tail


def main():
    args = sys.argv[1:]
    only = None
    if "--diff" in args:
        i = args.index("--diff")
        dpath = args[i + 1]
        j = args.index("--path")
        only = added_lines(dpath, args[j + 1])
        args = [a for k, a in enumerate(args) if k not in (i, i + 1, j, j + 1)]
    lines = Path(args[0]).read_text(encoding="utf-8").split("\n")
    # paragraphs: maximal runs of non-blank non-fence lines; width = longest line in the run
    para_w = {}
    fence = False
    run = []
    for k, ln in enumerate(lines):
        if ln.lstrip().startswith("```"):
            fence = not fence
            for r in run:
                para_w[r] = max(len(lines[x]) for x in run)
            run = []
            continue
        if fence or not ln.strip():
            for r in run:
                para_w[r] = max(len(lines[x]) for x in run)
            run = []
            continue
        run.append(k)
    for r in run:
        para_w[r] = max(len(lines[x]) for x in run)
    fence = False
    cont = None
    out = []
    for k, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fence = not fence
            cont = None
            continue
        if fence:
            continue
        if not line.strip():
            cont = None
            continue
        quoted = line.startswith(">")
        body = line[2:] if line.startswith("> ") else (line[1:] if quoted else line)
        if body.lstrip().startswith(("#", "|", "<!--")):
            cont = None
            continue
        item = ITEM.match(body)
        indent = len(body) - len(body.lstrip(" "))
        if item:
            cont = len(item.group(0))
        elif cont is None:
            cont = indent
        if line.count("`") % 2 and (only is None or k + 1 in only):
            out.append(f"SPLIT :{k + 1} ({len(line)}) odd backticks")
        if k + 1 >= len(lines):
            break
        nxt = lines[k + 1]
        if not nxt.strip() or nxt.lstrip().startswith("```") or nxt.startswith(">") != quoted:
            continue
        nbody = nxt[2:] if nxt.startswith("> ") else (nxt[1:] if nxt.startswith(">") else nxt)
        nind = len(nbody) - len(nbody.lstrip(" "))
        if not nbody.strip() or OPENER.match(nbody.lstrip(" ")) or nind != cont:
            continue
        tok = first_unit(nbody)
        rule = 117 if quoted else 118
        pw = max(rule, para_w.get(k, rule))
        fits_rule = len(line) + 1 + len(tok) <= rule
        fits_para = len(line) + 1 + len(tok) <= pw
        if (fits_rule or fits_para) and (only is None or k + 1 in only):
            tag = "SHORT" if fits_rule else "SHORT-AT-PARA-WIDTH"
            out.append(f"{tag} :{k + 1} ({len(line)}) could take {tok[:40]!r} ({len(tok)}); para width {pw}")
    for o in out:
        print(o)
    print(f"{sum(1 for o in out if o.startswith('SHORT '))} short at the rule, {sum(1 for o in out if o.startswith('SHORT-AT'))} short at the paragraph's width, {sum(1 for o in out if o.startswith('SPLIT'))} split")


if __name__ == "__main__":
    main()
