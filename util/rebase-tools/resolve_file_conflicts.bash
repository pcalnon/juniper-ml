#!/usr/bin/env bash
######################################################################################################################################################################################################
# Script Name: resolve_file_conflicts
# Script File: resolve_file_conflicts.bash
# Author Name: Paul Calnon
# Create Date: 2026-12-06
# Script Vers: 0.1.0
# Modify Date: 2026-12-06
# Script Type: Utility, Ad-Hoc
# Script Ctgr: Rebase Tools
######################################################################################################################################################################################################
# Description:
#     This script is used to process the conflict files and generate the list of files to process. It will then run the bla1.bash script to process the files.
######################################################################################################################################################################################################
# Resources:
#
#     ./generate_conflict_file_list.bash
#     ./process_conflict_file_list.bash
#
######################################################################################################################################################################################################
# Notes:
#
#     cat "${INFILE}" | grep "${FILEMARKER}" | awk -F " " '{print $2;}' >"${OUTFILE}"
#
#   TODO: use this to find files with the conflict marker preceeded by two sets of two digits and a colon. This is due to accidental appending of the conflict marker to these files.
#
#     CONFLICT_FILE_LIST="rebase_conflict_file_list.txt"
#     CONFLICT_MARKER="<<<<<<< HEAD"
#     touch "${CONFLICT_FILE_LIST}"
#     cat /dev/null > "${CONFLICT_FILE_LIST}"
#     for i in $(find . | grep -v "tmp\/" | grep -e "^.*\.py$" -e "^.*\.bash$" -e "^.*\.md$" -e "^.*\.yml$" -e "^.*\.yaml$"); do
#         MARKER_FOUND="$(grep -nI "${CONFLICT_MARKER}" "${i}")"
#         if [[ "${MARKER_FOUND}" != "" ]]; then
#             echo -ne "${i}\n${MARKER_FOUND}\n" >> "${CONFLICT_FILE_LIST}"
#             grep -E "^(([[:digit:]]){2}:){2}<<<<<<< HEAD$" "${i}"
#         fi
#     done
#
#
#
#
#     # Search all files for matching borked lines.
#     for i in $(find . | grep -v "tmp\/" | grep -e "^.*\.py$" -e "^.*\.bash$" -e "^.*\.md$" -e "^.*\.yml$" -e "^.*\.yaml$"); do
#         # echo "File: ${i}"
#         MARKER_FOUND_RAW="$(grep -B 1 -E "^(([[:digit:]]){2}:){1}<<<<<<< HEAD$" "${i}")"
#         if [[ "${MARKER_FOUND_RAW}" != "" ]]; then
#             MARKER_FOUND="$(echo "${MARKER_FOUND_RAW}" | sed 's/\//\\\//g')"
#             echo -ne "${i}\n${MARKER_FOUND}\n" >> "${BORKED_CONFLICT_FILE_LIST}"
#             echo "File: ${i}"
#             echo "Marker: ${MARKER_FOUND}"
#         fi
#     done
#     #
#     #
#     #
#     # remove borked lines from files
#     BORKED_CONFLICT_FILE_LIST="rebase_conflict_file_list-borked.txt"
#     touch "${BORKED_CONFLICT_FILE_LIST}"
#     cat /dev/null > "${BORKED_CONFLICT_FILE_LIST}"
#     OLD_IFS="${IFS}"
#     IFS=$'{\n}'
#     for i in $(find . | grep -v "tmp\/" | grep -e "^.*\.py$" -e "^.*\.bash$" -e "^.*\.md$" -e "^.*\.yml$" -e "^.*\.yaml$"); do
#         # echo "File: ${i}"
#         MARKER_FOUND_RAW="$(grep -B 1 -E "^(([[:digit:]]){2}:){1}<<<<<<< HEAD$" "${i}")"
#         if [[ "${MARKER_FOUND_RAW}" != "" ]]; then
#             MARKER_FOUND="$(echo "${MARKER_FOUND_RAW}" | sed 's/\//\\\//g')"
#             echo -ne "${i}\n${MARKER_FOUND}\n" >> "${BORKED_CONFLICT_FILE_LIST}"
#             echo "File: ${i}"
#             echo "Marker: ${MARKER_FOUND}"
#             for j in ${MARKER_FOUND}; do
#                 echo "Line: ${j}, File: ${i}"
#                 # echo "sed -i \"s/${j}//g\" \"${i}\""
#                 # echo "sed -i \"s/${i}//g\" \"${i}\""
#                 echo "sed -i \"s/${j}//g\" \"${i}\"" >> "${BORKED_CONFLICT_FILE_LIST}"
#                 echo "sed -i \"s/${j}//g\" \"${i}\""
#                 sed -i "s/${j}//g" "${i}"
#                 echo "Searching for remaining borked lines:"
#                 grep -B 1 -E "^(([[:digit:]]){2}:){1}<<<<<<< HEAD$" "${i}"
#                 exit 0
#             done
#         fi
#     done
#     IFS="${OLD_IFS}"
#
#     # Remove borked lines from file
#     FILENAME="./util/ad-hoc/2026-10-10_phase12_r6_a_prescreen_changed.py";
#     for i in $(grep -B 1 -E "^(([[:digit:]]){2}:){1}<<<<<<< HEAD$" "${FILENAME}"); do
#         j="$(echo "${i}" | sed 's/\//\\\//g')"
#         echo "sed -i \"s/${j}//g\""
#         sed -i "s/${j}//g" "${FILENAME}"
#     done
#
#     # Output:
#     # sed -i "s/.\/util\/ad-hoc\/2026-10-10_phase12_r6_a_prescreen_changed.py//g"
#     # sed -i "s/22:<<<<<<< HEAD//g"
#
#     # Check File for borked lines
#     FILENAME="./util/ad-hoc/2026-10-10_phase12_r6_a_prescreen_changed.py"
#     grep -B 1 -E "^(([[:digit:]]){2}:){1}<<<<<<< HEAD$" "${FILENAME}"
#
#
#
#  I am a Draft, still a little wonky
#     # Remove borked lines
#     FILENAME="./util/ad-hoc/2026-10-10_phase12_r9_b_phase9.py"
#     for i in $(grep -B 1 -E "^(([[:digit:]]){2}:){1}<<<<<<< HEAD$" "${FILENAME}"); do
#         j="$(echo "${i}" | sed 's/\//\\\//g')"
#         echo "sed -i \"s/${j}//g\""
#     done
#     # Output:
#     # sed -i "s/.\/util\/ad-hoc\/2026-10-10_phase12_r9_b_phase9.py//g"
#     # sed -i "s/21:<<<<<<< HEAD//g"
#
#     # Find borked lines in file
#     FILENAME="./util/ad-hoc/2026-10-10_phase12_r9_b_phase9.py"
#     grep -B 1 -E "^(([[:digit:]]){2}:){1}<<<<<<< HEAD$" "${FILENAME}"
#     # Output:
#     # ./util/ad-hoc/2026-10-10_phase12_r9_b_phase9.py
#     # 21:<<<<<<< HEAD
#
#
#
#
#     CONFLICT_MARKER="<<<<<<< HEAD"
#     for i in $(find . | grep -v "tmp\/" | grep -e "^.*\.py$" -e "^.*\.bash$" -e "^.*\.md$" -e "^.*\.yml$" -e "^.*\.yaml$"); do
#         grep -nI "${CONFLICT_MARKER}" "${i}"
#         grep -E "^(([[:digit:]]){2}:){2}\${CONFLICT_MARKER}$" "${i}"
#     done
#
######################################################################################################################################################################################################


