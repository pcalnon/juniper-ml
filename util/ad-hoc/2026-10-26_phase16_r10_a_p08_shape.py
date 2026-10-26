#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10A (replay and re-derivation of round 9's pass, records, probes and docstring changes) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R10A probe: shape of the 8 files round 9's pass touches, at 0f552d03 (frozen0f/) against 76d5f2c7
(replay76.tar's extraction is now the replayed copy, so the before-state is re-read from replay76.tar).

1. Every markdown table: the cell count of each row against its header's, counted the GFM way (split on unescaped
   pipes, inline code included) and also with pipes inside backtick spans ignored.
2. Every line the pass added (in 0f552d03's copy, not in 76d5f2c7's, by difflib) longer than 512 characters.
3. Fenced-code balance in each file, before and after."""
import difflib
import re
import sys
import tarfile
from pathlib import Path

S = Path(__file__).resolve().parent
FILES = [
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-round6-next.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round8-next.md",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
]


def cells_gfm(row):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def cells_code_aware(row):
    s = re.sub(r"`[^`]*`", "X", row.strip())
    return cells_gfm(s)


def tables(lines):
    out, cur, in_fence = [], [], False
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("```"):
            in_fence = not in_fence
        if not in_fence and ln.lstrip().startswith("|"):
            cur.append((i, ln))
        else:
            if cur:
                out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def main():
    before = {}
    with tarfile.open(S / "replay76.tar") as t:
        for m in t.getmembers():
            if m.isfile():
                before[m.name] = t.extractfile(m).read().decode("utf-8")
    for rel in FILES:
        after = (S / "frozen0f" / rel).read_text(encoding="utf-8")
        al = after.splitlines()
        bad_gfm, bad_code, ntab, nrows = [], [], 0, 0
        for tab in tables(al):
            ntab += 1
            h_g, h_c = cells_gfm(tab[0][1]), cells_code_aware(tab[0][1])
            for i, row in tab:
                nrows += 1
                if cells_gfm(row) != h_g:
                    bad_gfm.append((i, cells_gfm(row), h_g))
                if cells_code_aware(row) != h_c:
                    bad_code.append((i, cells_code_aware(row), h_c))
        bl = before[rel].splitlines()
        added = [ln for d in difflib.ndiff(bl, al) if d.startswith("+ ") for ln in [d[2:]]]
        long_added = [(len(x), x[:80]) for x in added if len(x) > 512]
        fences_b = sum(1 for x in bl if x.lstrip().startswith("```"))
        fences_a = sum(1 for x in al if x.lstrip().startswith("```"))
        longest_added = max((len(x) for x in added), default=0)
        print(f"{Path(rel).name}: tables {ntab}, rows {nrows}; rows off-header GFM {len(bad_gfm)} {bad_gfm[:4]}; "
              f"code-aware {len(bad_code)} {bad_code[:4]}; added lines {len(added)}, longest {longest_added}, >512: {long_added}; "
              f"fences {fences_b}->{fences_a}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
