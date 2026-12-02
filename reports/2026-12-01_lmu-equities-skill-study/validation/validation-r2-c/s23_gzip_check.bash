#!/usr/bin/env bash
# Round-2 lane c: README layout table, results/*.jsonl.gz "written by gzip -n -9; jsonl_sha256_before_gzip.txt holds
# the uncompressed hashes and line counts". Decompress each into this directory, hash, count, recompress with
# gzip -n -9 and compare with the committed .gz.
set -u
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel || exit 9
V=tmp/validation-r2-c/gz
R=reports/2026-12-01_lmu-equities-skill-study
mkdir -p $V
gzip --version | head -1
for G in $R/results/*.jsonl.gz; do
  B=$(basename $G .gz)
  gzip -dc $G > $V/$B
  SHA=$(sha256sum $V/$B | cut -d' ' -f1)
  LISTED=$(command grep -E "^[0-9a-f]{64}  $B\$" $R/results/jsonl_sha256_before_gzip.txt | cut -d' ' -f1)
  COUNT=$(wc -l < $V/$B)
  LCOUNT=$(command grep -E "^ +[0-9]+ $B\$" $R/results/jsonl_sha256_before_gzip.txt | awk '{print $1}')
  gzip -n -9 -c $V/$B > $V/$B.regz
  cmp -s $V/$B.regz $G && RE=BYTE || RE=DIFFERS
  echo "$B: sha256 listed=${LISTED:+yes} match=$([ "$SHA" = "$LISTED" ] && echo yes || echo NO); lines $COUNT listed=${LCOUNT:-none}; gzip -n -9 recompression: $RE"
done
