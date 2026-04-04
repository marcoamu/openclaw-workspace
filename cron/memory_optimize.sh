#!/bin/bash
# Reduce memory usage when high

MEM_USAGE=$(free | awk '/Mem:/ {printf "%.0f", $3/$2 * 100}')

if [ "$MEM_USAGE" -gt 80 ]; then
    echo "High memory usage: $MEM_USAGE%, optimizing..."
    
    # Restart Node services to free memory
    systemctl restart netdata 2>/dev/null || true
    
    # Clear disk cache
    sync && echo 3 > /proc/sys/vm/drop_caches 2>/dev/null || true
fi
