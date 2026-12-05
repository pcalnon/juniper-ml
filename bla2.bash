#!/usr/bin/env bash

# INFILE="bla9.txt"
# INFILE="./bla10.txt"
INFILE="./bla11.txt"

FILEMARKER="File"

# OUTFILE="bla0.4.txt"
# OUTFILE="./bla0.5.txt"
OUTFILE="./bla0.6.txt"

./bla.bash

# cat "${INFILE}" | grep "${FILEMARKER}" | awk -F " " '{print $2;}' >"${OUTFILE}"
grep -nI -B 2 "<<<<<<< HEAD" "${INFILE}" | grep -nI "${FILEMARKER}" | awk -F " " '{print $2;}' >"${OUTFILE}"

./bla1.bash

echo "Done with Bla2, Bash script!"
echo "Output File: ${OUTFILE}"
