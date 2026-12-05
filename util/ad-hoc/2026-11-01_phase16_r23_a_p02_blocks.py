# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_blocks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): sys (from `import sys`).
"""Lane 16P-R23A probe 2: check every block of round 22's spec against 1b79662c's and 7be65215's files.

Run from tmp/phase16-round23/lane16PR23A:
    python3 p02_blocks.py

For each GROW block (source r22_spec_src.txt, output r22_spec.txt, substitution in the frozen pass):
  - old text: verbatim, contiguous, unique lines of the file at 1b79662c, each prefixed as the block says;
  - words: tokens(new joined) == tokens(old joined with the block's phrase pairs applied), each pair once;
  - shape: the first new line starts with `first`, the rest with `rest` and then a non-space; no continuation line
    opens a block (CommonMark openers, including '>x' with no space); every line's backticks even where the old
    lines' were; widest line against the width;
  - seams in 7be65215's file: the line before the window (same paragraph) could take the window's first token; the
    window's last line could take the next line's first token (the next line a continuation of the same paragraph).
For each SUBLINES block: only the named phrases change, and each inserted line starts indented as its neighbours.
"""

import importlib.util
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORCH = HERE.parent.parent / "phase16-round22/orch"
OLD_ROOT = HERE / "pristine1b79"
NEW_ROOT = HERE / "frozen7"

spec = importlib.util.spec_from_file_location("pass22", HERE / "pass_r22.py")
pass22 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pass22)
CONSTS = {k: getattr(pass22, k) for k in dir(pass22) if k.isupper() and isinstance(getattr(pass22, k), str) and "/" in getattr(pass22, k)}

OPENS_CM = re.compile(r"([-*+]( |$)|#{1,6}( |$)|\d+[.)]( |$)|\||>|```|~~~|<[A-Za-z!/?])")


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


def prefix(tok):
    return "> " if tok == "q" else " " * int(tok)


def parse_src(path):
    blocks, cur = [], None
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment, "pairs": [], "body": []}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(line)
            if line.startswith("<<< "):
                cur["pairs"].append([line[4:], None])
            elif line.startswith(">>> "):
                cur["pairs"][-1][1] = line[4:]
    return blocks


def parse_out(path):
    blocks, cur, mode = [], None, None
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            cur = {"head": line, "old": [], "new": [], "tail": None}
            blocks.append(cur)
            mode = None
        elif line == "<<<":
            mode = "old"
        elif line == ">>>":
            mode = "new"
        elif cur is not None and mode:
            if line.startswith("{{+ ") and line.endswith("}}"):
                cur["tail"] = line
            else:
                cur[mode].append(line)
    for b in blocks:
        while b["new"] and b["new"][-1] == "":
            b["new"].pop()
    return blocks


def is_cont(line, rest):
    if not line.startswith(rest):
        return False
    body = line[len(rest):]
    if not body.strip() or body[0] == " ":
        return False
    return not OPENS_CM.match(body)


