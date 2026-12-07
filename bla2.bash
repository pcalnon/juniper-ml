#!/usr/bin/env bash

CONFLICT_FILE_RAW="./bla1_raw.txt"
CONFLICT_FILE_ORIG="./bla1_ORIG_$(date +%Y%m%d_%H%M%S).txt"
CONFLICT_FILE_NEW="./bla1.txt"

cp "${CONFLICT_FILE_NEW}" "${CONFLICT_FILE_ORIG}"
git rebase --continue >"${CONFLICT_FILE_RAW}"
grep -nI "Auto-merging" "${CONFLICT_FILE_RAW}" | awk -F " " '{print $2;}' >"${CONFLICT_FILE_NEW}"

if [[ ! -s "${CONFLICT_FILE_NEW}" ]]; then
    cp "${CONFLICT_FILE_ORIG}" "${CONFLICT_FILE_NEW}"
fi

# INFILE="bla9.txt"
# INFILE="./bla10.txt"
# INFILE="./bla11.txt"
INFILE="./bla12.txt"

FILEMARKER="File"
CONFLICT_MARKER="<<<<<<< HEAD"

# OUTFILE="bla0.4.txt"
# OUTFILE="./bla0.5.txt"
# OUTFILE="./bla0.6.txt"
OUTFILE="./bla0.12.txt"

./bla.bash

# cat "${INFILE}" | grep "${FILEMARKER}" | awk -F " " '{print $2;}' >"${OUTFILE}"
grep -nI -B 2 "${CONFLICT_MARKER}" "${INFILE}" | grep -nI "${FILEMARKER}" | awk -F " " '{print $2;}' >"${OUTFILE}"

./bla1.bash

echo "Done with Bla2, Bash script!"
echo "Output File: ${OUTFILE}"
