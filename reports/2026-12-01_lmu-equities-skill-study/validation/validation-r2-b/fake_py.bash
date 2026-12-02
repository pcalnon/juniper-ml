#!/usr/bin/env bash
# Round-2 lane b: the PY the rerun script calls as "$PY" "$H" <subcommand> ...; hands everything to fake_harness.py.
exec python3 /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel/tmp/validation-r2-b/fake_harness.py "$@"
