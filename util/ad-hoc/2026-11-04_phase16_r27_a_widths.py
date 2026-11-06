# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: widths and backtick parity of every line a -U0 diff adds.

Reports added lines over 512 anywhere, over 118 in the ledger, h1025 or the archive record, over 140 in the parent,
and, for Markdown files, added lines outside fences (fence state taken from the whole new file) whose backtick count
is odd. Usage: python3 widths.py <diff -U0> <root of the new tree's files>
"""
import re
import sys
from pathlib import Path

W118 = (
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
)
W140 = ("prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",)


def main():
    root = Path(sys.argv[2])
    added = {}
    cur, n = None, 0
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"):
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
            continue
        m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
        if m:
            n = int(m.group(1))
            continue
        if cur and line.startswith("+") and not line.startswith("+++"):
            added.setdefault(cur, []).append((n, line[1:]))
            n += 1
    total = sum(len(v) for v in added.values())
    print(f"{total} added lines in {len(added)} files")
    for path, lines in sorted(added.items()):
        limit = 118 if path in W118 else 140 if path in W140 else 512
        for k, t in lines:
            if len(t) > limit or len(t) > 512:
                print(f"OVER {path}:{k} {len(t)} (limit {min(limit, 512)})")
        if path.endswith(".md"):
            full = (root / path).read_text(encoding="utf-8").split("\n")
            fence = []
            inside = False
            for t in full:
                s = t.strip()
                is_f = s.startswith(("```", "~~~"))
                fence.append(inside or is_f)
                if is_f:
                    inside = not inside
            for k, t in lines:
                if not fence[k - 1] and t.count("`") % 2:
                    print(f"ODD {path}:{k} ({t.count('`')} backticks): {t[:100]!r}")


if __name__ == "__main__":
    main()
