"""Last checks: raw-input R2 under previous/current on |y| (F.2 / finding 4), and the Part J round headings (finding 13)."""

import re
import statistics

from vlib import D, NOTE, Index, cfgkey, cv, dm, load_results, r2

idx = Index(load_results("g03_volatility_control_trends.jsonl.gz"))
for al in ("previous", "current"):
    k = cfgkey(readout="linear", ridge="gcv", d=16, theta=None, proto={"target": "abs", "features": "raw", "alignment": al})
    rs = idx.rows(k, D)
    print(f"|y| raw {al}: mean cv_r2 {statistics.fmean(cv(r) for r in rs):+.4f}; mean R2 vs train mean {statistics.fmean(r2(r) for r in rs):+.4f}; mean dm_t {statistics.fmean(dm(r) for r in rs):+.3f}")
heads = [ln for ln in open(NOTE).read().splitlines() if re.match(r"^###? J", ln)]
print("Part J headings:", heads)
