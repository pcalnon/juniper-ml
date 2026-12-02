"""E.2: 'the ones S1 found sane everywhere -- RFF at ridge >= 30, or linear at ridge >= 1e4': worst per-dataset cv_r2 and
worst fold r2 by ridge (round-2 lane a)."""

from vlib import D, Index, cfgkey, cv, load_results

idx = Index(load_results("s1_ofat.jsonl.gz"))
for name, base, grid in (("rff", dict(readout="rff", d=16, theta=None, rff_features=256, rff_gamma="median"), [1.0, 3.0, 10.0, 30.0, 100.0, 1000.0, 100000.0]),
                         ("linear", dict(readout="linear", d=16, theta=None), [1000.0, 3000.0, 10000.0, 30000.0, 1000000.0])):
    for rv in grid:
        rs = idx.rows(cfgkey(**base, ridge=rv), D)
        worst_ds = min(rs, key=cv)
        worst_fold = min(x for r in rs for x in r["result"]["fold_r2"])
        print(f"{name} ridge {rv:>9g}: worst dataset cv_r2 {cv(worst_ds):+.4f} ({worst_ds['dataset']}); worst fold r2 {worst_fold:+.4f}")