######################################################################################################################################################################################################
# Define global script Environment Directory Constants

DEVELOPMENT_DIRECTORY_NAME="Development"
LANGUAGE_DIRECTORY_NAME="python"
PROJECT_NAME="Juniper"
APPLICATION_NAME="juniper-ml"
INTERNAL_WORKTREE_DIRECTORY_NAME=".claude/worktrees"
WORKTREE_NAME="distributed-giggling-clarke"
SCRIPTS_DIRECTORY_NAME="scripts"
UTILITIES_DIRECTORY_NAME="util"
ADHOC_DIRECTORY_NAME="adhoc"
REBASE_TOOLS_DIRECTORY_NAME="rebase-tools"

######################################################################################################################################################################################################
# Define global script Environment File Constants

GENERATE_CONFLICT_FILES_LIST_SCRIPT_NAME="generate_conflict_file_list.bash"
PROCESS_CONFLICT_FILES_SCRIPT_NAME="process_conflict_files.bash"

REBASE_CONFLICT_FILES_LIST_MASTER_NAME="rebase_conflict_files_list_master.txt"
REBASE_CONFLICT_FILES_LIST_NEW_NAME="rebase_conflict_files_list_new.txt"
REBASE_CONFLICT_FILES_LIST_RAW_NAME="rebase_conflict_files_list_raw.txt"
REBASE_CONFLICT_FILES_LIST_CURRENT_NAME="rebase_conflict_files_list.txt"
REBASE_CONFLICT_FILES_LIST_ORIG_NAME="rebase_conflict_files_list_$(date +%Y%m%d_%H%M%S).txt"


######################################################################################################################################################################################################
# Define global script Environment Paths

