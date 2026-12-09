#!/usr/bin/env bash
######################################################################################################################################################################################################
# Script Name: generate_conflict_file_list
# Script File: generate_conflict_file_list.bash
# Author Name: Paul Calnon
# Create Date: 2026-12-06
# Script Vers: 0.1.0
# Modify Date: 2026-12-06
# Script Type: Utility, Ad-Hoc
# Script Ctgr: Rebase Tools
######################################################################################################################################################################################################
# Description:
#     This script is used to generate a list of conflict files from a rebase conflict files list.
######################################################################################################################################################################################################
# Resources:
#     ./rebase_conflict_files_list_raw.txt
######################################################################################################################################################################################################
# Notes:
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

REBASE_CONFLICT_FILES_LIST_RAW_FILE_NAME="rebase_conflict_files_list_raw.txt"
REBASE_CONFLICT_FILES_LIST_FILE_NAME="rebase_conflict_files_list.txt"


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

REBASE_CONFLICT_FILES_LIST_RAW="${REBASE_TOOLS_DIRECTORY}/${REBASE_CONFLICT_FILES_LIST_RAW_FILE_NAME}"
REBASE_CONFLICT_FILES_LIST="${REBASE_TOOLS_DIRECTORY}/${REBASE_CONFLICT_FILES_LIST_FILE_NAME}"


######################################################################################################################################################################################################
# Define global script Environment Constants

SEARCHTERM="<<<<< HEAD"


######################################################################################################################################################################################################
# Process Rebase Conflict Files List

touch "${REBASE_CONFLICT_FILES_LIST}"
echo "Reading lines from Input File: ${REBASE_CONFLICT_FILES_LIST_RAW}"
while read -r LINE; do
    [[ -f "${LINE}" ]] && echo "File: ${LINE}" >> "${REBASE_CONFLICT_FILES_LIST}" || exit 1
    grep -nI "${SEARCHTERM}" "${LINE}" >> "${REBASE_CONFLICT_FILES_LIST}"
    echo -ne "."

done < "${REBASE_CONFLICT_FILES_LIST_RAW}"
echo -ne "\n"
echo "Wrote Grep search results to Output File: ${REBASE_CONFLICT_FILES_LIST}"
