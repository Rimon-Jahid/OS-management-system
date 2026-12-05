#!/usr/bin/env bash
# Small portable host snapshot. Live charts are rendered by dashboard_page.py.
set -u
printf 'NEXUS DASHBOARD SNAPSHOT\n========================\n'
printf 'Timestamp: '; date
printf 'Hostname:  '; hostname
printf 'Platform:  '; uname -srm
printf '\nRoot filesystem:\n'
df -h / 2>&1 || true
printf '\nUptime:\n'
uptime 2>&1 || true
