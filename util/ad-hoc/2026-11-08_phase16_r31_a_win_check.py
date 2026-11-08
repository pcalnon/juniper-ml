#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'win_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: b -> _b, rk -> _rk.
"""Check every block of round 30's spec against 63129d40's files (buildroot/) and the frozen files (frozen/):

- the old text occurs once, at the lines the build printed (GROW: asked start, grown end);
- GROW: every old line has the window's prefix (first line ``indent``, the rest ``rest``) and no old continuation
  line opens a block (list item, heading, table row, quote, fence, HTML); the new lines keep the prefixes, fit the
  width, open no block on a continuation line, and split no code span (odd backticks) unless the old did;
- the words: the old text joined, the block's phrase pairs applied once each, equals the new text joined, word for
  word (so a rewrap moved only the pairs' words); the changed words are listed;
- SUBLINES: the old lines with the pairs applied in place (a ``\\n`` starting a line) equal the new lines;
- the stop: for a GROW window the next line of the 63129d40 file, and whether its first token would have fit;
- seams in the frozen file: the new text located there, the line before its first line and after its last line, and
  whether the neighbouring line is a continuation whose first token fits (a short line where the next text fits);
- touching windows: two blocks in one file whose 63129d40 ranges are adjacent or overlap.

Run from this lane's scratch directory: python3 win_check.py > win_check.txt
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORCH = HERE.parent.parent / "phase16-round30/orch"
D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_R25F": f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "H_R28RP": f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    "H_R29RP": f"{D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",
}
OPEN = re.compile(r"([-*+] |#{1,6}( |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/])")


def prefix(tok):
    return "> " if tok == "q" else " " * int(tok)


def parse(path):
    blocks, cur = [], None
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment.strip(), "body": []}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(line)
    return blocks


def pairs_of(body):
    out = []
    for line in body:
        if line.startswith("<<< "):
            out.append([line[4:], None])
        elif line.startswith(">>> "):
            out[-1][1] = line[4:]
    return out


def tokens(text):
    """Whitespace tokens, a code span (and the punctuation touching it) one token."""
    toks, cur, inside = [], "", False
    for ch in text:
        if ch == "`":
            inside = not inside
            cur += ch
        elif ch == " " and not inside:
            if cur:
                toks.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        toks.append(cur)
    return toks


def strip_prefix(line, pre):
    if pre == "> ":
        return re.sub(r"^>\s*", "", line).strip()
    return line[len(pre):].strip() if line.startswith(pre) else line.strip()


def is_cont(line, pre):
    """A line that continues a paragraph whose continuation prefix is ``pre``."""
    if not line.strip():
        return False
    if pre == "> ":
        if not line.startswith(">"):
            return False
        body = re.sub(r"^>\s?", "", line)
        return bool(body.strip()) and not body.startswith(" ") and not OPEN.match(body)
    if not line.startswith(pre) or (len(line) > len(pre) and line[len(pre)] == " "):
        return False
    return not OPEN.match(line[len(pre):])


def build_ranges(stdout):
    out = []
    for ln in stdout.split("\n"):
        m = re.match(r"(\S+)\s+(GROW|SUBLINES) (\d+)-(\d+)(?: \(asked (\d+)\))?:.*?(?:stop: (.*))?$", ln)
        if m:
            out.append((m.group(1), m.group(2), int(m.group(3)), int(m.group(4)), m.group(6)))
    return out


def main():
    src = parse(ORCH / "r30_spec_src.txt")
    spec = parse(ORCH / "r30_spec.txt")
    ranges = build_ranges((ORCH / "r30_build_stdout.txt").read_text(encoding="utf-8"))
    base = {c: (HERE / "buildroot" / p).read_text(encoding="utf-8") for c, p in FILES.items()}
    froz = {c: (HERE / "frozen" / p).read_text(encoding="utf-8") for c, p in FILES.items()}
    assert len(src) == len(spec) == 33, (len(src), len(spec))
    ri = 0
    spans = {}
    problems = 0
    for k, (s, e) in enumerate(zip(src, spec)):
        kind, const = s["head"][0], s["head"][1]
        body = e["body"]
        while body and not body[-1].strip():
            body.pop()
        i, j = body.index("<<<"), body.index(">>>")
        old = "\n".join(body[i + 1:j])
        new_lines = body[j + 1:]
        tail = new_lines.pop()[4:-2] if new_lines and new_lines[-1].startswith("{{+ ") else ""
        new = "\n".join(new_lines)
        text = base[const]
        idx = text.find(old)
        start = text[:idx].count("\n") + 1
        end = start + old.count("\n")
        lines = text.split("\n")
        flines = froz[const].split("\n")
        tag = f"[{k:2d}] {const} {kind} {start}-{end}"
        notes = []
        if text.count(old) != 1:
            notes.append(f"OLD occurs {text.count(old)} times")
        if kind in ("GROW", "SUBLINES"):
            rc, _rk, ra, rb, stop = ranges[ri]
            ri += 1
            if (rc, ra, rb) != (const, start, end):
                notes.append(f"RANGE mismatch with build stdout {rc} {ra}-{rb}")
        else:
            stop = None
        pairs = pairs_of(s["body"]) if kind != "EXACT" else []
        old_l, new_l = old.split("\n"), new.split("\n")
        if kind == "GROW":
            a, _b, ind, rest, width = int(s["head"][2]), int(s["head"][3]), prefix(s["head"][4]), prefix(s["head"][5]), int(s["head"][6])
            if a != start:
                notes.append(f"START {start} != asked {a}")
            for n, ln in enumerate(old_l):
                pre = ind if n == 0 else rest
                if pre == "> ":
                    if not ln.startswith(">"):
                        notes.append(f"OLD line {start + n} lacks '>'")
                elif not ln.startswith(pre) or (len(ln) > len(pre) and ln[len(pre)] == " "):
                    notes.append(f"OLD line {start + n} not prefixed {len(pre)}")
                if n and not is_cont(ln, rest):
                    notes.append(f"OLD line {start + n} opens a block or is blank: {ln[:60]!r}")
            for n, ln in enumerate(new_l):
                pre = ind if n == 0 else rest
                if not ln.startswith(pre) or (pre != "> " and len(ln) > len(pre) and ln[len(pre)] == " "):
                    notes.append(f"NEW line {n} prefix wrong: {ln[:40]!r}")
                if pre == "> " and ln.startswith(">  "):
                    notes.append(f"NEW line {n} two spaces after '>'")
                if len(ln) > width:
                    notes.append(f"NEW line {n} over {width}: {len(ln)}")
                if n and not is_cont(ln, rest):
                    notes.append(f"NEW line {n} opens a block: {ln[:60]!r}")
            old_odd = any(ln.count("`") % 2 for ln in old_l)
            odd_new = [n for n, ln in enumerate(new_l) if ln.count("`") % 2]
            if odd_new and not old_odd:
                notes.append(f"NEW odd backticks at {odd_new}")
            elif odd_new:
                notes.append(f"(old had odd backticks; new odd at {odd_new})")
            joined_old = " ".join(strip_prefix(ln, ind if n == 0 else rest) for n, ln in enumerate(old_l))
            for po, pn in pairs:
                if joined_old.count(po) != 1:
                    notes.append(f"PAIR occurs {joined_old.count(po)}: {po[:60]!r}")
                joined_old = joined_old.replace(po, pn, 1)
            joined_new = " ".join(strip_prefix(ln, ind if n == 0 else rest) for n, ln in enumerate(new_l))
            if joined_old.split() != joined_new.split():
                notes.append("WORDS differ from old + pairs")
            # the stop, at 63129d40
            nxt = lines[end] if end < len(lines) else ""
            cont = is_cont(nxt, rest)
            first_tok = tokens(strip_prefix(nxt, rest))[0] if cont else ""
            fits = cont and len(new_l[-1]) + 1 + len(first_tok) <= width
            notes.append(f"stop={stop!r}; last={len(new_l[-1])}/{width} ({len(new_l[-1]) / width:.0%}); next line {end + 1} cont={cont} first token {first_tok[:30]!r} fits={fits}")
            # window-start seam at 63129d40
            if start > 1:
                prev = lines[start - 2]
                is_first_cont = start > 1 and is_cont(old_l[0], ind) and prev.strip() != "" and (prev.startswith(ind) or prev.startswith(rest) or ind == "> ")
                if is_first_cont:
                    tok0 = tokens(strip_prefix(new_l[0], ind))[0]
                    if len(prev) + 1 + len(tok0) <= width:
                        notes.append(f"START SEAM: line {start - 1} ({len(prev)}) could take {tok0[:30]!r}")
        elif kind == "SUBLINES":
            cur = old
            for po, pn in pairs:
                if cur.count(po) != 1:
                    notes.append(f"PAIR occurs {cur.count(po)}: {po[:60]!r}")
                cur = cur.replace(po, pn.replace("\\n", "\n"), 1)
            if cur != new:
                notes.append("SUBLINES result differs from new")
            # indentation of inserted lines vs neighbours
            ind_new = [len(ln) - len(ln.lstrip(" ")) for ln in new_l]
            notes.append(f"new line indents {ind_new}; old line indents {[len(ln) - len(ln.lstrip(' ')) for ln in old_l]}")
        # locate the new text in the frozen file and check seams there
        full_new = new
        fidx = froz[const].find(full_new)
        if froz[const].count(full_new) != 1:
            notes.append(f"NEW occurs {froz[const].count(full_new)} times in the frozen file")
        else:
            fs = froz[const][:fidx].count("\n") + 1
            fe = fs + full_new.count("\n")
            notes.append(f"frozen {fs}-{fe}")
            if kind == "GROW":
                rest = prefix(s["head"][5])
                ind = prefix(s["head"][4])
                width = int(s["head"][6])
                after = flines[fe] if fe < len(flines) else ""
                if not tail and is_cont(after, rest):
                    tok = tokens(strip_prefix(after, rest))[0]
                    if len(flines[fe - 1]) + 1 + len(tok) <= width:
                        notes.append(f"END SEAM in frozen: line {fe} ({len(flines[fe - 1])}) could take {tok[:30]!r} from {fe + 1}")
                before = flines[fs - 2] if fs > 1 else ""
                if is_cont(flines[fs - 1], ind) and before.strip() and not before.startswith("@@"):
                    tok0 = tokens(strip_prefix(flines[fs - 1], ind))[0]
                    if len(before) + 1 + len(tok0) <= width and (is_cont(before, rest) or before.startswith(rest)):
                        notes.append(f"START SEAM in frozen: line {fs - 1} ({len(before)}) could take {tok0[:30]!r}")
        spans.setdefault(const, []).append((start, end, k))
        print(tag + (f" + {tail}" if tail else ""))
        for n in notes:
            print("     ", n)
            if n.split()[0] in ("OLD", "RANGE", "START", "NEW", "PAIR", "WORDS", "SUBLINES", "END"):
                problems += 1
    print("touching or overlapping blocks (63129d40 ranges):")
    for const, lst in spans.items():
        lst.sort()
        for (a1, b1, k1), (a2, b2, k2) in zip(lst, lst[1:]):
            if a2 <= b1 + 1:
                print(f"  {const}: [{k1}] {a1}-{b1} and [{k2}] {a2}-{b2}")
    print(f"flagged notes: {problems}")


if __name__ == "__main__":
    sys.exit(main())
