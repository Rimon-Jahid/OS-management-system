#!/bin/bash

set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "Usage: suspend_process.sh <pid>" >&2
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
    echo "Error: PID must be a positive integer." >&2
    exit 1
fi

if [ "$pid" = "1" ] || [ "$pid" = "$$" ] || [ "$pid" = "$PPID" ]; then
    echo "Error: Cannot suspend a protected process." >&2
    exit 1
fi

if ! ps -p "$pid" -o pid= >/dev/null 2>&1; then
    echo "Error: Process with PID $pid does not exist." >&2
    exit 1
fi

if ! kill -STOP "$pid" 2>/dev/null; then
    echo "Error: Unable to suspend process $pid." >&2
    exit 1
fi

echo "Process $pid suspended successfully."
