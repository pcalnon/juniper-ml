#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkN/banner_repro.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork N (Lane 16P-R34A): reproduce round 33's six banners by the builder's rule, reading only.

For each of the six handoffs at 4963cb52 (the lane's ref_4963/ extraction): take the banner (the run of lines from
line 3 that begin with ">"), check each line begins "> " with one space after ">" and no second, join it as the
builder joins a window (text after the prefix, stripped, one space between), wrap it again with the builder's own
wrap() at 117 with "> " before every line (retried 1 to 10 narrower while a continuation line would open a block,
by the builder's opens(), as the banner tool does) and compare line by line. Also: line 1 a title, line 2 blank, the
line after the banner blank, and the line after that beginning "**Written**".

For r33rp also: fill tmp/phase16-round33/orch/banner_r33rp_src.txt as the banner tool does (every @@KEY@@ replaced;
whitespace runs collapsed to one space; stripped) with FINALT, NPR and N2360 from r33_fill_values_final.json, wrap,
and compare with the frozen banner, with the kept banner_r33rp_filled.txt and banner_r33rp_q.txt; and compare the
frozen file with its kept pre-banner copy: rows[:2] + banner + [""] + rows[2:].

The builder is imported from a scratch copy of the archived round-33 builder (forkN/tools/r33_spec_build.py, copied
from ref_4963/util/ad-hoc/2026-11-09_phase16_r33_o_r33_spec_build.py); it is never run.

usage: banner_repro.py <ref_4963 root> <tmp/phase16-round33/orch dir>
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("b33", here / "tools" / "r33_spec_build.py")
b33 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b33)

WIDTH = 117
D = "prompts/thread-handoff_automated-prompts"
HANDOFFS = {
    "r30rp": "HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
    "r30f": "HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "r31rp": "HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
    "r31f": "HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    "r32rp": "HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",
    "r33rp": "HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",
}


def wrap(text):
    for w in range(WIDTH, WIDTH - 11, -1):
        out = b33.wrap(text, w, "> ", "> ")
        openers = [ln for ln in out[1:] if b33.opens(ln[2:], "> ")]
        if not openers:
            return w, out
    raise SystemExit("no width wraps without opening a block")


def banner_of(rows):
    end = 2
    while end < len(rows) and rows[end].startswith(">"):
        end += 1
    return rows[2:end], end  # end = index of the first line after the banner


def main():
    root, orch = Path(sys.argv[1]), Path(sys.argv[2])
    for key, name in HANDOFFS.items():
        rows = (root / D / name).read_text(encoding="utf-8").split("\n")
        ban, end = banner_of(rows)
        ok_prefix = all(ln.startswith("> ") and not ln.startswith(">  ") for ln in ban)
        text = " ".join(ln[2:].strip() for ln in ban)
        w, out = wrap(text)
        same = out == ban
        first_diff = next((i for i, (a, b) in enumerate(zip(out, ban)) if a != b), None)
        print(f"{key}: banner lines 3-{end} ({len(ban)} lines), widest {max(map(len, ban))}, last {len(ban[-1])}; "
              f"prefix '> ' with one space on every line: {ok_prefix}; rewrap at {w}: {'IDENTICAL' if same else 'DIFFERS'}"
              f"{'' if same else f' (first differing banner line {first_diff + 3 if first_diff is not None else None}; {len(out)} vs {len(ban)} lines)'}")
        print(f"   line 1 title: {rows[0].startswith('# ')}; line 2 blank: {rows[1] == ''}; starts '> **SUPERSEDED**': {ban[0].startswith('> **SUPERSEDED**')}; "
              f"line {end + 1} blank: {rows[end] == ''}; line {end + 2} begins '**Written**': {rows[end + 1].startswith('**Written**')}")
        # at 117, would any narrower retry have been needed?
        out117 = b33.wrap(text, WIDTH, "> ", "> ")
        op117 = [ln[:40] for ln in out117[1:] if b33.opens(ln[2:], "> ")]
        print(f"   openers at 117: {op117}")
        if key == "r33rp":
            src = (orch / "banner_r33rp_src.txt").read_text(encoding="utf-8")
            vals = json.loads((orch / "r33_fill_values_final.json").read_text(encoding="utf-8"))
            keys = sorted(set(re.findall(r"@@([A-Z0-9]+)@@", src)))
            print(f"   source placeholders: {keys}; values: " + ", ".join(f"{k}={vals[k]!r}" for k in keys))
            for k in keys:
                src = src.replace(f"@@{k}@@", str(vals[k]))
            filled = re.sub(r"\s+", " ", src).strip()
            w2, out2 = wrap(filled)
            kept_filled = (orch / "banner_r33rp_filled.txt").read_text(encoding="utf-8")
            kept_q = (orch / "banner_r33rp_q.txt").read_text(encoding="utf-8")
            print(f"   filled source == kept banner_r33rp_filled.txt: {filled + chr(10) == kept_filled}; wrapped at {w2} ({len(out2)} lines) == frozen banner: {out2 == ban}; "
                  f"== kept banner_r33rp_q.txt: {chr(10).join(out2) + chr(10) == kept_q}")
            before = (orch / "r33rp_before_banner.md").read_text(encoding="utf-8")
            brows = before.split("\n")
            rebuilt = "\n".join(brows[:2] + out2 + [""] + brows[2:])
            frozen = (root / D / name).read_text(encoding="utf-8")
            print(f"   frozen r33rp == pre-banner copy with the banner and one blank line inserted at line 3: {rebuilt == frozen}")
            print(f"   pre-banner copy: {len(brows)} rows (split), frozen: {len(rows)} rows; difference {len(rows) - len(brows)} = banner {len(ban)} + 1 blank: {len(rows) - len(brows) == len(ban) + 1}")
            # and the other way: the frozen file with lines 3..end+1 removed equals the pre-banner copy
            stripped = "\n".join(rows[:2] + rows[end + 1:])
            print(f"   frozen with banner and the blank after it removed == pre-banner copy: {stripped == before}")


if __name__ == "__main__":
    main()
