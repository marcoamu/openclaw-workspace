#!/bin/bash
# Auto-Restart Services - v2
# Checks every 2 minutes and restarts if down

LOG="/root/.openclaw/workspace/cron/services.log"
DATE=$(date '+%Y-%m-%d %H:%M')

restart_service() {
    local name=$1
    local port=$2
    local start_cmd=$3
    
    if ! ss -tlnp | grep -q ":$port "; then
        echo "[$DATE] 🔴 $name caído, reiniciando..." >> $LOG
        eval "$start_cmd"
        sleep 5
        if ss -tlnp | grep -q ":$port "; then
            echo "[$DATE] ✅ $name reiniciado" >> $LOG
            return 0
        else
            echo "[$DATE] ❌ Error reiniciando $name" >> $LOG
            return 1
        fi
    fi
    return 0
}

# Backend mibimax
restart_service "Backend" 8000 "cd /root/.openclaw/workspace/mibimax-app/backend && nohup python3 -c 'from server import app; import uvicorn; uvicorn.run(app, host=\"0.0.0.0\", port=8000)' > /tmp/backend.log 2>&1 &"

# Frontend mibimax
restart_service "Frontend" 3000 "cd /root/.openclaw/workspace/mibimax-app/frontend && nohup npm run dev -- --host 0.0.0.0 > /tmp/frontend.log 2>&1 &"

# Log status
if ss -tlnp | grep -q ":8000 " && ss -tlnp | grep -q ":3000 "; then
    echo "[$DATE] ✅ Todos los servicios OK" >> $LOG
else
    echo "[$DATE] ⚠️ Servicios verificados" >> $LOG
fi
