#!/usr/bin/env bash
# Read-only diagnostics. No cleanup, package installation or configuration changes.
set -u
action="${1:-diagnostics}"
case "$action" in
  diagnostics)
    printf 'SYSTEM DIAGNOSTICS\n==================\n'
    printf 'Date: '; date
    printf 'Host: '; hostname
    printf 'Kernel: '; uname -a
    printf '\nUptime and load:\n'; uptime 2>&1 || true
    printf '\nDisk usage:\n'; df -h 2>&1 || true
    ;;
  storage)
    printf 'STORAGE OVERVIEW\n================\n'
    df -h 2>&1 || true
    ;;
  network)
    printf 'NETWORK OVERVIEW\n=================\n'
    if command -v ip >/dev/null 2>&1; then
      ip -brief address 2>&1 || true
    elif command -v ifconfig >/dev/null 2>&1; then
      ifconfig 2>&1 || true
    else
      echo 'No supported network inspection command found.'
    fi
    ;;
  *) echo 'Usage: system_management.sh {diagnostics|storage|network}' >&2; exit 2 ;;
esac
