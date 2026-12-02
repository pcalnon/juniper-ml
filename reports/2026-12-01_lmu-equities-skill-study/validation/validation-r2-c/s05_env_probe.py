"""Round-2 lane c: versions and module locations in the study interpreter (no environment variables are read).
Usage: /opt/miniforge3/envs/JuniperCascor1/bin/python -I s05_env_probe.py"""

import os
import platform
from importlib.metadata import PackageNotFoundError, version

print("python", platform.python_version())
for dist in ("numpy", "juniper-recurrence", "juniper-recurrence-model", "juniper-model-core", "juniper-data-client", "matplotlib", "PyYAML", "scipy"):
    try:
        print(f"{dist} {version(dist)}")
    except PackageNotFoundError:
        print(f"{dist} NOT INSTALLED")
import numpy as np  # noqa: E402

for mod in ("juniper_recurrence", "juniper_recurrence_model", "juniper_model_core", "juniper_data_client"):
    m = __import__(mod)
    print(mod, os.path.dirname(m.__file__))
try:
    cfg = np.show_config(mode="dicts")
    blas = cfg.get("Build Dependencies", {}).get("blas", {})
    print("numpy blas:", blas.get("name"), blas.get("version"))
except Exception as exc:  # noqa: BLE001
    print("numpy show_config failed", exc)
try:
    from threadpoolctl import threadpool_info

    for i in threadpool_info():
        print("threadpool", i.get("internal_api"), i.get("version"), i.get("num_threads"))
except ImportError:
    print("threadpoolctl not installed")
print("cpu_count", os.cpu_count())