export DEVELOPMENT_DIRECTORY="${HOME}/${DEVELOPMENT_DIRECTORY_NAME}"
export LANGUAGE_DIRECTORY="${DEVELOPMENT_DIRECTORY}/${LANGUAGE_DIRECTORY_NAME}"
export PROJECT_DIRECTORY="${LANGUAGE_DIRECTORY}/${PROJECT_NAME}"
export APPLICATION_DIRECTORY="${PROJECT_DIRECTORY}/${APPLICATION_NAME}"
export INTERNAL_WORKTREE_DIRECTORY="${APPLICATION_DIRECTORY}/${INTERNAL_WORKTREE_DIRECTORY_NAME}"
export WORKTREE_DIRECTORY="${INTERNAL_WORKTREE_DIRECTORY}/${WORKTREE_NAME}"
export SCRIPTS_DIRECTORY="${WORKTREE_DIRECTORY}/${SCRIPTS_DIRECTORY_NAME}"
export UTILITIES_DIRECTORY="${WORKTREE_DIRECTORY}/${UTILITIES_DIRECTORY_NAME}"
export ADHOC_DIRECTORY="${UTILITIES_DIRECTORY}/${ADHOC_DIRECTORY_NAME}"
export REBASE_TOOLS_DIRECTORY="${ADHOC_DIRECTORY}/${REBASE_TOOLS_DIRECTORY_NAME}"


######################################################################################################################################################################################################
# Define Script Conflict Files

GENERATE_CONFLICT_FILES_LIST_SCRIPT="${REBASE_TOOLS_DIRECTORY}/${GENERATE_CONFLICT_FILES_LIST_SCRIPT_NAME}"
PROCESS_CONFLICT_FILES_SCRIPT="${REBASE_TOOLS_DIRECTORY}/${PROCESS_CONFLICT_FILES_SCRIPT_NAME}"

REBASE_CONFLICT_FILES_LIST_MASTER="${REBASE_TOOLS_DIRECTORY}/${REBASE_CONFLICT_FILES_LIST_MASTER_NAME}"
REBASE_CONFLICT_FILES_LIST_NEW="${REBASE_TOOLS_DIRECTORY}/${REBASE_CONFLICT_FILES_LIST_NEW_NAME}"
REBASE_CONFLICT_FILES_LIST_RAW="${REBASE_TOOLS_DIRECTORY}/${REBASE_CONFLICT_FILES_LIST_RAW_NAME}"
REBASE_CONFLICT_FILES_LIST_CURRENT="${REBASE_TOOLS_DIRECTORY}/${REBASE_CONFLICT_FILES_LIST_CURRENT_NAME}"
REBASE_CONFLICT_FILES_LIST_ORIG="${REBASE_TOOLS_DIRECTORY}/${REBASE_CONFLICT_FILES_LIST_ORIG_NAME}"


######################################################################################################################################################################################################
# Define Script Input and Output Files

# INFILE="bla9.txt"
# INFILE="./bla10.txt"
# INFILE="./bla11.txt"
# INFILE="./bla12.txt"
INFILE="./bla13.txt"

# OUTFILE="bla0.4.txt"
# OUTFILE="./bla0.5.txt"
# OUTFILE="./bla0.6.txt"
# OUTFILE="./bla0.12.txt"
OUTFILE="./bla0.13.txt"


######################################################################################################################################################################################################
# Define Script Constants

CONFLICT_FILE_MARKER="Auto-merging"

FILEMARKER="File"

CONFLICT_MARKER="<<<<<<< HEAD"


######################################################################################################################################################################################################
# Process Conflict Files

# Backup existing conflict file and create a new conflict file if the existing conflict file is empty
cp "${REBASE_CONFLICT_FILE_NEW}" "${CONFLICT_FILE_ORIG}"
if [[ ! -s "${CONFLICT_FILE_NEW}" ]]; then
    git rebase --continue >"${CONFLICT_FILE_RAW}"
    grep -nI "${CONFLICT_FILE_MARKER}" "${CONFLICT_FILE_RAW}" | awk -F " " '{print $2;}' >"${CONFLICT_FILE_NEW}"
fi

# Revert to the master conflict file if the new conflict file is empty
if [[ ! -s "${CONFLICT_FILE_NEW}" ]]; then
    cp "${CONFLICT_FILE_MASTER}" "${CONFLICT_FILE_NEW}"
fi

# Run the bla.bash script to generate the list of files to process
./bla.bash

# Clean up the conflict file list to only include file paths
grep -nI -B 2 "${CONFLICT_MARKER}" "${INFILE}" | grep -nI "${FILEMARKER}" | awk -F " " '{print $2;}' >"${OUTFILE}"

# Run the bla1.bash script to process each conflict file
./bla1.bash

# Print the output file name
echo "Done with Bla2, Bash script!"
echo "Output File: ${OUTFILE}"
