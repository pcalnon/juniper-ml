#!/usr/bin/env python3
"""
cascor#814 / LR-42 probe: with JUNIPER_CASCOR_LOG_DIR read-only, does Logger.info raise, and can a network be built?

Project: juniper-ml
Sub-Project: ad-hoc tooling (cascor#814 logging arc)
Author: Paul Calnon
Created: 2026-12-25
Status: ad-hoc -- investigation (the C7 port, juniper-cascor#820)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: cascor#814, juniper-cascor#820; notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md (LR-42, LR-71)

Measured 2026-12-25 against juniper-cascor ``src/`` at ``71b854c`` (main): ``Logger.info`` raised ``PermissionError``,
and ``CascadeCorrelationNetwork()`` raised ``ValueError: Unable to configure handler 'handler_file'``. With #820 both
return, and one stderr notice says the file is not written.

    PYTHONPATH=<cascor>/src JUNIPER_CASCOR_LOG_DIR=<read-only dir under tmp/> \
        python util/ad-hoc/2026-12-25_cascor_readonly_logdir_probe.py [--network]
"""

import sys

from log_config.logger.logger import Logger
import log_config.logger.logger as m

print("logger __file__:", m.__file__)
print("logging_file:", Logger._logging_file)
try:
    Logger.set_level("INFO")
    Logger.info("probe-record-1")
    Logger.info("probe-record-2")
    print("Logger.info: returned")
except Exception as e:  # noqa: BLE001
    print("Logger.info: RAISED", type(e).__name__, e)
if "--network" in sys.argv:
    try:
        import torch
        from cascade_correlation.cascade_correlation import CascadeCorrelationNetwork
        net = CascadeCorrelationNetwork()
        print("network: built")
    except Exception as e:  # noqa: BLE001
        print("network: RAISED", type(e).__name__, str(e)[:300])
