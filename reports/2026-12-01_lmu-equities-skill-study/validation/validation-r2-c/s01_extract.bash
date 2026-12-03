#!/usr/bin/env bash
# Round-2 lane c, step 1: README "The binary archive" block, verbatim except tmp/ -> tmp/validation-r2-c/.
# Run from the worktree root.
set -u
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c
ARCH=/home/pcalnon/Development/python/Juniper/backups/2026-12-01_lmu-equities-skill-study/lmu-equities-skill-study-binaries.tar.gz
echo "start $(date -u +%Y-%m-%dT%H:%M:%SZ)"
mkdir -p $V/lmu-archive
echo "+ tar -xzmf ARCH -C $V/lmu-archive"
tar -xzmf "$ARCH" -C $V/lmu-archive
echo "tar exit $?"
echo "+ sha256sum ARCH"
sha256sum "$ARCH"
echo "sha256sum exit $?"
echo "+ find lmu-archive (counts)"
find $V/lmu-archive -type f | wc -l
find $V/lmu-archive -maxdepth 2 -type d | sort
echo "+ top-level entries"
ls -la $V/lmu-archive
echo "+ tar listing (no extraction): member count and first lines"
tar -tzvf "$ARCH" | wc -l
tar -tzvf "$ARCH" | head -5
tar -tzvf "$ARCH" | tail -5
echo "end $(date -u +%Y-%m-%dT%H:%M:%SZ)"
