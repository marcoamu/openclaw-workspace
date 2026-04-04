#!/bin/bash
# Smart Alerts Cron - Cada hora
# Analiza finanzas, crypto y genera alertas

LOG="/root/.openclaw/workspace/cron/alerts.log"
DATE=$(date '+%Y-%m-%d %H:%M')

echo "[$DATE] Running smart alerts..." >> $LOG

# Run alert analysis
RESULT=$(python3 /root/.openclaw/workspace/scripts/alerts/smart_alerts.py 2>&1)

# Check if there are alerts
ALERTS_COUNT=$(echo "$RESULT" | python3 -c "import json,sys; d=json.load(sys.stdin); print(len(d.get('action_items', [])))" 2>/dev/null)

if [ "$ALERTS_COUNT" -gt 0 ]; then
    echo "[$DATE] ⚠️ $ALERTS_COUNT alerts detected" >> $LOG
    echo "$RESULT" >> /root/.openclaw/workspace/cron/alerts_history.log
else
    echo "[$DATE] ✅ No critical alerts" >> $LOG
fi

echo "$RESULT" | python3 -c "
import json, sys
d = json.load(sys.stdin)
if d.get('action_items'):
    print('📋 Action Items:')
    for item in d['action_items']:
        print(f'  - {item}')
if d.get('trading_signals'):
    print('📈 Trading Signals:')
    for s in d['trading_signals']:
        print(f\"  {s['asset']}: {s['signal']} ({s['change']:+.2f}%)\")
" 2>/dev/null

echo "[$DATE] Done" >> $LOG
