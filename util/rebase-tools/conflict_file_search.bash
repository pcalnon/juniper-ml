#!/usr/bin/env bash



for i in $(find . | grep -v "tmp\/" | grep -e "^.*\.py$" -e "^.*\.bash$" -e "^.*\.md$" -e "^.*\.yml$" -e "^.*\.yaml$"); do

    # echo "File: ${i}"
    MARKER_FOUND="$(grep -E "^(<<<<<<< HEAD){1}$" "${i}")"
    if [[ "${MARKER_FOUND_RAW}" != "" ]]; then
        # echo -ne "${i}\n${MARKER_FOUND}\n" >> "${BORKED_CONFLICT_FILE_LIST}"
        echo "File: ${i}"
        echo "Marker: ${MARKER_FOUND}"
    fi

done
