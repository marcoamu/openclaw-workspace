#!/bin/bash
# Weekly cleanup script
# Runs every Sunday at 2 AM

LOG="/root/.openclaw/workspace/cron/cleanup.log"
DATE=$(date '+%Y-%m-%d')

echo "[$DATE] Running weekly cleanup..." >> $LOG

# Clean Docker
docker system prune -af >> $LOG 2>&1

# Clean logs
journalctl --vacuum-size=200M >> $LOG 2>&1

# Clean npm cache
npm cache clean --force >> $LOG 2>&1

# Clean temp files
rm -rf /tmp/*.log /tmp/*.tmp >> $LOG 2>&1

# Clean old backups (keep 7 days)
find /root/.openclaw/workspace/backups -name "*.sql" -mtime +7 -delete >> $LOG 2>&1

# Clean old cache files
find /tmp -name "*.cache" -mtime +3 -delete >> $LOG 2>&1

echo "[$DATE] Cleanup completed" >> $LOG
