#!/bin/bash

set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "Usage: get_process_details.sh <PID>" >&2
    exit 1
fi

pid="$1"

if [[ ! "$pid" =~ ^[0-9]+$ ]]; then
    echo "Error: PID must be a positive integer." >&2
    exit 1
fi

while [[ "$pid" == 0* && "$pid" != "0" ]]; do
    pid="${pid#0}"
done

if [ "$pid" = "0" ]; then
    echo "Error: PID must be greater than zero." >&2
    exit 1
fi

if ! ps -p "$pid" -o pid= >/dev/null 2>&1; then
    echo "Error: Process with PID $pid does not exist." >&2
    exit 1
fi

LC_ALL=C ps -p "$pid" \
    -o pid,ppid,user,stat,%cpu,%mem,vsz,rss,lstart,etime,comm \
    --no-headers |
awk '{
    for (i = 1; i <= 8; i++) {
        printf "%s|", $i
    }

    printf "%s %s %s %s %s|%s|", $9, $10, $11, $12, $13, $14

    for (i = 15; i <= NF; i++) {
        printf "%s%s", (i == 15 ? "" : " "), $i
    }

    printf "\n"
}'
