#!/usr/bin/env bash


# INFILE="./bla0.4.txt"
# INFILE="./bla0.5.txt"
# INFILE="./bla0.6.txt"
INFILE="./bla0.12.txt"

# OUTFILE="./bla1.6.txt"
OUTFILE="./bla1.12.txt"

# VIM_SCRIPT="hello.vim"
VIM_SCRIPT="c.vim"

# echo "Starting Remove Conflict Markers, Bash!"
# echo "Input File: ${INFILE}"
# echo "Vim Script: ${VIM_SCRIPT}"
touch "${OUTFILE}"

while read -r LINE; do
    # echo "Retrieved Filename from Input File: ${LINE}"
    CURRENT_FILE="./${LINE}"
    # echo "Current File: ${CURRENT_FILE}"

    # echo "Command: vim --cmd \":source ${VIM_SCRIPT}\" ${CURRENT_FILE}"
    # echo "vim --cmd \":source ${VIM_SCRIPT}\" ${CURRENT_FILE}" >> "${OUTFILE}"
    # vim --cmd ":source ${VIM_SCRIPT}" "${CURRENT_FILE}"
    #
    echo "vim -es \"${CURRENT_FILE}\" <\"${VIM_SCRIPT}\"" >> "${OUTFILE}"
    vim -es "${CURRENT_FILE}" <"${VIM_SCRIPT}"

    # echo -ne "Completed File: ${CURRENT_FILE}\n\n"
done < "${INFILE}"

# echo "Done with Remove Conflict Markers, Bash!"
echo "Done with Bla1, Bash script!"
echo "Output File: ${OUTFILE}"
