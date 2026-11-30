#!/usr/bin/env bash
############################################################################################################################################################################################################################
#
############################################################################################################################################################################################################################
# Notes:
#
# --repo ../$r guard --apply
#
# for r in juniper-ml juniper-harcot juniper-cascor juniper-data juniper-data-client juniper-cascor-client juniper-cascor-worker juniper-canopy juniper-deploy juniper-recurrence; do
#    echo "== $r"
#    python3 util/local_main_sync.py --repo ../$r guard --apply
# done
#
############################################################################################################################################################################################################################

############################################################################################################################################################################################################################
# Define the Script Environment Constants
DEVELOPMENT_DIR_NAME="Development"
DEVELOPMENT_DIR="${HOME}/${DEVELOPMENT_DIR_NAME}"

LANGUAGE_DIR_NAME="python"
LANGUAGE_DIR="${DEVELOPMENT_DIR}/${LANGUAGE_DIR_NAME}"

JUNIPER_DIR_NAME="Juniper"
JUNIPER_DIR="${LANGUAGE_DIR}/${JUNIPER_DIR_NAME}"

REPO_DIR_NAME="juniper-ml"
REPO_DIR="${JUNIPER_DIR}/${REPO_DIR_NAME}"

UTIL_DIR_NAME="util"
UTIL_DIR="${REPO_DIR}/${UTIL_DIR_NAME}"

ADHOC_DIR_NAME="ad-hoc"
ADHOC_DIR="${UTIL_DIR}/${ADHOC_DIR_NAME}"


############################################################################################################################################################################################################################
# Define the Sync Script Name and Path Constants
SYNC_SCRIPT_NAME="local_main_sync.py"
# SYNC_SCRIPT="${ADHOC_DIR}/${SYNC_SCRIPT_NAME}"
SYNC_SCRIPT="${UTIL_DIR}/${SYNC_SCRIPT_NAME}"


############################################################################################################################################################################################################################
# Define Script Constants
WORKING_DIR="${REPO_DIR}"

SYNC_SCRIPT_PARAMS_TOOL="guard"
SYNC_SCRIPT_PARAMS_APPLY="--apply"
SYNC_SCRIPT_PARAMS_REPO="--repo"

REPO_LIST=( "juniper-ml" "juniper-harcot" "juniper-cascor" "juniper-data" "juniper-data-client" "juniper-cascor-client" "juniper-cascor-worker" "juniper-canopy" "juniper-deploy" "juniper-recurrence" )


############################################################################################################################################################################################################################
# Perform Initial Script Operations
cd "${WORKING_DIR}" && git pull && echo "== Pulled the Latest Changes from the Remote Repository"

for r in "${REPO_LIST[@]}"; do
    echo "== $r"
    CURRENT_REPO="../${r}"
    echo "== Current Repository: ${CURRENT_REPO}"

    SYNC_SCRIPT_PARAMS="${SYNC_SCRIPT_PARAMS_REPO} ${CURRENT_REPO} ${SYNC_SCRIPT_PARAMS_TOOL} ${SYNC_SCRIPT_PARAMS_APPLY}" && echo "== Sync Script Parameters: ${SYNC_SCRIPT_PARAMS}"

    echo "python3 \"${SYNC_SCRIPT}\" ${SYNC_SCRIPT_PARAMS}"
    python3 "${SYNC_SCRIPT}" ${SYNC_SCRIPT_PARAMS}

    echo "== Applied Hooks to the Repository: ${r} Successfully"
done
echo "== All Hooks Applied Successfully"
