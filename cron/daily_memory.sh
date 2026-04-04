#!/bin/bash
# Daily Memory & Learning Summary
# Se ejecuta cada día a las 9 AM

LOG="/root/.openclaw/workspace/cron/memory.log"
DATE=$(date '+%Y-%m-%d')

echo "[$DATE 09:00] Generating daily summary..." >> $LOG

# Generate and save summary
SUMMARY=$(python3 /root/.openclaw/workspace/scripts/alerts/memory_learning.py 2>&1)

# Save to history
echo "$SUMMARY" > /root/.openclaw/workspace/data/daily_summary_${DATE}.json

# Extract key insights for logging
echo "$SUMMARY" | python3 -c "
import json, sys
d = json.load(sys.stdin)
print('=== Resumen del Día ===')
print(f'Balance mensual: €{d[\"monthly_balance\"]:.2f}')
print()
print('Insights:')
for insight in d['spending_analysis'].get('insights', [])[:5]:
    print(f'  {insight}')
" >> $LOG

echo "[$DATE 09:00] Summary saved" >> $LOG
