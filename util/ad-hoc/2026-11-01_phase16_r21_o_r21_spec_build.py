# Archived 2026-11-01: Phase 16 review, round 21, The orchestrator of round 21 (its assembly of the round-21 common brief, its runs of the report and lane archives with their excludes, its re-derivation of round 21's findings at source, of #2360's conflicts with main, the branch's overlap with main and the stopping session's notice, its diff controls, its width gate, and its building of the round-21 pass from a span-safe spec with the builder's q wrap, # test and window ends fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r21_spec_build.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Build round 21's spec for round 15's generator from a source spec whose GROW blocks are windows wrapped by
r19_wrap_spans.py's rule, so that no code span is ever broken and every old text is copied from its file.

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
  ``width``, the window takes the file's next line, if it has the ``rest`` prefix, has text after it, opens no list
  item, heading, table row or quote, and lies before the next block's first line in the same file. If a
  continuation line would open a block, the wrap is retried 1 to 10 characters narrower. It is emitted as an EXACT
  block with the grown old text; a body line ``{{+ NAME}}`` appends that constant after the new lines.
- ``SUBLINES FILECONST first last``: lines ``first``..``last`` of the file as they are, each ``<<< old`` / ``>>> new``
  phrase pair applied to them in place, with no rewrap (for code lines whose spacing is kept, and for a file whose
  lines are not wrapped to a width); a two-character ``\\n`` in a new phrase starts a new line. It is emitted as an
  EXACT block.
- ``WIN`` and ``EXACT`` blocks are copied as they are (``EXACT`` blocks may append a ``{{+ NAME}}`` constant).

Usage, from the juniper-ml worktree root:
    python3 r21_spec_build.py <source spec> <out spec> FILECONST=path [FILECONST=path ...]
Prints one line per block: its lines, the grown end, the widest new line and its last line's length.
"""

import re
import sys
from pathlib import Path

OPENS = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||> )")
STOPS = []  # why each GROW window stopped growing, in block order


def opens(body, rest):
    # A continuation line at column 0 never begins with ``#``: markdownlint's MD018 reads one as a heading that
    # lacks its space, and it lints ``reports/`` (only ``notes/``, ``docs/`` and ``prompts/`` are excluded).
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


def grow(lines, a, b, first, rest, width, pairs, limit):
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
        if prev.startswith(rest) and prev[len(rest):].strip() and len(prev) + 1 + len(tok0) <= width:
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
            STOPS.append("next block" if nxt > limit else "end of file")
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
        if len(blk["head"]) > 7:
            # Round 21: an optional last line the window may not grow past, so that it stops short of a line it
            # must not rewrap (one holding a code span wider than the width, which a rewrap would split from its
            # neighbours into a new over-width line).
            limit = min(limit, int(blk["head"][7]))
        end, new = grow(texts[const], a, b, first, rest, width, pairs, limit)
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