def main():
    src = parse_src(ORCH / "r22_spec_src.txt")
    out = parse_out(ORCH / "r22_spec.txt")
    subs = pass22.SUBS
    print(f"source blocks {len(src)}, output blocks {len(out)}, pass substitutions {len(subs)}")
    issues = 0
    for k, (s, o, sub) in enumerate(zip(src, out, subs)):
        kind = s["head"][0]
        const = s["head"][1]
        path = CONSTS[const]
        old_lines = (OLD_ROOT / path).read_text(encoding="utf-8").split("\n")
        new_text = (NEW_ROOT / path).read_text(encoding="utf-8")
        new_lines = new_text.split("\n")
        old_s = "\n".join(o["old"])
        # the old text verbatim and unique in the 1b79662c file
        whole_old = "\n".join(old_lines)
        if whole_old.count(old_s) != 1:
            print(f"[{k}] {const} old text occurs {whole_old.count(old_s)} times")
            issues += 1
        if sub[1] != old_s:
            print(f"[{k}] {const} pass old != spec old")
            issues += 1
        tag = f"[{k:2d}] {const:12s} {kind:8s}"
        if kind == "EXACT":
            print(f"{tag} copied; tail {o['tail']}")
            continue
        a = int(s["head"][2])
        start = whole_old[: whole_old.find(old_s)].count("\n") + 1
        end = start + len(o["old"]) - 1
        if start != a:
            print(f"{tag} starts at {start}, asked {a}")
            issues += 1
        if kind == "SUBLINES":
            exp = old_s
            for p_old, p_new in s["pairs"]:
                assert exp.count(p_old) == 1, (k, p_old)
                exp = exp.replace(p_old, p_new.replace("\\n", "\n"), 1)
            got = "\n".join(o["new"])
            ok = exp == got
            ind = []
            nl = o["new"]
            for j, ln in enumerate(nl):
                lead = len(ln) - len(ln.lstrip(" "))
                ind.append(lead)
            print(f"{tag} {start}-{end}: phrases only: {ok}; {len(o['old'])}->{len(nl)} lines; indents {ind}; widest {max(len(x) for x in nl)}")
            if not ok:
                issues += 1
            continue
        first, rest, width = prefix(s["head"][4]), prefix(s["head"][5]), int(s["head"][6])
        # old prefixes
        for j, ln in enumerate(o["old"]):
            want = first if j == 0 else rest
            if not ln.startswith(want) or (len(ln) > len(want) and ln[len(want)] == " " and want != "> "):
                print(f"{tag} old line {start + j} not prefixed {want!r}")
                issues += 1
        joined = " ".join([o["old"][0][len(first):].strip()] + [ln[len(rest):].strip() for ln in o["old"][1:]])
        exp = joined
        for p_old, p_new in s["pairs"]:
            if exp.count(p_old) != 1:
                print(f"{tag} pair occurs {exp.count(p_old)} times: {p_old[:60]!r}")
                issues += 1
            exp = exp.replace(p_old, p_new, 1)
        nl = o["new"]
        got = " ".join([nl[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in nl[1:]])
        words_ok = tokens(exp) == tokens(got)
        # shape
        shape = []
        if not nl[0].startswith(first):
            shape.append("first prefix")
        for j, ln in enumerate(nl[1:], 1):
            if not ln.startswith(rest) or ln[len(rest):][:1] in (" ", ""):
                shape.append(f"line {j} prefix")
            if OPENS_CM.match(ln[len(rest):]):
                shape.append(f"line {j} opens {ln[len(rest):][:12]!r}")
        if rest == "> " and any(ln.startswith(">  ") for ln in nl):
            shape.append("two spaces after >")
        odd_old = [j for j, ln in enumerate(o["old"]) if ln.count("`") % 2]
        odd_new = [j for j, ln in enumerate(nl) if ln.count("`") % 2]
        if odd_new:
            shape.append(f"odd backticks new {odd_new} (old {odd_old})")
        widest = max(len(x) for x in nl)
        over = [len(x) for x in nl if len(x) > width]
        # old lines that should never be rewrapped
        for j, ln in enumerate(o["old"][1:], 1):
            if OPENS_CM.match(ln[len(rest):]):
                shape.append(f"old line {start + j} is an opener")
        spans_over = [j for j, ln in enumerate(o["old"]) if any(len(t) > width - len(rest) for t in tokens(ln) if "`" in t)]
        # locate the new text in the frozen file
        new_s = "\n".join(nl)
        cnt = new_text.count(new_s)
        nstart = new_text[: new_text.find(new_s)].count("\n") + 1
        nend = nstart + len(nl) - 1
        # start seam
        seam = []
        if nstart > 1:
            prev = new_lines[nstart - 2]
            tok0 = tokens(got)[0]
            item = re.match(r"^ *(?:[-*+]|\d+[.)]) ", prev)
            same = (first == rest) and ((prev.startswith(rest) and prev[len(rest):].strip() and not (rest and prev[len(rest)] == " ")) or (item and len(item.group(0)) == len(rest)))
            if same and len(prev) + 1 + len(tok0) <= width:
                seam.append(f"START: :{nstart - 1} ({len(prev)}) could take {tok0!r}")
        # end seam
        if nend < len(new_lines):
            nxt = new_lines[nend]
            if is_cont(nxt, rest):
                t0 = tokens(nxt[len(rest):].strip())[0]
                if len(nl[-1]) + 1 + len(t0) <= width:
                    seam.append(f"END: last ({len(nl[-1])}) could take {t0!r} from :{nend + 1}")
        print(f"{tag} {start}-{end} -> frozen :{nstart}-{nend} (x{cnt}): words {words_ok}; widest {widest}{' OVER ' + str(over) if over else ''}; last {len(nl[-1])}; {'; '.join(shape) or 'shape ok'}{'; spans>w at ' + str(spans_over) if spans_over else ''}{'; ' + '; '.join(seam) if seam else ''}")
        if not words_ok:
            import difflib

            for d in difflib.unified_diff(tokens(exp), tokens(got), lineterm="", n=1):
                print(f"      {d}")
            issues += 1
        issues += bool(shape) + bool(seam) + (cnt != 1)
    print(f"issues: {issues}")


if __name__ == "__main__":
    main()
