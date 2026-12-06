# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'cmp_build.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare the scratch build's outputs with round 32's kept outputs and the frozen pass (Lane 16P-R33A item 2).

Usage: python3 -B cmp_build.py <buildroot> <frozen pass> <build stdout>
"""

import sys
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
ORCH = WT / "tmp/phase16-round32/orch"
OUTS = [
    "r32_spec.txt",
    "pass_r32_template.py.txt",
    "r32_record_wrapped.txt",
    "r32_archive_wrapped.txt",
    "r32_record_src_filled.txt",
    "r32_archive_src_filled.txt",
    "template_doc_wrapped.txt",
    "template_doc_filled.txt",
    "r32_spec_src.txt",
]


def main():
    root, frozen, stdout = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    for n in OUTS:
        a = (root / "tmp/phase16-round32/orch" / n).read_bytes()
        b = (ORCH / n).read_bytes()
        print(("IDENTICAL " if a == b else "DIFFERENT ") + n, len(a), len(b))
    p = root / "util/ad-hoc/2026-11-09_phase16_ledger_round32_corrections.py"
    a, b = p.read_bytes(), frozen.read_bytes()
    print(("IDENTICAL " if a == b else "DIFFERENT ") + "pass vs 36ef1019", len(a), len(b))
    a, b = stdout.read_bytes(), (ORCH / "r32_build_stdout.txt").read_bytes()
    print(("IDENTICAL " if a == b else "DIFFERENT ") + "build stdout vs r32_build_stdout.txt", len(a), len(b))
    cat = b"".join((ORCH / s).read_bytes() for s in ("r32_src_h1025.txt", "r32_src_ledger.txt", "r32_src_rest.txt"))
    print("spec_src == h1025+ledger+rest:", cat == (ORCH / "r32_spec_src.txt").read_bytes())
    # the record's and the archive section's filled sources: are the kept r32_{record,archive}_src.txt themselves free
    # of placeholders other than the builder's four?
    for n in ("r32_record_src.txt", "r32_archive_src.txt", "template_doc_src.txt"):
        t = (ORCH / n).read_text(encoding="utf-8")
        toks = sorted(set(t.split("@@")[1::2]))
        print(n, "placeholders:", [x for x in toks if x.isupper() and len(x) < 20])
    for n in ("r32_record_wrapped.txt", "r32_archive_wrapped.txt", "template_doc_wrapped.txt"):
        t = (ORCH / n).read_text(encoding="utf-8")
        print(n, "has @@:", "@@" in t)
    print("pass has @@ placeholder:", any(f"@@{k}@@" in frozen.read_text(encoding="utf-8") for k in ("PRPATHS", "LINKFILES", "ONUM", "OEXCL")))


if __name__ == "__main__":
    main()
