"""A.4 (Round 1): row overlap of the confirmation sets with D, from the NPZs (numpy, allow_pickle=False). Round-2 lane a."""

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import p  # noqa: E402

reg = {}
for f in ("datasets.json", "datasets_confirmation.json"):
    reg.update(json.load(open(p(f))))


def rows(ds, splits):
    with np.load(reg[ds]["path"], allow_pickle=False) as z:
        vocab = [str(s) for s in z["ticker_vocab"]]
        out = set()
        for s in splits:
            for t, d in zip(z[f"ticker_code_{s}"].tolist(), z[f"window_end_date_{s}"].tolist()):
                out.add((vocab[int(t)], int(d)))
    return out


with np.load(reg["c1_2015-2022_lb32"]["path"], allow_pickle=False) as z:
    print("NPZ keys:", sorted(z.files))

print("== window-end date ranges per dataset (all partitions) and per partition")
for ds in ["c1_2015-2022_lb32", "c1_2015-2022_lb64", "c2_2015-2022_lb32", "c2_2015-2022_lb64", "aapl_2015-2022_lb32", "aapl_2015-2022_lb64", "megacap5_2015-2022_lb32", "megacap5_2015-2022_lb64",
           "sector5_2015-2022_lb32", "megacap5_2017-2024_lb32", "megacap5_2017-2024_lb64", "sector5_2017-2024_lb32", "sector5_2017-2024_lb64",
           "megacap5_2019-2026_lb32", "megacap5_2019-2026_lb64", "sector5_2019-2026_lb32", "sector5_2019-2026_lb64"]:
    parts = {s: rows(ds, (s,)) for s in ("train", "val", "test")}
    allr = set().union(*parts.values())
    desc = "; ".join(f"{s} {len(v)} {min(d for _, d in v)}..{max(d for _, d in v)}" for s, v in parts.items())
    print(f"  {ds:24s} all {len(allr)} {min(d for _, d in allr)}..{max(d for _, d in allr)} | {desc}")

print("\n== C3 pool vs D 2017-2024 (same universe)")
for u in ("megacap5", "sector5"):
    for lb in (32, 64):
        c3 = rows(f"{u}_2019-2026_lb{lb}", ("train", "val"))
        c3all = rows(f"{u}_2019-2026_lb{lb}", ("train", "val", "test"))
        dpool = rows(f"{u}_2017-2024_lb{lb}", ("train", "val"))
        dtest = rows(f"{u}_2017-2024_lb{lb}", ("test",))
        dall = dpool | dtest
        # every D dataset of the same universe (both windows, both look-backs)
        dany = set()
        for w in ("2015-2022", "2017-2024"):
            for lb2 in (32, 64):
                dany |= rows(f"{u}_{w}_lb{lb2}", ("train", "val", "test"))
        new = c3 - dany
        print(f"  {u} lb{lb}: C3 pool {len(c3)} ({min(d for _, d in c3)}..{max(d for _, d in c3)}); shared with D 2017-2024 pool {len(c3 & dpool)} ({len(c3 & dpool) / len(c3):.2%}); "
              f"with D 2017-2024 any partition {len(c3 & dall)} ({len(c3 & dall) / len(c3):.2%}); D test {len(dtest)} rows {min(d for _, d in dtest)}..{max(d for _, d in dtest)} inside C3 pool {len(dtest & c3)}; "
              f"C3 pool rows in no D dataset of this universe: {len(new)} (dates {min(d for _, d in new) if new else None}..{max(d for _, d in new) if new else None}); "
              f"C3 pool rows <= 20231227 not in any D dataset: {sum(1 for _, d in new if d <= 20231227)}")
        # C3's own test partition and the rows after the last D date
        c3t = rows(f"{u}_2019-2026_lb{lb}", ("test",))
        print(f"      C3 test {len(c3t)} rows {min(d for _, d in c3t)}..{max(d for _, d in c3t)}; C3 all-partition rows in no D dataset: {len(c3all - dany)}")
