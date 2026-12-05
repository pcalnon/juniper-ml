# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/item_openers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Continuation lines of round 19's ``r19_wrap_items.py`` output that begin with a block opener by the spec builder's
``opens()`` (Lane 16P-R33A, shape fork, item 7): re-wraps each source item as that tool does, and for every line after
an item's first, tests the text after its indent.

Usage: python3 -B item_openers.py <archived spec builder> <r19_wrap_items.py> <filled source> [<filled source> ...]
"""

import importlib.util
import sys
from pathlib import Path


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    bld = load("bld", sys.argv[1])
    wi = load("wi", sys.argv[2])
    for src in sys.argv[3:]:
        n_items = n_lines = hits = 0
        for raw in Path(src).read_text(encoding="utf-8").split("\n"):
            if not raw or raw.startswith("=|"):
                continue
            key, _, text = raw.partition("|")
            n = int(key)
            out = wi.wrap(text.strip(), 118, " " * n, " " * (n + 2))
            n_items += 1
            n_lines += len(out)
            for k, ln in enumerate(out[1:], 2):
                body = ln[n + 2:]
                if bld.opens(body, " " * (n + 2)):
                    hits += 1
                    print(f"{Path(src).name}: item {n_items} line {k}: {ln[:80]!r}")
        print(f"# {Path(src).name}: {n_items} items, {n_lines} lines, {hits} continuation lines open a block")


if __name__ == "__main__":
    main()
