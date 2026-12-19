# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_hand_edits.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: diffs -> _diffs.
"""Lane 16P-R23A probe 12: each of round 22's two hand-edited archived files against its scratch source.

archived == header (3 lines, as on the lane's other archived files but its name) + marker line at :4 + the scratch
source with only the edit the marker names. Also: the marker's quoted original against the scratch line, with the
home directory written as <home>.
    python3 p12_hand_edits.py
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
AD = HERE / "adhoc7/util/ad-hoc"
R22 = HERE.parent.parent / "phase16-round22"
HOME = str(Path.home())


def check(arch_name, scratch, sibling_name, scratch_name):
    arch = (AD / arch_name).read_text(encoding="utf-8").split("\n")
    src = scratch.read_text(encoding="utf-8").split("\n")
    sib = (AD / sibling_name).read_text(encoding="utf-8").split("\n")
    # header lines: same as a sibling's with the scratch name swapped
    exp_head = [ln.replace(sibling_name_scratch(sibling_name), scratch_name) for ln in sib[:3]]
    print(f"== {arch_name}")
    print(f"   header == sibling's with the name swapped: {arch[:3] == exp_head}")
    marker = arch[3]
    body = arch[4:]
    _diffs = [(k + 1, a, b) for k, (a, b) in enumerate(zip(src, body)) if a != b]
    print(f"   archived lines {len(arch)}, scratch lines {len(src)}; body (from :5) vs scratch: {len(body)} vs {len(src)}")
    return arch, src, marker, body


def sibling_name_scratch(sib):
    # the scratch name inside a sibling's header line 2
    line2 = (AD / sib).read_text(encoding="utf-8").split("\n")[1]
    return line2.split("scratch path '")[1].split("'")[0]


# lane a p05
arch, src, marker, body = check("2026-11-01_phase16_r22_a_p05_notice_prompt.py", R22 / "lane16PR22A/p05_notice_prompt.py", "2026-11-01_phase16_r22_a_p04_transcript_types.py", "p05_notice_prompt.py")
imp = [k + 1 for k, ln in enumerate(src) if ln == "from pathlib import Path"]
print(f"   scratch 'from pathlib import Path' at {imp} -> as archived (header +3) at {[k + 3 for k in imp]}")
exp_body = [ln for ln in src if ln != "from pathlib import Path"]
print(f"   archived body == scratch minus that line: {body == exp_body}")
print(f"   uses of Path in scratch besides the import: {[k + 1 for k, ln in enumerate(src) if 'Path' in ln and ln != 'from pathlib import Path']}")
print(f"   marker: {marker[:200]}")
# line numbering claim: as archived without the edit, the line after the import is 16; after the edit (+1 marker, -1 import)
print(f"   archived :16 == scratch :13 (the line after the import): {arch[15] == src[12]}")

# lane o brief builder
arch, src, marker, body = check("2026-11-01_phase16_r22_o_r22_build_common_brief.py", R22 / "o/r22_build_common_brief.py", "2026-11-01_phase16_r22_o_r22_build_pass.py", "r22_build_common_brief.py")
d = [(k + 1, a, b) for k, (a, b) in enumerate(zip(src, body)) if a != b]
print(f"   differing body lines (scratch numbering): {[x[0] for x in d]}; archived numbering: {[x[0] + 4 for x in d]}")
for k, a, b in d:
    print(f"   scratch :{k}: {a.replace(HOME, '<home>')[:150]}")
    print(f"   archived:{k + 4}: {b.replace(HOME, '<home>')[:150]}")
    print(f"   archived evaluates to the scratch text: {eval(b.strip().rstrip(',')) == eval(a.strip().rstrip(','))}")  # nosec B307 - two string literals of a frozen file
    quoted = marker.split("as archived it read ", 1)[1]
    print(f"   marker's quoted original == scratch line with <home>: {quoted.strip()[1:-2] == a.strip()[1:-1].replace(HOME, '<home>').replace(chr(10), '')} ")
print(f"   'Path' imported in scratch: {'from pathlib import Path' in src}")
