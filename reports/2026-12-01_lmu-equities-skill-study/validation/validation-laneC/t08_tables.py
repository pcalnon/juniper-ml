"""Regenerate the committed *_tables.md from the committed results with analyze.py and diff."""
import difflib
import gzip
import json
import os
import shutil
import sys

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import REPORTS, load_script  # noqa: E402

A = load_script("2026-12-01_lmu_equities_analyze.py", "lmu_analyze")
R = os.path.join(REPORTS, "results")
G = os.path.join(REPORTS, "grids")
REG = os.path.join(REPORTS, "datasets.json")
REGC = os.path.join(REPORTS, "datasets_confirmation.json")


def build(files, grid=None, registry=None, by=None, blocks=None):
    recs = A.load([os.path.join(R, f) for f in files])
    if grid:
        recs = A.resolve_by_grid(recs, os.path.join(G, grid), registry)
    if blocks:
        recs = [r for r in recs if r.get("tags", {}).get("block") in blocks]
    return "\n".join(A.summarize(recs, by_dataset=by == "dataset", by_universe=by == "universe")) + "\n"


def compare(md, text):
    with open(os.path.join(R, md)) as fh:
        committed = fh.read()
    if committed == text:
        print(f"{md}: IDENTICAL")
        return True
    # tolerate a leading header the author may have added: find our text inside
    if text.strip() in committed:
        print(f"{md}: contained verbatim (committed file adds framing)")
        return True
    sm = difflib.SequenceMatcher(None, committed.splitlines(), text.splitlines(), autojunk=False)
    print(f"{md}: DIFFERS ratio={sm.ratio():.3f}")
    for line in list(difflib.unified_diff(committed.splitlines(), text.splitlines(), lineterm="", n=0))[:12]:
        print("    ", line)
    return False


compare("s1_ofat_tables.md", build(["s1_ofat.jsonl.gz"], grid="g01_ofat_service_knobs.json", registry=REG))
compare("s2_prototypes_tables.md", build(["g02_prototypes.jsonl.gz"], grid="g02_prototypes.json", registry=REG))
compare("s3_volatility_tables.md", build(["g03_volatility_control_trends.jsonl.gz"], grid="g03_volatility_control_trends.json", registry=REG))
compare("s3_volatility_tables_by_universe.md", build(["g03_volatility_control_trends.jsonl.gz"], grid="g03_volatility_control_trends.json", registry=REG, by="universe"))
compare("s4_guard_tables.md", build(["g04_std_guard_abstain.jsonl.gz"], grid="g04_std_guard_abstain.json", registry=REG))
compare("s4b_clamp_tables.md", build(["g05_clamp.jsonl.gz"], grid="g05_clamp.json", registry=REG))
compare("g06_confirmation_tables.md", build(["g06_confirmation.jsonl.gz"], grid="g06_confirmation.json", registry=REGC, by="dataset"))
