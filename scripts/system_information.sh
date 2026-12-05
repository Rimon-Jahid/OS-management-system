#!/usr/bin/env bash
# Portable host and operating-system information.
set -u
printf 'SYSTEM INFORMATION\n===================\n'
printf 'Hostname:       '; hostname
printf 'Kernel:         '; uname -s
printf 'Kernel release: '; uname -r
printf 'Kernel build:   '; uname -v
printf 'Architecture:   '; uname -m
printf 'Current user:   '; whoami
printf 'Date:           '; date
if command -v getconf >/dev/null 2>&1; then
  printf 'Logical CPUs:   '; getconf _NPROCESSORS_ONLN 2>/dev/null || true
fi
if [[ -r /etc/os-release ]]; then
  . /etc/os-release
  printf 'Distribution:   %s\n' "${PRETTY_NAME:-unknown}"
fi
