#!/bin/bash

OS_NAME="Unavailable"
CPU_MODEL="Unknown"
CPU_CORES="Unavailable"
IP_ADDRESS="Unavailable"
BOARD="Unavailable"
GPU="Unavailable"

if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS_NAME="${PRETTY_NAME:-Linux}"
else
    OS_NAME="$(uname -s)"
fi

echo "OS_NAME=$OS_NAME"
echo "ARCHITECTURE=$(uname -m)"
echo "HOST_NAME=$(hostname)"

if [ -r /proc/cpuinfo ]; then
    CPU_MODEL=$(awk -F ': ' '/model name/ {print $2; exit}' /proc/cpuinfo)
elif command -v sysctl >/dev/null 2>&1; then
    CPU_MODEL=$(sysctl -n machdep.cpu.brand_string 2>/dev/null)
fi

echo "CPU_MODEL=${CPU_MODEL:-Unknown}"

if command -v nproc >/dev/null 2>&1; then
    CPU_CORES=$(nproc)
elif command -v sysctl >/dev/null 2>&1; then
    CPU_CORES=$(sysctl -n hw.logicalcpu 2>/dev/null)
fi

echo "CPU_CORES=${CPU_CORES:-Unavailable}"

if command -v hostname >/dev/null 2>&1; then
    IP_ADDRESS=$(hostname -I 2>/dev/null | awk '{print $1}')
fi

if [ -z "$IP_ADDRESS" ] && command -v ipconfig >/dev/null 2>&1; then
    IP_ADDRESS=$(ipconfig getifaddr en0 2>/dev/null)
fi

echo "IP_ADDRESS=${IP_ADDRESS:-Unavailable}"

if [ -r /sys/class/dmi/id/board_name ]; then
    BOARD=$(cat /sys/class/dmi/id/board_name)
elif command -v system_profiler >/dev/null 2>&1; then
    BOARD=$(system_profiler SPHardwareDataType 2>/dev/null |
        awk -F ': ' '/Model Name/ {print $2; exit}')
fi

echo "MOTHERBOARD=${BOARD:-Unavailable}"

if command -v lspci >/dev/null 2>&1; then
    GPU=$(lspci 2>/dev/null |
        grep -Ei 'VGA compatible controller|3D controller|Display controller' |
        head -n 1)
elif command -v system_profiler >/dev/null 2>&1; then
    GPU=$(system_profiler SPDisplaysDataType 2>/dev/null |
        awk -F ': ' '/Chipset Model/ {print $2; exit}')
fi

echo "GPU=${GPU:-Unavailable}"

exit 0
