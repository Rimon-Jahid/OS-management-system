#!/bin/bash

# 1. OS & Host Information
echo "OS_NAME=$(uname -s) $(uname -r)"
echo "ARCHITECTURE=$(uname -m)"
echo "HOST_NAME=$(hostname)"
echo "IP_ADDRESS=$(hostname -I | awk '{print $1}')"
echo "BOOT_TIME=$(uptime -s)"

# 2. CPU Information
CPU_MODEL=$(lscpu | grep "Model name:" | sed 's/Model name:[[:space:]]*//')
echo "CPU_MODEL=${CPU_MODEL:-Unknown Processor}"
echo "CPU_CORES=$(nproc)"

# 3. Motherboard & GPU Information
BOARD=$(cat /sys/devices/virtual/dmi/id/product_name 2>/dev/null)
echo "MOTHERBOARD=${BOARD:-VirtualBox / Standard PC}"

GPU=$(lspci 2>/dev/null | grep -iE 'vga|3d|display' | cut -d ':' -f3 | xargs)
echo "GPU=${GPU:-Standard Graphics}"

# 4. Root Disk Usage
DISK=$(df -h / | awk 'NR==2 {print "Total: " $2 " | Used: " $3 " (" $5 ") | Free: " $4}')
echo "ROOT_DISK=$DISK"
