#!/usr/bin/env bash



for i in $(find . | grep -v "tmp\/" | grep -e "^.*\.py$" -e "^.*\.bash$" -e "^.*\.md$" -e "^.*\.yml$" -e "^.*\.yaml$"); do

    # echo "File: ${i}"
    MARKER_FOUND_RAW="$(grep -B 1 -E "^(([[:digit:]]){2}:){1}<<<<<<< HEAD$" "${i}")"
    if [[ "${MARKER_FOUND_RAW}" != "" ]]; then
        MARKER_FOUND="$(echo "${MARKER_FOUND_RAW}" | sed 's/\//\\\//g')"
        # echo -ne "${i}\n${MARKER_FOUND}\n" >> "${BORKED_CONFLICT_FILE_LIST}"
        echo "File: ${i}"
        echo "Marker: ${MARKER_FOUND}"
    fi

done
