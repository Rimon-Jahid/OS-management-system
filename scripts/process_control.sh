#!/usr/bin/env bash
# Send a signal to a single validated PID. GUI requests explicit confirmation.
set -euo pipefail
action="${1:-}"
pid="${2:-}"
if [[ ! "$pid" =~ ^[0-9]+$ ]] || (( pid <= 1 )); then
  echo "Error: provide a valid PID greater than 1." >&2
  exit 2
fi
case "$action" in
  suspend) kill -STOP "$pid"; echo "Suspend signal sent to PID $pid." ;;
  resume) kill -CONT "$pid"; echo "Resume signal sent to PID $pid." ;;
  terminate) kill -TERM "$pid"; echo "Termination signal sent to PID $pid (graceful)." ;;
  *) echo "Usage: $0 {suspend|resume|terminate} PID" >&2; exit 2 ;;
esac
