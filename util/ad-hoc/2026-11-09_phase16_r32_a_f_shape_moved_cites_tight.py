# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/moved_cites_tight.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Undated cites, anywhere in the living documents and the phase's handoffs, into lines round 31's pass moved
(Lane 16P-R32A fork, item 7 (4)).

Usage: python3 -B moved_cites.py <36f40700 tree> <1067347f tree> <handoffs dir at 1067347f> <out>

For each file the pass changed, a line number n is MOVED when line n at 36f40700 differs from line n at 1067347f (the
pass shifted or rewrote it). Scans the five living documents and every canopy-phase16 / canopy-consolidated handoff
at 1067347f for backticked cites ``:n`` / ``:n-m``, attributes each to a target file by the nearest file alias named in
the 300 characters before it (or, inside a handoff with no alias, to that handoff itself), and prints each cite whose
target is a changed file, whose first line is MOVED, and that is not followed within 40 characters by ``at `<sha>```.
Context is printed for manual judgement; whether the cite was written before or after the pass, and what it names,
is decided by hand.
"""

import re
import sys
from pathlib import Path

D = "prompts/thread-handoff_automated-prompts/"
CHANGED = {
    "h1025": D + "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "ledger": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "parent": D + "HANDOFF_2026-10-03_canopy-consolidated.md",
    "prdraft": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "archive": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "r25f": D + "HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "r28rp": D + "HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    "r29rp": D + "HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",
    "r29f": D + "HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md",
    "r30rp": D + "HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
}
ALIASES = [
    ("h1025", r"h1025|HANDOFF_2026-10-25_canopy-phase16-linux-host-checks"),
    ("ledger", r"the ledger|JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE|Consensus record|item 3[5-7]"),
    ("parent", r"the parent|HANDOFF_2026-10-03_canopy-consolidated|O13|C6"),
    ("prdraft", r"PR body draft|phase16_pr_body_draft"),
    ("archive", r"archive record|probe_archive_runs"),
    ("r25f", r"round-25 frozen|round25-frozen-round26"),
    ("r28rp", r"round-28 reports-in|round28-reports-in"),
    ("r29rp", r"round-29 reports-in|round29-reports-in"),
    ("r29f", r"round-29 frozen|round29-frozen-round30"),
    ("r30rp", r"round-30 reports-in|round30-reports-in"),
    ("OTHER", r"\.py\b|\.bash\b|\.yml\b|REFERENCE\.md|AGENTS\.md|CHANGELOG\.md|plan\b|transcript|report archive|brief"),
]
CITE = re.compile(r"`:(\d{1,5})(?:-(\d{1,5}))?`")
SHA_AFTER = re.compile(r"^[^`]{0,12}(?:at|there|,)\s*`?[0-9a-f]{8}")


def main():
    old_root, new_root, hdir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    moved = {}
    for k, p in CHANGED.items():
        a = (old_root / p).read_text(encoding="utf-8").split("\n")
        b = (new_root / p).read_text(encoding="utf-8").split("\n")
        moved[k] = {n for n in range(1, len(a) + 1) if n > len(b) or a[n - 1] != b[n - 1]}
    sources = [CHANGED[k] for k in ("h1025", "ledger", "parent", "prdraft", "archive")]
    sources += [D + f.name for f in sorted((hdir / D).glob("HANDOFF_*.md")) if re.search(r"canopy-phase16|canopy-consolidated", f.name)]
    seen = set()
    lines_out = []
    for src in sources:
        if src in seen:
            continue
        seen.add(src)
        path = (new_root / src) if (new_root / src).exists() else (hdir / src)
        text = path.read_text(encoding="utf-8")
        self_key = next((k for k, p in CHANGED.items() if p == src), None)
        for m in CITE.finditer(text):
            n = int(m.group(1))
            before = text[max(0, m.start() - 90) : m.start()]
            best, pos = None, -1
            for key, pat in ALIASES:
                for mm in re.finditer(pat, before):
                    if mm.start() > pos:
                        best, pos = key, mm.start()
            target = best if best else (self_key or "SELF?")
            if target not in moved:
                continue
            if n not in moved[target]:
                continue
            after = text[m.end() : m.end() + 40]
            if SHA_AFTER.match(after) or re.match(r"^[^`]{0,40}at `[0-9a-f]{8}`", after):
                continue
            line_no = text.count("\n", 0, m.start()) + 1
            ctx = (before[-160:] + "<<" + m.group(0) + ">>" + text[m.end() : m.end() + 60]).replace("\n", " ")
            lines_out.append(f"{Path(src).name}:{line_no} -> {target} {m.group(0)} | {ctx}")
    out.write_text("\n".join(lines_out) + "\n", encoding="utf-8")
    print(f"{len(lines_out)} candidate undated cites into moved lines; written to {out}")


if __name__ == "__main__":
    main()
