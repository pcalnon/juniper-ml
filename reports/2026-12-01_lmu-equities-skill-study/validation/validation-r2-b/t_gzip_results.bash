#!/usr/bin/env bash
# Round-2 lane b: README Layout -- results/*.jsonl.gz "written by gzip -n -9; jsonl_sha256_before_gzip.txt holds the
# uncompressed hashes and line counts". Decompress each into tmp/validation-r2-b/gz/, re-compress with gzip -n -9, cmp,
# and print the uncompressed sha256 / line count beside the committed list. Run from the worktree root.
set -uo pipefail
R=reports/2026-12-01_lmu-equities-skill-study/results
O=tmp/validation-r2-b/gz
mkdir -p $O
for F in $R/*.jsonl.gz; do
  B=$(basename "$F" .gz)
  gzip -dc "$F" > "$O/$B"
  gzip -n -9 -c "$O/$B" > "$O/$B.gz"
  if cmp -s "$O/$B.gz" "$F"; then same=BYTE; else same=DIFFERS; fi
  echo "$B: regzip $same; sha256 $(sha256sum "$O/$B" | cut -c1-16) lines $(wc -l < "$O/$B")"
done
echo "--- committed jsonl_sha256_before_gzip.txt"
cat $R/jsonl_sha256_before_gzip.txt
