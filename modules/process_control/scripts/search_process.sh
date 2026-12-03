#!/bin/bash

# Process Control Module
# Purpose: Search running processes by name

set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "Usage: search_process.sh <process_name>" >&2
    exit 1
fi

process_name="$1"

if [ -z "$process_name" ]; then
    echo "Error: Process name cannot be empty." >&2
    exit 1
fi

ps -eo pid,ppid,user,stat,%cpu,%mem,comm --sort=-%cpu |
awk -v name="$process_name" '
    NR == 1 {
        print
        next
    }

    tolower($7) ~ tolower(name) {
        print
    }
'
