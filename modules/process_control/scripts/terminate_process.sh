
#!/bin/bash

# Process Control Module
# Purpose: Safely terminate a process using its PID.

set -euo pipefail

# Validate argument count.
if [ "$#" -ne 1 ]; then
    echo "Usage: terminate_process.sh <PID>" >&2
    exit 1
fi

pid="$1"

# Validate positive integer PID.
if [[ ! "$pid" =~ ^[0-9]+$ ]]; then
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

# Protect critical and executing processes.
if [[ "$pid" == "1" || "$pid" == "$$" || "$pid" == "$PPID" ]]; then
    echo "Error: Cannot terminate a protected process." >&2
    exit 1
fi

# Check whether the process exists.
if ! ps -p "$pid" -o pid= >/dev/null 2>&1; then
    echo "Error: Process with PID $pid does not exist." >&2
    exit 1
fi

# Check whether the process can be signaled.
if ! kill -0 -- "$pid" 2>/dev/null; then
    echo "Error: Permission denied for PID $pid." >&2
    exit 1
fi

# Send graceful termination signal.
if kill -TERM -- "$pid" 2>/dev/null; then
    echo "SIGTERM successfully sent to process $pid."
else
    echo "Error: Unable to terminate process $pid." >&2
    exit 1
fi
