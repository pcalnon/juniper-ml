#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_g5_statements.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 3 open() closed.
"""Fork E2 of Lane 16P-R34A: the G5 account's three living statements at two commits.

usage: e2_g5_statements.py <ref_4963 root> <ref_1e5a root>
Finds, in each tree: h1025's G5 paragraph (from the line beginning "- **Gate G5, decision D12.**" to the line before
"- **Round probes.**"), the ledger's Instruments sentence that ends in the totals (the paragraph holding "That makes
123 files"), and the PR body draft's `util/ad-hoc/` entry's G5 clause. Prints each one's line range, whether the two
trees' texts are equal, and the numbers each gives (the per-round figures summed).
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


H = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
L = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
D = "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"
WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16}


def h_para(root):
    lines = _p16_read(f"{root}/{H}", encoding="utf-8").split("\n")
    a = next(i for i, ln in enumerate(lines) if ln.startswith("- **Gate G5, decision D12.**"))
    b = next(i for i in range(a + 1, len(lines)) if lines[i].startswith("- **"))
    return a + 1, b, " ".join(x.strip() for x in lines[a:b])


def l_para(root):
    lines = _p16_read(f"{root}/{L}", encoding="utf-8").split("\n")
    k = next(i for i, ln in enumerate(lines) if "That makes 123 files" in ln or "That makes" in ln and "files: the tool's" in ln)
    a = k
    while a > 0 and lines[a - 1].startswith("    ") and not lines[a - 1].lstrip().startswith("- "):
        a -= 1
    a -= 1 if lines[a - 1].lstrip().startswith("- ") else 0
    b = k
    while b + 1 < len(lines) and lines[b + 1].startswith("    ") and not lines[b + 1].lstrip().startswith("- "):
        b += 1
    return a + 1, b + 1, " ".join(x.strip() for x in lines[a:b + 1])


def d_clause(root):
    lines = _p16_read(f"{root}/{D}", encoding="utf-8").split("\n")
    k = next(i for i, ln in enumerate(lines) if "its G5 rewrite (" in ln)
    return k + 1, k + 2, " ".join(x.strip() for x in lines[k:k + 2])


old, new = sys.argv[1], sys.argv[2]
for name, fn in (("h1025's G5 paragraph", h_para), ("the ledger's Instruments paragraph", l_para), ("the PR body draft's clause", d_clause)):
    a1, b1, t1 = fn(old)
    a2, b2, t2 = fn(new)
    print(f"== {name}: 4963cb52 :{a1}-{b1}; 1e5ac104 :{a2}-{b2}; texts equal: {t1 == t2}; {len(t1)} chars")
    for label, t in (("4963cb52", t1),) + ((("1e5ac104", t2),) if t1 != t2 else ()):
        nums = re.findall(r"\b(\d+) (?:archived probes|probes|files)\b", t)
        print(f"   {label}: totals stated: {nums}; '115' {t.count('115')}x, 'eight' {len(re.findall(r'\\beight\\b', t))}x, '107' {t.count('107')}x, '100' {len(re.findall(r'\\b100\\b', t))}x")
# per-round sums
_, _, th = h_para(new)
seg = th.split("It refused 123 archived probes:")[1].split("which are now rewritten")[0]
parts = re.findall(r"\b(70|one|two|three|six|seven|eight|sixteen) of (?:2026-10-10|round \d+'s)", seg)
vals = [int(p) if p.isdigit() else WORDS[p] for p in parts]
print(f"h1025 per-round figures: {parts} sum {sum(vals)}")
_, _, td = d_clause(new)
segd = td.split("its G5 rewrite (123 probes:")[1].split(";")[0]
valsd = [int(x) for x in re.findall(r"\b(\d+) of ", segd)]
print(f"PR draft per-round figures: {valsd} sum {sum(valsd)}")
