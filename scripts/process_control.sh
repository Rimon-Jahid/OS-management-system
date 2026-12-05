
#!/bin/bash
set -euo pipefail

# Cross-platform Process Control
# Supported: macOS and Linux / Ubuntu

OS_TYPE="$(uname -s)"

show_usage() {
    echo "Usage: bash process_control.sh <operation> [arguments]"
    echo "Operations: list, search, details, monitor, terminate, suspend, resume"
}

# ---------------- PROCESS LIST ----------------

get_process_list() {
    LC_ALL=C ps -A \
        -o pid=,ppid=,user=,stat=,%cpu=,%mem=,comm= |
        sort -k5,5nr
}

validate_pid() {
    local pid="$1"

    if [[ ! "$pid" =~ ^[0-9]+$ ]] || [[ "$pid" =~ ^0+$ ]]; then
        echo "Error: PID must be a positive integer." >&2
        return 1
    fi

    while [[ "$pid" == 0* ]]; do
        pid="${pid#0}"
    done

    echo "$pid"
}

check_process() {
    local pid="$1"

    if ! ps -p "$pid" -o pid= 2>/dev/null | grep -q '[0-9]'; then
        echo "Error: Process $pid does not exist." >&2
        return 1
    fi
}

check_protected() {
    local pid="$1"

    if [[ "$pid" == "1" || "$pid" == "$$" || "$pid" == "$PPID" ]]; then
        echo "Error: This is a protected system/application process." >&2
        return 1
    fi
}

# ---------------- OPERATIONS ----------------

operation="${1:-}"

if [[ "$#" -gt 0 ]]; then
    shift
fi

case "$operation" in

    list)
        if [[ "$#" -ne 0 ]]; then
            echo "Usage: process_control.sh list" >&2
            exit 1
        fi

        echo "PID PPID USER STAT CPU MEM COMMAND"
        get_process_list
        ;;

    search)
        if [[ "$#" -ne 1 || -z "$1" ]]; then
            echo "Usage: process_control.sh search <process_name>" >&2
            exit 1
        fi

        echo "PID PPID USER STAT CPU MEM COMMAND"

        get_process_list |
        awk -v name="$1" '
            tolower($7) ~ tolower(name) {
                print
            }
        '
        ;;

    details)
        if [[ "$#" -ne 1 ]]; then
            echo "Usage: process_control.sh details <PID>" >&2
            exit 1
        fi

        pid="$(validate_pid "$1")"
        check_process "$pid"

        LC_ALL=C ps -p "$pid" \
            -o pid=,ppid=,user=,stat=,%cpu=,%mem=,vsz=,rss=,lstart=,etime=,comm= |
        awk '{
            start = $9 " " $10 " " $11 " " $12 " " $13

            command = $15
            for (i = 16; i <= NF; i++)
                command = command " " $i

            printf "%s|%s|%s|%s|%s|%s|%s|%s|%s|%s|%s\n",
                $1,$2,$3,$4,$5,$6,$7,$8,start,$14,command
        }'
        ;;

    monitor)
        if [[ "$#" -lt 1 || "$#" -gt 2 ]]; then
            echo "Usage: process_control.sh monitor <PID> [interval]" >&2
            exit 1
        fi

        pid="$(validate_pid "$1")"
        interval="${2:-1}"

        if [[ ! "$interval" =~ ^[0-9]+$ ]] ||
           (( interval < 1 || interval > 10 )); then
            echo "Error: Interval must be between 1 and 10 seconds." >&2
            exit 1
        fi

        check_process "$pid"

        # Take a sample after the requested interval.
        sleep "$interval"

        check_process "$pid"

        LC_ALL=C ps -p "$pid" \
            -o %cpu=,%mem=,rss=,vsz= |
        awk -v pid="$pid" '
            NF >= 4 {
                printf "%s|%.2f|%.2f|%d|%d\n",
                    pid,$1,$2,$3,$4
                found=1
            }
            END {
                if (!found)
                    exit 1
            }
        '
        ;;

    terminate|suspend|resume)
        if [[ "$#" -ne 1 ]]; then
            echo "Usage: process_control.sh $operation <PID>" >&2
            exit 1
        fi

        pid="$(validate_pid "$1")"

        check_protected "$pid"
        check_process "$pid"

        case "$operation" in

            terminate)
                if kill -TERM "$pid" 2>/dev/null; then
                    echo "SIGTERM successfully sent to process $pid."
                else
                    echo "Error: Unable to terminate process $pid. Check permissions." >&2
                    exit 1
                fi
                ;;

            suspend)
                if kill -STOP "$pid" 2>/dev/null; then
                    echo "Process $pid suspended successfully."
                else
                    echo "Error: Unable to suspend process $pid." >&2
                    exit 1
                fi
                ;;

            resume)
                if kill -CONT "$pid" 2>/dev/null; then
                    echo "Process $pid resumed successfully."
                else
                    echo "Error: Unable to resume process $pid." >&2
                    exit 1
                fi
                ;;

        esac
        ;;

    *)
        show_usage >&2
        exit 1
        ;;

esac
