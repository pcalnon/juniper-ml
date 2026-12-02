import sys

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import load_harness, registry  # noqa: E402

H = load_harness()
import numpy as np  # noqa: E402

reg = registry()
for name in ["aapl_2015-2022_lb32", "megacap5_2015-2022_lb32"]:
    arrays = H.load_arrays(reg[name]["path"])
    print(name)
    for k in sorted(arrays):
        a = arrays[k]
        print("  ", k, a.shape, a.dtype)
    seq = H.sequence_data_from_arrays(arrays, "trainval")
    X = np.asarray(seq.X, dtype=float)
    y = np.asarray(seq.y, dtype=float)[:, 0]
    print("fit_kwargs keys", list(seq.fit_kwargs().keys()))
    tick = seq.ticker_code if seq.ticker_code is not None else np.zeros(len(y), int)
    d = seq.window_end_date
    print("tickers", np.unique(tick))
    C = X[:, -1, 3]
    same = tick[1:] == tick[:-1]
    cand_next = np.log(C[1:] / C[:-1])
    cand_into = np.log(X[:, -1, 3] / X[:, -2, 3])
    print("corr(y, log(C[j+1]/C[j]))", np.corrcoef(y[:-1][same], cand_next[same])[0, 1], "max abs diff", np.max(np.abs(y[:-1][same] - cand_next[same])))
    print("corr(y, return INTO window end)", np.corrcoef(y, cand_into)[0, 1])
    print("y range", y.min(), y.max(), "abs>0.15:", int(np.sum(np.abs(y) > 0.15)))
    big = np.argsort(-np.abs(y))[:5]
    for j in big:
        print("   big y", j, d[j] if d is not None else None, tick[j], round(y[j], 5), "close last", X[j, -1, 3], "split col last", X[j, -1, 11])
    r = np.log(X[:, 1:, 3] / X[:, :-1, 3])
    print("max |intra-window close log return|", np.max(np.abs(r)))
    print("split_ratio unique", np.unique(X[:, :, 11])[:10])
    print("dt unique", np.unique(seq.dt)[:12], "target_dt unique", None if seq.target_dt is None else np.unique(seq.target_dt)[:12])
