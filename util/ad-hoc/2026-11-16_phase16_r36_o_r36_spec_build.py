# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_spec_build.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Build round 36's spec for round 15's generator from a source spec whose GROW blocks are windows wrapped by
r19_wrap_spans.py's rule, so that no code span is ever broken and every old text is copied from its file.

Round 36's builder is round 35's, its docstring's round words moved to round 36 and this paragraph rewritten.
Round 35's paragraph had recorded that round 34's and round 35's pre-launch passes each used the round before's
builder as copied, unmoved, round 35's copy being kept as ``tmp/phase16-round35/orch/pre_move/r35_spec_build.py``;
round 34's, that the column-0 ``#`` rule (round 21's, in ``opens()``, below) is tested by the builder test's T6
(Lane 16P-R34A's calls); round 33's had corrected two slips: round 32's had dated the code that stops a window to
round 21, where round 20's builder, the first, already had it (Lane 16P-R33A's NIT 1), and round 32's move had left
a hand break in the ``GROW`` item below (its NIT 2). Round 36's pre-launch pass, too, used round 35's builder as
copied: its code unmoved, its docstring round 35's but for the two lines the copy tool moved, the usage line's name
and this paragraph's path to round 35's kept copy, which the copy tool had moved to a round-36 file that this round
had not yet made (Lane 16P-R36A's MINOR 5, Lane 16P-R36B's NIT 9); that copy is kept as
``tmp/phase16-round36/orch/pre_move/r36_spec_build.py``. Each round's builder from 27 to 35 was its predecessor's,
its round words moved and its paragraph rewritten; round 27's paragraph had corrected round 26's "and nothing
else" (Lane 16P-R27A's NIT 8). The code is round 35's, which is that of rounds 26 to 34.

