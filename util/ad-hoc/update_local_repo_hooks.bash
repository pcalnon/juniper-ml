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
export DEVELOPMENT_DIR_NAME="Development"
export DEVELOPMENT_DIR="${HOME}/${DEVELOPMENT_DIR_NAME}"

export LANGUAGE_DIR_NAME="python"
export LANGUAGE_DIR="${DEVELOPMENT_DIR}/${LANGUAGE_DIR_NAME}"

export JUNIPER_DIR_NAME="Juniper"
export JUNIPER_DIR="${LANGUAGE_DIR}/${JUNIPER_DIR_NAME}"

export REPO_DIR_NAME="juniper-ml"
export REPO_DIR="${JUNIPER_DIR}/${REPO_DIR_NAME}"

export UTIL_DIR_NAME="util"
export UTIL_DIR="${REPO_DIR}/${UTIL_DIR_NAME}"

export ADHOC_DIR_NAME="ad-hoc"
export ADHOC_DIR="${UTIL_DIR}/${ADHOC_DIR_NAME}"


############################################################################################################################################################################################################################
# Define the Sync Script Name and Path Constants
export SYNC_SCRIPT_NAME="local_main_sync.py"
# SYNC_SCRIPT="${ADHOC_DIR}/${SYNC_SCRIPT_NAME}"
export SYNC_SCRIPT="${UTIL_DIR}/${SYNC_SCRIPT_NAME}"


############################################################################################################################################################################################################################
# Define Script Constants
export WORKING_DIR="${REPO_DIR}"

export SYNC_SCRIPT_PARAMS_TOOL="guard"
export SYNC_SCRIPT_PARAMS_APPLY="--apply"
export SYNC_SCRIPT_PARAMS_REPO="--repo"

export REPO_LIST=( "juniper-ml" "juniper-harcot" "juniper-cascor" "juniper-data" "juniper-data-client" "juniper-cascor-client" "juniper-cascor-worker" "juniper-canopy" "juniper-deploy" "juniper-recurrence" )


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
