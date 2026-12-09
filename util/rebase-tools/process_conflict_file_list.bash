#!/usr/bin/env bash
######################################################################################################################################################################################################
# Script Name: process_conflict_file_list
# Script File: process_conflict_file_list.bash
# Author Name: Paul Calnon
# Create Date: 2026-12-06
# Script Vers: 0.1.0
# Modify Date: 2026-12-06
# Script Type: Utility, Ad-Hoc
# Script Ctgr: Rebase Tools
######################################################################################################################################################################################################
# Description:
#     This script is used to process the conflict file list and resolve the conflicts.
######################################################################################################################################################################################################
# Resources:
#     ./rebase_conflict_resolution.vim
######################################################################################################################################################################################################
# Notes:
#
#     echo "Starting Remove Conflict Markers, Bash!"
#     echo "Input File: ${INFILE}"
#     echo "Vim Script: ${VIM_SCRIPT}"
#
#     echo "Retrieved Filename from Input File: ${LINE}"
#     echo "Current File: ${CURRENT_FILE}"
#
#     echo "Command: vim --cmd \":source ${VIM_SCRIPT}\" ${CURRENT_FILE}"
#     echo "vim --cmd \":source ${VIM_SCRIPT}\" ${CURRENT_FILE}" >> "${OUTFILE}"
#     vim --cmd ":source ${VIM_SCRIPT}" "${CURRENT_FILE}"
#
#     echo -ne "Completed File: ${CURRENT_FILE}\n\n"
#
#     echo "Done with Remove Conflict Markers, Bash!"
#
######################################################################################################################################################################################################


######################################################################################################################################################################################################
# Define global script Environment Directory Name Constants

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
# Define global script Environment File Name Constants

REBASE_CONFLICT_FILES_LIST_FILE_NAME="rebase_conflict_files_list.txt"
REBASE_CONFLICT_RESOLUTION_OUTPUT_FILE_NAME="rebase_conflict_resolution_output.txt"
REBASE_CONFLICT_RESOLUTION_VIM_SCRIPT_NAME="rebase_conflict_resolution.vim"


######################################################################################################################################################################################################
# Define global script Environment Directory Path Constants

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
# Define global script Environment File Path Constants

REBASE_CONFLICT_FILES_LIST_FILE="${REBASE_TOOLS_DIRECTORY}/${REBASE_CONFLICT_FILES_LIST_FILE_NAME}"
REBASE_CONFLICT_RESOLUTION_OUTPUT_FILE="${REBASE_TOOLS_DIRECTORY}/${REBASE_CONFLICT_RESOLUTION_OUTPUT_FILE_NAME}"
REBASE_CONFLICT_RESOLUTION_VIM_SCRIPT="${REBASE_TOOLS_DIRECTORY}/${REBASE_CONFLICT_RESOLUTION_VIM_SCRIPT_NAME}"


######################################################################################################################################################################################################
# Process Conflict File List

touch "${REBASE_CONFLICT_RESOLUTION_OUTPUT_FILE}"

while read -r LINE; do
    CURRENT_FILE="${LINE}"

    echo "vim -es \"${CURRENT_FILE}\" <\"${REBASE_CONFLICT_RESOLUTION_VIM_SCRIPT}\"" >> "${REBASE_CONFLICT_RESOLUTION_OUTPUT_FILE}"
    vim -es "${CURRENT_FILE}" <"${REBASE_CONFLICT_RESOLUTION_VIM_SCRIPT}"

done < "${REBASE_CONFLICT_FILES_LIST_FILE}"

echo "Done with ${REBASE_CONFLICT_RESOLUTION_VIM_SCRIPT_NAME}, Bash script!"
echo "Output File: ${REBASE_CONFLICT_RESOLUTION_OUTPUT_FILE}"
