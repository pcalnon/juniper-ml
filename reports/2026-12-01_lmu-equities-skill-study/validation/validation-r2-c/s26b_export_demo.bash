#!/usr/bin/env bash
# Does a child `bash script` see REG when it is assigned the README's way (no export)? Prints set/unset, never a value.
REG=tmp/datasets.rehomed.json
REGC=tmp/datasets_confirmation.rehomed.json
bash -c 'echo "README style (REG=... on its own line): the child sees REG: ${REG+set}${REG-unset}; REGC: ${REGC+set}${REGC-unset}"' | sed 's/settmp[^;]*/set/g'
export REG REGC
bash -c 'echo "after export: the child sees REG: ${REG+set}; REGC: ${REGC+set}"'
