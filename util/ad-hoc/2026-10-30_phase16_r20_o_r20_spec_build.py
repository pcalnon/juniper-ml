# Archived 2026-10-30: Phase 16 review, round 20, The orchestrator of round 20 (its assembly of the round-20 common brief, its runs of the report and lane archives with their excludes, the prescreen and one hook on a path list, its re-derivation of #2360's conflicts with main, the branch's overlap with main and the primaries' reflogs, and its building of the round-20 pass from a span-safe spec) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r20_spec_build.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Build round 20's spec for round 15's generator from a source spec whose GROW blocks are windows wrapped by
r19_wrap_spans.py's rule, so that no code span is ever broken and every old text is copied from its file.

A source block starts with ``@@ KIND FILECONST [args] | comment``:

- ``GROW FILECONST first last indent rest width``: lines ``first``..``last`` of the file, joined as the generator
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
    python3 r20_spec_build.py <source spec> <out spec> FILECONST=path [FILECONST=path ...]
Prints one line per block: its lines, the grown end, the widest new line and its last line's length.
"""

import re
import sys
from pathlib import Path

OPENS = re.compile(r"([-*+] |#|\d+[.)] |\||> )")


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
    lines, cur = [], first
    for tok in tokens(text):
        lead = first if not lines else rest
        if cur.strip() and len(cur) + 1 + len(tok) > width:
            lines.append(cur)
            cur = rest + tok
        else:
            cur = (cur + " " + tok) if cur.strip() else (lead + tok)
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
        if not ln.startswith(want) or (len(ln) > len(want) and ln[len(want)] == " "):
            raise SystemExit(f"line {k}: not prefixed {want!r}: {ln[:60]!r}")
    text = " ".join([lines[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[a:b]])
    for old, new in pairs:
        if text.count(old) != 1:
            raise SystemExit(f"lines {a}-{b}: phrase occurs {text.count(old)} times: {old[:90]!r}")
        text = text.replace(old, new, 1)
    while True:
        for w in range(width, width - 11, -1):
            out = wrap(text, w, first, rest)
            if not any(OPENS.match(ln[len(rest):]) for ln in out[1:]):
                break
        else:
            raise SystemExit(f"lines {a}-{b}: no width from {width} down to {width - 10} wraps without opening a block")
        nxt = b + 1
        if len(out[-1]) >= 0.8 * width or nxt > limit or nxt > len(lines):
            return b, out
        ln = lines[nxt - 1]
        body = ln[len(rest):]
        if not ln.startswith(rest) or not body.strip() or body[0] == " " or OPENS.match(body):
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
        end, new = grow(texts[const], a, b, first, rest, width, pairs, limit)
        old = texts[const][a - 1:end]
        if "\n".join(texts[const]).count("\n".join(old)) != 1:
            raise SystemExit(f"{const} {a}-{end}: old text not unique in its file")
        widest = max(len(x) for x in new)
        print(f"{const:12s} GROW {a}-{end} (asked {b}): {len(old)} -> {len(new)} lines, widest {widest}, last {len(new[-1])}{' + ' + tail[0] if tail else ''}")
        out.append("\n".join([f"@@ EXACT {const} | {blk['comment']}", "<<<", *old, ">>>", *new, *tail]))
    out_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {out_path} with {len(out)} blocks")


if __name__ == "__main__":
    main()
