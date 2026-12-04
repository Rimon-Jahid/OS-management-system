#!/bin/bash
# Process Control Module
# Purpose: Monitor CPU and memory usage of a process.

set -euo pipefail

# Validate arguments.
if [ "$#" -lt 1 ] || [ "$#" -gt 2 ]; then
    echo "Usage: monitor_process.sh <pid> [interval_seconds]" >&2
    exit 1
fi

pid="$1"
interval="${2:-1}"

if ! [[ "$pid" =~ ^[1-9][0-9]*$ ]]; then
    echo "Error: PID must be a positive integer." >&2
    exit 1
fi

if ! [[ "$interval" =~ ^[0-9]+$ ]] || \
   [ "$((10#$interval))" -lt 1 ] || \
   [ "$((10#$interval))" -gt 10 ]; then
    echo "Error: Interval must be between 1 and 10 seconds." >&2
    exit 1
fi

interval=$((10#$interval))

if [ ! -r "/proc/$pid/stat" ]; then
    echo "Error: Process with PID $pid does not exist." >&2
    exit 1
fi

# Read CPU time from /proc/PID/stat.
get_cpu_ticks() {
    local stat_line
    local stat_fields

    stat_line=$(<"/proc/$pid/stat")
    stat_line="${stat_line##*) }"

    read -r -a stat_fields <<< "$stat_line"

    if [ "${#stat_fields[@]}" -lt 13 ]; then
        echo "Error: Unable to read process CPU information." >&2
        return 1
    fi

    echo "$((stat_fields[11] + stat_fields[12]))"
}

# Take the first CPU measurement.
start_ticks=$(get_cpu_ticks)
start_time=$(date +%s%N)
ticks_per_second=$(getconf CLK_TCK)

# Wait for the sampling interval.
sleep "$interval"

# Take the second CPU measurement.
if [ ! -r "/proc/$pid/stat" ]; then
    echo "Error: Process ended during monitoring." >&2
    exit 1
fi

end_ticks=$(get_cpu_ticks)
end_time=$(date +%s%N)

# Calculate CPU usage.
cpu_percent=$(awk \
    -v start="$start_ticks" \
    -v end="$end_ticks" \
    -v start_time="$start_time" \
    -v end_time="$end_time" \
    -v ticks="$ticks_per_second" \
    'BEGIN {
        elapsed = (end_time - start_time) / 1000000000
        if (elapsed <= 0) {
            print "0.00"
        } else {
            printf "%.2f", ((end - start) / ticks / elapsed) * 100
        }
    }'
)

# Retrieve memory information.
memory_data=$(awk '
    $1 == "VmRSS:"  { rss = $2 }
    $1 == "VmSize:" { vmsize = $2 }
    END {
        print rss + 0, vmsize + 0
    }
' "/proc/$pid/status")

read -r rss_kb vmsize_kb <<< "$memory_data"

total_memory_kb=$(awk '
    $1 == "MemTotal:" { print $2; exit }
' /proc/meminfo)

if [ "$total_memory_kb" -le 0 ]; then
    echo "Error: Unable to read total system memory." >&2
    exit 1
fi

memory_percent=$(awk \
    -v rss="$rss_kb" \
    -v total="$total_memory_kb" \
    'BEGIN {
        printf "%.2f", (rss / total) * 100
    }'
)

# Output pipe-separated values for Python.
echo "$pid|$cpu_percent|$memory_percent|$rss_kb|$vmsize_kb"
