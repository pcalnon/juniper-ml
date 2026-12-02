"""Round-2 lane c: the OpenBLAS thread count numpy actually uses under the harness's --blas-threads handling.
Copies the harness's _early_blas_threads (pin before numpy loads; 'native' leaves the environment alone), then asks the
library itself (openblas_get_num_threads) -- it reads no environment variable and prints none.
Usage: /opt/miniforge3/envs/JuniperCascor1/bin/python -I s14_blas_probe.py --blas-threads native|N"""

import ctypes
import glob
import os
import sys


def _early_blas_threads(argv):
    n = "1"
    for i, token in enumerate(argv):
        if token == "--blas-threads" and i + 1 < len(argv):
            n = argv[i + 1]
        elif token.startswith("--blas-threads="):
            n = token.split("=", 1)[1]
    if n != "native":
        for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
            os.environ[var] = n
    return n


mode = _early_blas_threads(sys.argv)
import numpy as np  # noqa: E402,F401

lib = sorted(glob.glob(os.path.join(sys.prefix, "lib", "libopenblas*.so*")))[0]
ob = ctypes.CDLL(lib)
ob.openblas_get_num_threads.restype = ctypes.c_int
print(f"--blas-threads {mode}: openblas_get_num_threads() = {ob.openblas_get_num_threads()} ({os.path.basename(lib)}; os.cpu_count() = {os.cpu_count()})")