Round 24's change to round 23's builder (Lane 16P-R24A's NIT 2) is in a comment only: the one on ``OPENS`` gives
"(Lane 16P-R22A's NIT 2)" after round 22's clause again, where round 23's had it after its own; the code is round
23's.

Round 23's change to round 22's builder (Lane 16P-R23A's NIT 5): ``OPENS`` takes any ``>`` as a block quote's
opener, as CommonMark does, where round 22's took only ``> `` and a bare ``>``; a ``>`` followed by a non-space, such
as ``>=0.6.0``, opens one too, and can interrupt a paragraph, so it stops growth and is refused as a continuation
line's first character.

Round 22's changes to round 21's builder (Lane 16P-R22A's MINOR 2 and NITs 1 to 3): the window-start warning also
fires when the line before the window opens a list item whose content begins at the window's ``rest`` indent, as
h1025's ``:705`` does at ``1b79662c``, which round 21's check, needing that line to begin with ``rest``, could not
see; ``OPENS`` also stops growth, and refuses a continuation line, at a code fence (three backticks or three tildes),
a bare ``>`` and an HTML start; a window stopped by its maximum end line says so (``stop: max end``), where round 21's
said ``next block``; and the comment on the column-0 ``#`` rule no longer says markdownlint lints ``reports/``: no
file a pass edits is linted (markdownlint's own ``exclude`` drops ``notes/``, ``docs/`` and ``prompts/``, and the
configuration's top-level ``exclude`` drops ``prompts/`` and ``reports/`` before any hook runs), so the rule is
conservative only.

Round 21's changes to round 20's builder (Lane 16P-R21A's MINOR 1 and NIT 1): ``wrap()`` tracks whether the line
being built is still empty instead of testing ``cur.strip()``, so a ``q`` line starts ``> `` and then its text,
never ``>  ``; ``OPENS`` takes a ``#`` as a heading only when one to six of them are followed by a space or end the
line, as CommonMark reads one, so a continuation line may begin ``#2360's``, though never at column 0, where
markdownlint's MD018 would read it as a heading; and a ``q`` window's asked lines may carry more than one space after
``>``, as round 20's four banner windows do, which the join strips. A window also grows past a last line of 80% of
its width while the next line's first token would still fit on it, so that it leaves no window-end seam (Lane
16P-R21A's NIT 2), and a window that starts on a continuation line warns if its first token would fit on the line
before it.

A source block starts with ``@@ KIND FILECONST [args] | comment``:

- ``GROW FILECONST first last indent rest width [maxend]``: lines ``first``..``last`` of the file, joined as the generator
  joins a window (each line's text after its prefix, stripped, one space between), then each ``<<< old`` / ``>>> new``
  phrase pair below it is applied, each phrase having to occur exactly once, and the result is wrapped greedily at
  ``width`` with ``indent`` before the first line and ``rest`` before the others (a number of spaces, or ``q`` for
  ``> ``), a code span with whatever punctuation touches it being one token. While the last line is under 80% of
  ``width``, the window takes the file's next line, if it has the ``rest`` prefix and no deeper indent, has text
  after it, opens no list item, heading, table row, quote, code fence or HTML start, and lies before the first line
  of the next ``GROW``, ``WIN`` or ``SUBLINES`` block in the same file, an ``EXACT`` block being no limit (or at or
  before the optional maximum end line). If a continuation line would open a block, the wrap is retried 1 to 10
  characters narrower. It is emitted as an EXACT block with the grown old text; a body line ``{{+ NAME}}`` appends
  that constant after the new lines.
- ``SUBLINES FILECONST first last``: lines ``first``..``last`` of the file as they are, each ``<<< old`` / ``>>> new``
  phrase pair applied to them in place, with no rewrap (for code lines whose spacing is kept, and for a file whose
  lines are not wrapped to a width); a two-character ``\\n`` in a new phrase starts a new line. It is emitted as an
  EXACT block.
- ``WIN`` and ``EXACT`` blocks are copied as they are (``EXACT`` blocks may append a ``{{+ NAME}}`` constant).

Usage, from the juniper-ml worktree root:
    python3 r36_spec_build.py <source spec> <out spec> FILECONST=path [FILECONST=path ...]
Prints one line per block: its lines, the grown end, the widest new line and its last line's length.
"""

import re
import sys
from pathlib import Path

# Round 22: a code fence (three or more backticks or tildes), a bare ``>`` and an HTML start open a block too (Lane
# 16P-R22A's NIT 2); round 23: any ``>`` opens a block quote, as CommonMark reads one, ``>=0.6.0`` too (Lane
# 16P-R23A's NIT 5).
OPENS = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])")
ITEM = re.compile(r"^ *(?:[-*+]|\d+[.)]) ")
STOPS = []  # why each GROW window stopped growing, in block order


def opens(body, rest):
    # A continuation line at column 0 never begins with ``#``: markdownlint's MD018 would read one as a heading that
    # lacks its space. No file a pass edits is linted (markdownlint's own exclude drops notes/, docs/ and prompts/,
    # and the top-level exclude drops prompts/ and reports/; Lane 16P-R22A's NIT 1), so the rule is conservative only.
    return bool(OPENS.match(body)) or (not rest and body.startswith("#"))


def prefix(tok):
    return "> " if tok == "q" else " " * int(tok)


def tokens(text):
    out, cur, in_span = [], "", False
    for ch in text:
        if ch == "`":
            in_span = not in_span
        if ch == " " and not in_span:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def wrap(text, width, first, rest):
    lines, cur, empty = [], first, True
    for tok in tokens(text):
        if not empty and len(cur) + 1 + len(tok) > width:
            lines.append(cur)
            cur = rest + tok
        else:
            cur = cur + tok if empty else cur + " " + tok
        empty = False
    lines.append(cur)
    return lines


def parse(path):
    blocks, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment.strip(), "body": [], "raw": [line]}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(line)
            cur["raw"].append(line)
    return blocks


def grow(lines, a, b, first, rest, width, pairs, limit, limit_label="next block"):
    for k in range(a, b + 1):
        want = first if k == a else rest
        ln = lines[k - 1]
        extra = len(ln) > len(want) and ln[len(want)] == " "
        if not ln.startswith(want) or (extra and want != "> "):
            raise SystemExit(f"line {k}: not prefixed {want!r}: {ln[:60]!r}")
    text = " ".join([lines[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[a:b]])
    for old, new in pairs:
        if text.count(old) != 1:
            raise SystemExit(f"lines {a}-{b}: phrase occurs {text.count(old)} times: {old[:90]!r}")
        text = text.replace(old, new, 1)
    if a > 1 and first == rest:
        # A window that starts on a continuation line leaves the line before it as it is: warn if the new first
        # token would fit there, a window-start seam (Lane 16P-R21A's NIT 2).
        prev = lines[a - 2]
        tok0 = tokens(text)[0]
        # Round 22: the line before may also open a list item whose content begins at ``rest``'s indent, as h1025's
        # ``:705`` does (Lane 16P-R22A's MINOR 2).
        item = ITEM.match(prev)
        same_para = (prev.startswith(rest) and prev[len(rest):].strip()) or (item and len(item.group(0)) == len(rest))
        if same_para and len(prev) + 1 + len(tok0) <= width:
            print(f"WARNING lines {a}-{b}: window-start seam: line {a - 1} ({len(prev)}) could take {tok0!r}")
    while True:
        for w in range(width, width - 11, -1):
            out = wrap(text, w, first, rest)
            if not any(opens(ln[len(rest):], rest) for ln in out[1:]):
                break
        else:
            raise SystemExit(f"lines {a}-{b}: no width from {width} down to {width - 10} wraps without opening a block")
        nxt = b + 1
        if nxt > limit or nxt > len(lines):
            STOPS.append(limit_label if nxt > limit else "end of file")
            return b, out
        ln = lines[nxt - 1]
        body = ln[len(rest):]
        if not ln.startswith(rest) or not body.strip() or body[0] == " " or opens(body, rest):
            STOPS.append("paragraph end")
            return b, out
        # Round 21: a window ends only where its last line is at least 80% of the width AND the next line's first
        # token would not fit on it, so that no window-end seam is left (Lane 16P-R21A's NIT 2).
        if len(out[-1]) >= 0.8 * width and len(out[-1]) + 1 + len(tokens(body.strip())[0]) > width:
            STOPS.append("full")
            return b, out
        text = text + " " + body.strip()
        b = nxt


def main():
    src, out_path = sys.argv[1], Path(sys.argv[2])
    files = dict(arg.split("=", 1) for arg in sys.argv[3:])
    texts = {c: Path(p).read_text(encoding="utf-8").split("\n") for c, p in files.items()}
    blocks = parse(src)
    starts = {}
    for blk in blocks:
        if blk["head"][0] in ("GROW", "WIN", "SUBLINES"):
            starts.setdefault(blk["head"][1], []).append(int(blk["head"][2]))
    out = []
    for blk in blocks:
        kind, const = blk["head"][0], blk["head"][1]
        if kind not in ("GROW", "SUBLINES"):
            out.append("\n".join(blk["raw"]).rstrip("\n"))
            print(f"{const:12s} {kind} (copied)")
            continue
        a, b = int(blk["head"][2]), int(blk["head"][3])
        pairs, tail = [], []
        for line in blk["body"]:
            if line.startswith("{{+ ") and line.endswith("}}"):
                # A constant appended after the new lines, as an EXACT block's last line appends one.
                tail = [line]
            elif line.startswith("<<< "):
                pairs.append([line[4:], None])
            elif line.startswith(">>> "):
                pairs[-1][1] = line[4:]
            elif line.strip():
                raise SystemExit(f"stray source line: {line!r}")
        if any(new is None for _old, new in pairs):
            raise SystemExit(f"{const} {a}: a phrase pair has no new text")
        if kind == "SUBLINES":
            old = texts[const][a - 1:b]
            new_text = "\n".join(old)
            for p_old, p_new in pairs:
                if new_text.count(p_old) != 1:
                    raise SystemExit(f"{const} {a}-{b}: phrase occurs {new_text.count(p_old)} times: {p_old[:90]!r}")
                # In a SUBLINES block only, a two-character \n in a new phrase starts a new line.
                new_text = new_text.replace(p_old, p_new.replace("\\n", "\n"), 1)
            if "\n".join(texts[const]).count("\n".join(old)) != 1:
                raise SystemExit(f"{const} {a}-{b}: old text not unique in its file")
            new = new_text.split("\n")
            print(f"{const:12s} SUBLINES {a}-{b}: {len(old)} -> {len(new)} lines, widest {max(len(x) for x in new)}")
            out.append("\n".join([f"@@ EXACT {const} | {blk['comment']}", "<<<", *old, ">>>", *new]))
            continue
        first, rest, width = prefix(blk["head"][4]), prefix(blk["head"][5]), int(blk["head"][6])
        nexts = [s for s in starts[const] if s > a]
        limit = min(nexts) - 1 if nexts else len(texts[const])
        label = "next block"
        if len(blk["head"]) > 7:
            # Round 21: an optional last line the window may not grow past, so that it stops short of a line it
            # must not rewrap (one holding a code span wider than the width, which a rewrap would split from its
            # neighbours into a new over-width line). Round 22: a stop there says so (Lane 16P-R22A's NIT 3).
            if int(blk["head"][7]) < limit:
                limit, label = int(blk["head"][7]), "max end"
        end, new = grow(texts[const], a, b, first, rest, width, pairs, limit, label)
        old = texts[const][a - 1:end]
        if "\n".join(texts[const]).count("\n".join(old)) != 1:
            raise SystemExit(f"{const} {a}-{end}: old text not unique in its file")
        widest = max(len(x) for x in new)
        print(f"{const:12s} GROW {a}-{end} (asked {b}): {len(old)} -> {len(new)} lines, widest {widest}, last {len(new[-1])}, stop: {STOPS[-1]}{' + ' + tail[0] if tail else ''}")
        out.append("\n".join([f"@@ EXACT {const} | {blk['comment']}", "<<<", *old, ">>>", *new, *tail]))
    out_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {out_path} with {len(out)} blocks")


if __name__ == "__main__":
    main()
