
#!/usr/bin/env bash

set -u
printf "Time:      "; date '+%d %b %Y | %H:%M:%S'
printf "Hostname:  "; hostname
printf "Platform:  "; uname -srm
echo
echo "ROOT STORAGE"
df -h / 2>/dev/null || echo "Storage information unavailable"
echo
echo "SYSTEM UPTIME"
uptime 2>/dev/null || echo "Uptime unavailable"
