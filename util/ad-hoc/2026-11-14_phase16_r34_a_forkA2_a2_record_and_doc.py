#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA2/a2_record_and_doc.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A2: the pre-launch pass's record and docstring, as frozen at 1e5ac104, against their filled sources.

Checks, with a wrap written here (greedy, code spans whole):
1. the ledger's record lines (found between the EXACT block's four lines and the blank line before the next
   heading) equal in/r34_pre_record_wrapped.txt, and each item re-wrapped from in/r34_pre_record_src_filled.txt at 118
   gives the same lines, so no figure was filled after the wrap;
2. the pass's R34_PRE_RECORD constant is a newline plus that record, and the EXACT substitution's new text is its old
   text plus the constant;
3. the pass's docstring equals in/r34_pre_doc_wrapped.txt, and each paragraph re-wrapped from
   in/r34_pre_doc_src_filled.txt at 118 gives the same lines;
4. no @@NAME@@ placeholder is left in the pass or in the four files at 1e5ac104;
5. the record's shape: indents, item markers, widths, backtick parity.
"""
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = HERE.parent / "ref_1e5a"
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
PASS = "util/ad-hoc/2026-11-13_phase16_ledger_round34_prelaunch_corrections.py"


def toks(text):
    out, cur, span = [], "", False
    for ch in text:
        if ch == "`":
            span = not span
        if ch == " " and not span:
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
    for t in toks(text):
        if not empty and len(cur) + 1 + len(t) > width:
            lines.append(cur)
            cur = rest + t
        else:
            cur = cur + t if empty else cur + " " + t
        empty = False
    lines.append(cur)
    return lines


def pre(tok):
    return "> " if tok == "q" else " " * int(tok)


def main():
    ledger = (REF / LEDGER).read_text(encoding="utf-8").split("\n")
    a = next(i for i, ln in enumerate(ledger) if ln.startswith("- **Round 34's pre-launch pass (2026-11-13)**"))
    b = a
    while ledger[b + 1] != "":
        b += 1
    record = ledger[a:b + 1]
    print(f"1. record at 1e5ac104: lines {a + 1}-{b + 1}, {len(record)} lines; next lines: {ledger[b + 1]!r}, {ledger[b + 2]!r}")
    kept = (HERE / "in" / "r34_pre_record_wrapped.txt").read_text(encoding="utf-8")
    print("   equals in/r34_pre_record_wrapped.txt (one trailing newline dropped):", "\n".join(record) + "\n" == kept)
    out = []
    for raw in (HERE / "in" / "r34_pre_record_src_filled.txt").read_text(encoding="utf-8").split("\n"):
        if not raw:
            continue
        key, _, text = raw.partition("|")
        if key == "=":
            out.append(text)
            continue
        n = int(key)
        out += wrap(text.strip(), 118, " " * n, " " * (n + 2))
    print("   re-wrapped from the filled source at 118 gives the same lines:", out == record, len(out))
    if out != record:
        for i, (x, y) in enumerate(zip(out, record)):
            if x != y:
                print("   first difference at record line", i + 1, repr(x[:80]), repr(y[:80]))
                break

    spec = importlib.util.spec_from_file_location("pass_r34_pre", REF / PASS)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    print("2. R34_PRE_RECORD == newline + record:", mod.R34_PRE_RECORD == "\n" + "\n".join(record))
    ex = [(p, o, n) for p, o, n in mod.SUBS if n.endswith(mod.R34_PRE_RECORD)]
    print("   substitutions whose new text ends with the record:", len(ex), "; its new == old + record:", ex[0][2] == ex[0][1] + mod.R34_PRE_RECORD, "; old lines:", ex[0][1].count("\n") + 1)
    print("   SUBS:", len(mod.SUBS), "files:", sorted({p for p, _o, _n in mod.SUBS}))

    doc = mod.__doc__
    kept_doc = (HERE / "in" / "r34_pre_doc_wrapped.txt").read_text(encoding="utf-8")
    print("3. docstring: lines", doc.count("\n"), "; kept wrapped text is inside the docstring:", kept_doc.rstrip("\n") in doc, "; equal but for the quotes' edges:", doc.strip("\n") == kept_doc.strip("\n"))
    out = []
    for raw in (HERE / "in" / "r34_pre_doc_src_filled.txt").read_text(encoding="utf-8").split("\n"):
        if raw.startswith("=|"):
            out.append(raw[2:])
        elif raw:
            first, rest, text = raw.split("|", 2)
            out += wrap(text.strip(), 118, pre(first), pre(rest))
    print("   re-wrapped from the filled source at 118 equals the kept wrapped text:", "\n".join(out) + "\n" == kept_doc, len(out))
    print("   docstring widest line:", max(len(x) for x in doc.split("\n")))

    print("4. placeholders left (@@NAME@@):")
    for rel in [PASS, LEDGER, "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md", "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md", "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"]:
        text = (REF / rel).read_text(encoding="utf-8")
        hits = sorted(set(re.findall(r"@@[A-Z][A-Z0-9_]*@@", text)))
        print("   ", rel.rsplit("/", 1)[-1][:60], hits)

    print("5. record shape:")
    indents = {}
    bad = []
    cur_item_indent = None
    for i, ln in enumerate(record, 1):
        ind = len(ln) - len(ln.lstrip(" "))
        body = ln[ind:]
        is_item = body.startswith("- ")
        indents[(ind, is_item)] = indents.get((ind, is_item), 0) + 1
        if len(ln) > 118:
            bad.append((i, "over 118"))
        if ln.count("`") % 2:
            bad.append((i, "odd backticks"))
        if ln != ln.rstrip():
            bad.append((i, "trailing space"))
        if is_item:
            cur_item_indent = ind
        elif ind != cur_item_indent + 2:
            bad.append((i, f"continuation indent {ind} under an item at {cur_item_indent}"))
        if not is_item and re.match(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])", body):
            bad.append((i, "continuation line opens a block"))
    print("   (indent, opens an item): count ->", dict(sorted(indents.items())))
    print("   problems:", bad)
    return 0


if __name__ == "__main__":
    sys.exit(main())
