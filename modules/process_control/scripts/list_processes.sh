
#!/bin/bash

# Process Control Module
# Purpose: Display running processes in Ubuntu

set -euo pipefail

# Display process information
ps -eo pid,ppid,user,stat,%cpu,%mem,comm --sort=-%cpu
