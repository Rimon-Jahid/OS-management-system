#!/usr/bin/env bash
# Read-only process inventory. Filtering and sorting are handled in the GUI.
set -u
if [[ "$(uname -s)" == "Darwin" ]]; then
  ps -axo pid,ppid,%cpu,%mem,state,comm
else
  ps -eo pid,ppid,%cpu,%mem,state,comm --sort=-%cpu
fi
