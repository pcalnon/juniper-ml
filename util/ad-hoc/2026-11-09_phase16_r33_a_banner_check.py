# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'banner_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A item 3: the six banners round 32 wrote or changed, checked mechanically.

Usage (from the lane's scratch directory):
    python3 -B banner_check.py <frozen_h dir> <arch dir>

For each banner at 36ef1019: its lines from line 3 to the blank line before **Written**, each line's prefix (exactly
``> ``, one space, then a non-space), its rewrap by the archived builder's own wrap() at 117 with ``> `` prefixes
(retried 1 to 10 narrower while a continuation line would open a block, as r32_banners.py does), the blank line
before **Written**; and for r31f and r32rp, the file equal to its kept pre-banner copy with only the banner and one
blank line inserted at line 3, and the banner equal to orch/banner_<key>_q.txt.
"""

import importlib.util
import re
import sys
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
ORCH = WT / "tmp/phase16-round32/orch"
D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "r25f": f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "r28rp": f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    "r30f": f"{D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "r31rp": f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
    "r31f": "r31f_36ef.md",
    "r32rp": "r32rp_36ef.md",
}


def load(arch):
    spec = importlib.util.spec_from_file_location("b32", arch / "spec_build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    root, arch = Path(sys.argv[1]), Path(sys.argv[2])
    b = load(arch)
    for key, rel in FILES.items():
        rows = (root / rel).read_text(encoding="utf-8").split("\n")
        w = next(i for i, r in enumerate(rows) if r.startswith("**Written**"))
        banner = rows[2:w - 1]
        paras, cur = [], []
        for ln in banner:
            if ln.strip() == ">":
                paras.append(cur)
                cur = []
            else:
                cur.append(ln)
        paras.append(cur)
        bad_prefix = [i + 3 for i, ln in enumerate(banner) if not (ln == ">" or (ln.startswith("> ") and len(ln) > 2 and ln[2] != " "))]
        print(f"{key}: banner lines 3-{w - 1} ({len(banner)}), paragraphs {len(paras)}, line {w} blank-before-Written: {rows[w - 1] == ''}, line 2 blank: {rows[1] == ''}, bad prefixes {bad_prefix}, widest {max(map(len, banner))}")
        for k, para in enumerate(paras):
            text = re.sub(r"\s+", " ", " ".join(ln[2:] for ln in para)).strip()
            for width in range(117, 106, -1):
                out = b.wrap(text, width, "> ", "> ")
                if not any(b.opens(ln[2:], "> ") for ln in out[1:]):
                    break
            same = out == para
            print(f"   para {k + 1}: {len(para)} lines; rewrap at {width}: {'IDENTICAL' if same else 'DIFFERENT'}")
            if not same:
                for i, (x, y) in enumerate(zip(out, para)):
                    if x != y:
                        print(f"      first diff at banner line {i + 1}:\n        rewrap: {x!r}\n        file:   {y!r}")
                        break
                print(f"      lengths rewrap {len(out)} file {len(para)}")
        if key in ("r31f", "r32rp"):
            kept = (ORCH / f"{key}_before_banner.md").read_text(encoding="utf-8").split("\n")
            q = (ORCH / f"banner_{key}_q.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
            rebuilt = kept[:2] + q + [""] + kept[2:]
            print(f"   file == kept pre-banner with banner_{key}_q.txt + one blank inserted at line 3: {rebuilt == rows}")
            print(f"   banner == banner_{key}_q.txt: {banner == q}")
            filled = (ORCH / f"banner_{key}_filled.txt").read_text(encoding="utf-8").strip()
            print(f"   banner text == banner_{key}_filled.txt: {re.sub(chr(92) + 's+', ' ', ' '.join(ln[2:] for ln in banner)).strip() == filled}")


if __name__ == "__main__":
    main()
