# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/check_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: check every block of round 31's spec against 36f40700's files and the frozen pass.

For each of the 39 blocks of tmp/phase16-round31/orch/r31_spec.txt (copied here as r31_spec.txt), with the source
blocks of r31_spec_src.txt (copied) and the ranges printed in r31_build_stdout.txt (copied):

- the old lines equal the file's lines at the printed range (36f40700's copy under t36/), and occur once;
- the frozen pass's SUBS entry k (parsed by ast from t1067/util/ad-hoc/...) equals the block's old and new text;
- GROW: the joined old text with the block's phrase pairs applied equals the joined new text (prefixes stripped);
  every new line carries its prefix with no extra space, is within the width; no new continuation line opens a
  block; no old line inside the window (after its first) opens a block (a merge); any line with an odd number of
  backticks, old or new; for q windows, any old line whose prefix carried more than one space;
  window-start seam: the line before (same paragraph) could take the new first token;
  window-end seam: the line after (same paragraph) has a first token that would fit on the new last line, or the
  new last line is under 80% of the width while the paragraph goes on;
- SUBLINES: the old text with the pairs applied (\\n as a newline) equals the new; each inserted line's indent;
- windows that touch or overlap in one file.

Usage: python3 -B check_windows.py   (from this directory)
"""

import ast
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
T36 = HERE / "t36"
T1067 = HERE / "t1067"
D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "H_R25F": f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "H_R28RP": f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    "H_R29RP": f"{D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",
    "H_R29F": f"{D}/HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md",
    "H_R30RP": f"{D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
}
PASS = T1067 / "util/ad-hoc/2026-11-08_phase16_ledger_round31_corrections.py"
OPENS = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])")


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


def parse_spec(path):
    blocks, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment, "old": [], "new": [], "side": None, "tail": None}
            blocks.append(cur)
        elif cur is not None:
            if line == "<<<" and cur["side"] is None:
                cur["side"] = "old"
            elif line == ">>>" and cur["side"] == "old":
                cur["side"] = "new"
            elif cur["side"] == "new" and line.startswith("{{+ "):
                cur["tail"] = line
            elif cur["side"]:
                cur[cur["side"]].append(line)
    for b in blocks:
        while b["new"] and not b["new"][-1].strip():
            b["new"].pop()
    return blocks


def parse_src(path):
    blocks, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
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


def parse_stdout(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        m = re.match(r"^(\S+)\s+GROW (\d+)-(\d+) \(asked (\d+)\): .* stop: (.*)$", line)
        if m:
            out.append({"kind": "GROW", "const": m.group(1), "a": int(m.group(2)), "end": int(m.group(3)), "asked": int(m.group(4)), "stop": m.group(5)})
            continue
        m = re.match(r"^(\S+)\s+SUBLINES (\d+)-(\d+): ", line)
        if m:
            out.append({"kind": "SUBLINES", "const": m.group(1), "a": int(m.group(2)), "end": int(m.group(3))})
            continue
        m = re.match(r"^(\S+)\s+EXACT \(copied\)$", line)
        if m:
            out.append({"kind": "EXACT", "const": m.group(1)})
    return out


def pass_subs():
    tree = ast.parse(PASS.read_text(encoding="utf-8"))
    consts = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and isinstance(node.value, ast.Constant):
            consts[node.targets[0].id] = node.value.value
    subs = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "SUBS":
            subs = node.value
    out = []
    for elt in subs.elts:
        const = elt.elts[0].id
        old = elt.elts[1].value
        newnode = elt.elts[2]
        if isinstance(newnode, ast.BinOp):
            new = newnode.left.value
            tail = newnode.right.id
        else:
            new = newnode.value
            tail = None
        out.append({"const": const, "old": old, "new": new, "tail": tail})
    return out, consts


def joined(lines, first, rest):
    return " ".join([lines[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[1:]])


def main():
    spec = parse_spec(HERE / "r31_spec.txt")
    src = parse_src(HERE / "r31_spec_src.txt")
    printed = parse_stdout(HERE / "r31_build_stdout.txt")
    subs, consts = pass_subs()
    texts = {c: (T36 / p).read_text(encoding="utf-8") for c, p in FILES.items()}
    lines = {c: t.split("\n") for c, t in texts.items()}
    print(f"spec blocks {len(spec)}, src blocks {len(src)}, printed {len(printed)}, pass SUBS {len(subs)}")
    ranges = {}
    problems = 0
    for k, (sb, rb, pr, sub) in enumerate(zip(spec, src, printed, subs), 1):
        const = sb["head"][1]
        assert sb["head"][0] == "EXACT" and rb["head"][1] == const == pr["const"] == sub["const"], (k, const)
        L = lines[const]
        old_s, new_s = "\n".join(sb["old"]), "\n".join(sb["new"])
        notes = []
        # pass vs spec
        if sub["old"] != old_s:
            notes.append("PASS OLD != SPEC OLD")
        if sub["new"] != new_s:
            notes.append("PASS NEW != SPEC NEW")
        tail = sb["tail"][4:-2] if sb["tail"] else None
        if tail != sub["tail"]:
            notes.append(f"TAIL spec {tail} pass {sub['tail']}")
        cnt = texts[const].count(old_s)
        if cnt != 1:
            notes.append(f"old occurs {cnt} times in 36f40700's file")
        if pr["kind"] == "EXACT":
            pos = texts[const].find(old_s)
            a = texts[const][:pos].count("\n") + 1
            end = a + len(sb["old"]) - 1
        else:
            a, end = pr["a"], pr["end"]
        if L[a - 1:end] != sb["old"]:
            notes.append(f"OLD LINES != FILE {a}-{end}")
        ranges.setdefault(const, []).append((a, end, k, pr["kind"]))
        info = f"[{k:2d}] {const:12s} {pr['kind']:8s} {a}-{end}"
        if pr["kind"] == "GROW":
            first, rest, width = prefix(rb["head"][4]), prefix(rb["head"][5]), int(rb["head"][6])
            info += f" (asked {pr['asked']}, stop {pr['stop']}) first={rb['head'][4]} rest={rb['head'][5]} w={width}"
            jt = joined(sb["old"], first, rest)
            for o, n in rb["pairs"]:
                c = jt.count(o)
                if c != 1:
                    notes.append(f"pair occurs {c}: {o[:60]!r}")
                jt = jt.replace(o, n, 1)
            jn = joined(sb["new"], first, rest)
            if jt != jn:
                notes.append("JOINED OLD+PAIRS != JOINED NEW")
                # locate first difference
                i = next((i for i in range(min(len(jt), len(jn))) if jt[i] != jn[i]), min(len(jt), len(jn)))
                notes.append(f"  first diff at {i}: old+pairs {jt[i-40:i+40]!r} / new {jn[i-40:i+40]!r}")
            # new lines: prefixes, width
            for i, ln in enumerate(sb["new"]):
                want = first if i == 0 else rest
                if not ln.startswith(want):
                    notes.append(f"new line {i+1} lacks prefix {want!r}")
                elif len(ln) > len(want) and ln[len(want)] == " ":
                    notes.append(f"new line {i+1} has extra space after prefix")
                if len(ln) > width:
                    notes.append(f"new line {i+1} over width: {len(ln)}")
                if i > 0 and OPENS.match(ln[len(rest):]):
                    notes.append(f"new line {i+1} opens a block: {ln[:40]!r}")
                if ln.count("`") % 2:
                    notes.append(f"new line {i+1} odd backticks")
            # old lines: inside-window block openers, extra spaces after > , odd backticks
            for i, ln in enumerate(sb["old"]):
                want = first if i == 0 else rest
                body = ln[len(want):]
                if i > 0 and OPENS.match(body):
                    notes.append(f"OLD line {a+i} inside the window opens a block (merged): {ln[:50]!r}")
                if want == "> " and body.startswith(" "):
                    notes.append(f"OLD q line {a+i} has >1 space after '>' (normalised by the rewrap)")
                if ln.count("`") % 2:
                    notes.append(f"old line {a+i} odd backticks (pre-existing)")
            # window-start seam
            if a > 1:
                prev = L[a - 2]
                tok0 = tokens(jn)[0]
                same = prev.startswith(rest) and prev[len(rest):].strip() and not prev[len(rest):].startswith(" ") if rest else bool(prev.strip())
                if first != rest:
                    same = False
                if same and len(prev) + 1 + len(tok0) <= width:
                    notes.append(f"START SEAM: line {a-1} ({len(prev)}) could take {tok0!r}")
                info += f" | prev({a-1}) len {len(prev)}{' same-para' if same else ''}"
            # window-end seam
            if end < len(L):
                nxt = L[end]
                body = nxt[len(rest):] if nxt.startswith(rest) else None
                cont = body is not None and body.strip() and body[0] != " " and not OPENS.match(body) and not (not rest and body.startswith("#"))
                last = sb["new"][-1]
                if cont:
                    t0 = tokens(body.strip())[0]
                    fits = len(last) + 1 + len(t0) <= width
                    if fits:
                        notes.append(f"END SEAM: next line {end+1}'s first token {t0!r} fits on new last ({len(last)})")
                    if len(last) < 0.8 * width:
                        notes.append(f"END SHORT: new last {len(last)} < 80% of {width} while paragraph goes on")
                    info += f" | next({end+1}) continues; new last {len(last)} + {len(t0)}"
                else:
                    info += f" | next({end+1}) ends paragraph: {nxt[:30]!r}; new last {len(last)}"
        elif pr["kind"] == "SUBLINES":
            t = old_s
            for o, n in rb["pairs"]:
                c = t.count(o)
                if c != 1:
                    notes.append(f"pair occurs {c}: {o[:60]!r}")
                t = t.replace(o, n.replace("\\n", "\n"), 1)
            if t != new_s:
                notes.append("SUBLINES OLD+PAIRS != NEW")
            # indent of each new line vs its neighbours
            for i, ln in enumerate(sb["new"]):
                ind = len(ln) - len(ln.lstrip(" "))
                info += f" | new{i+1}: ind {ind} len {len(ln)}"
                if ln.count("`") % 2:
                    notes.append(f"new line {i+1} odd backticks")
        else:
            info += f" (copied EXACT; old == new: {sb['old'] == sb['new']}, tail {sb['tail']})"
        print(info)
        for n in notes:
            print("     ", n)
            if not n.startswith("old line") and not n.startswith("  "):
                problems += 1
    print()
    print("Windows per file (a-end), touching/overlapping:")
    for const, rs in ranges.items():
        rs.sort()
        print(f"  {const:12s} " + ", ".join(f"{a}-{e}[{k}]" for a, e, k, _ in rs))
        for (a1, e1, k1, _), (a2, e2, k2, _) in zip(rs, rs[1:]):
            if e1 + 1 >= a2:
                print(f"     TOUCH/OVERLAP: [{k1}] {a1}-{e1} and [{k2}] {a2}-{e2}")
            elif a2 - e1 <= 2:
                print(f"     one line apart: [{k1}] {a1}-{e1} and [{k2}] {a2}-{e2} (line {e1+1}: {lines[const][e1][:60]!r})")
    print(f"\nproblems flagged: {problems}")
    print("consts in pass:", sorted(consts))


if __name__ == "__main__":
    sys.exit(main())
