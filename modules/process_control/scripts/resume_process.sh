#!/bin/bash
# Process Control Module
# Purpose: Resume a suspended process.

set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "Usage: resume_process.sh <pid>" >&2
    exit 1
fi

pid="$1"

if ! [[ "$pid" =~ ^[0-9]+$ ]] || [ "$((10#$pid))" -eq 0 ]; then
    echo "Error: PID must be a positive integer." >&2
    exit 1
fi

pid=$((10#$pid))

if [ "$pid" -eq 1 ] || [ "$pid" -eq "$$" ] || [ "$pid" -eq "$PPID" ]; then
    echo "Error: Cannot resume a protected process." >&2
    exit 1
fi

if ! ps -p "$pid" -o pid= >/dev/null 2>&1; then
    echo "Error: Process with PID $pid does not exist." >&2
    exit 1
fi

if ! kill -CONT "$pid" 2>/dev/null; then
    echo "Error: Unable to resume process $pid." >&2
    exit 1
fi

echo "Process $pid resumed successfully."
