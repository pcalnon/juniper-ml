#!/usr/bin/env bash
# Round-2 lane b: run the JuniperCascor1 interpreter with git pointed at a directory that does not exist, so the
# harness fingerprint's `git -C <checkout> rev-parse / status` calls (and environment.py's) fail fast instead of
# reading -- or, for `git status`, refreshing the index of -- another repository (hard rule: no git -C into other
# repositories). The harness then records git = None per source; nothing else changes.
export GIT_DIR=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel/tmp/validation-r2-b/no-such-git-dir
exec /opt/miniforge3/envs/JuniperCascor1/bin/python "$@"
