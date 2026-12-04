
#!/bin/bash

# Process Control Module
# Purpose: Retrieve detailed information about a process.

set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "Usage: get_process_details.sh <PID>" >&2
    exit 1
fi

pid="$1"

# Validate PID.
if [[ ! "$pid" =~ ^[0-9]+$ ]] || [[ "$pid" == "0" ]]; then
    echo "Error: PID must be a positive integer." >&2
    exit 1
fi

# Normalize leading zeros.
while [[ "$pid" == 0* && "$pid" != "0" ]]; do
    pid="${pid#0}"
done

if [[ "$pid" == "0" ]]; then
    echo "Error: PID must be greater than zero." >&2
    exit 1
fi

# Check process existence.
if ! ps -p "$pid" -o pid= >/dev/null 2>&1; then
    echo "Error: Process with PID $pid does not exist." >&2
    exit 1
fi

# Display detailed process information in a Python-friendly format.
LC_ALL=C ps -p "$pid" \
   -o pid,ppid,user,stat,%cpu,%mem,vsz,rss,lstart,etime,comm \
   --no-headers |
awk '{
    # Print the first 8 fields.
    for (i = 1; i <= 8; i++) {
        printf "%s|", $i
    }

    # Print process start time and elapsed time.
    printf "%s %s %s %s %s|%s|", $9, $10, $11, $12, $13, $14

    # Print the command name.
    for (i = 15; i <= NF; i++) {
        printf "%s%s", (i == 15 ? "" : " "), $i
    }

    printf "\n"
}'
