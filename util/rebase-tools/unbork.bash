#!/usr/bin/env bash

# Create empty output file
BORKED_CONFLICT_FILE_LIST="./rebase_conflict_file_list-borked.txt"
touch "${BORKED_CONFLICT_FILE_LIST}"
cat /dev/null > "${BORKED_CONFLICT_FILE_LIST}"

# Move into working directory
WORKING_DIR="${HOME}/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
cd "${WORKING_DIR}" || exit 1

# switch to \n as Internal Field Separator
OLD_IFS="${IFS}"
IFS=$'{\n}'

# Remove borked lines from files
for i in $(find . | grep -v "tmp\/" | grep -e "^.*\.py$" -e "^.*\.bash$" -e "^.*\.md$" -e "^.*\.yml$" -e "^.*\.yaml$"); do
    # echo "File: ${i}"
    MARKER_FOUND_RAW="$(grep -B 1 -E "^(([[:digit:]]){2}:){1}<<<<<<< HEAD$" "${i}")"
    if [[ "${MARKER_FOUND_RAW}" != "" ]]; then
        MARKER_FOUND="$(echo "${MARKER_FOUND_RAW}" | sed 's/\//\\\//g')"
        echo -ne "${i}\n${MARKER_FOUND}\n" >> "${BORKED_CONFLICT_FILE_LIST}"
        echo "File: ${i}"
        echo "Marker: ${MARKER_FOUND}"
        for j in ${MARKER_FOUND}; do
            echo "Line: ${j}, File: ${i}"
            # echo "sed -i \"s/${j}//g\" \"${i}\""
            # echo "sed -i \"s/${i}//g\" \"${i}\""
            echo "sed -i \"s/${j}//g\" \"${i}\"" >> "${BORKED_CONFLICT_FILE_LIST}"
            echo "sed -i \"s/${j}//g\" \"${i}\""
            sed -i "s/${j}//g" "${i}"
            echo "Searching for remaining borked lines:"
            grep -B 1 -E "^(([[:digit:]]){2}:){1}<<<<<<< HEAD$" "${i}"
            # exit 0
        done
        grep -B 1 -E "^(([[:digit:]]){2}:){1}<<<<<<< HEAD$" "${i}"
        # exit 0
    fi
done

# Restore Internal Field Separator
IFS="${OLD_IFS}"
