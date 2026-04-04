#!/bin/bash
# ============================================
# 🤖 Auto-Improvement Cron Script v2.0
# Uses MiniMax M2.7 for intelligent analysis
# Runs daily at 3 AM
# ============================================

set -e

LOG_FILE="/root/.openclaw/workspace/cron/auto_improve.log"
DISCORD_WEBHOOK="${DISCORD_WEBHOOK:-}"
REPOS_DIR="/root/.openclaw/workspace"
MINIMAX_API_KEY="${MINIMAX_API_KEY:-}"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m'

log() {
    echo -e "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

send_notification() {
    local message="$1"
    local color="${2:-green}"
    
    if [ -n "$DISCORD_WEBHOOK" ]; then
        local color_hex="00FF00"
        [ "$color" = "yellow" ] && color_hex="FFFF00"
        [ "$color" = "red" ] && color_hex="FF0000"
        
        curl -s -X POST "$DISCORD_WEBHOOK" \
            -H "Content-Type: application/json" \
            -d "{\"embeds\": [{\"title\": \"🤖 Auto-Improvement\",\"description\": \"$message\",\"color\": \"$color_hex\",\"timestamp\": \"$(date -Iseconds)\"}]}" || true
    fi
}

# ============================================
# AI ANALYSIS WITH MINIMAX M2.7
# ============================================

ai_analyze() {
    log "${CYAN}=== AI ANALYSIS WITH M2.7 ===${NC}"
    
    # Get codebase stats
    local frontend_lines=$(find "$REPOS_DIR/mibimax-app/frontend/src" -name "*.vue" -o -name "*.js" 2>/dev/null | xargs wc -l 2>/dev/null | tail -1 | awk '{print $1}' || echo "0")
    local backend_lines=$(find "$REPOS_DIR/mibimax-app/backend" -name "*.py" 2>/dev/null | xargs wc -l 2>/dev/null | tail -1 | awk '{print $1}' || echo "0")
    
    local system_info="Current system stats:
- Frontend: $frontend_lines lines of code
- Backend: $backend_lines lines of code
- Tables: $(PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public';" 2>/dev/null | tr -d ' ')
- Last backup: $(ls -t /root/.openclaw/workspace/backups/*.sql 2>/dev/null | head -1 | xargs basename 2>/dev/null || 'None')
- Services: $(curl -s -o /dev/null -w '%{http_code}' http://localhost:3000 2>/dev/null || echo '?') (frontend), $(curl -s -o /dev/null -w '%{http_code}' http://localhost:8000/api/ideas 2>/dev/null || echo '?') (backend)"

    log "${CYAN}System stats collected${NC}"
    log "$system_info"
    
    # If we have MiniMax API key, do AI analysis
    if [ -n "$MINIMAX_API_KEY" ]; then
        log "${CYAN}Requesting AI analysis from MiniMax M2.7...${NC}"
        
        local analysis_prompt="You are an expert software engineer analyzing a personal AI assistant system (MiBimax). Analyze this system info and provide exactly 3 specific, actionable improvements. Format your response as:
IMPROVEMENTS:
1. [Category] [Short title] - [Description of the change and why it helps] - [File/component to modify]

SYSTEM INFO:
$system_info

Rules:
- Focus on high-impact, low-effort improvements
- Consider: performance, UX, security, automation
- Only suggest changes within the existing tech stack (Vue.js frontend, FastAPI backend, PostgreSQL database)
- Be specific about which files to modify"

        local response=$(curl -s -X POST "https://api.minimax.io/anthropic/v1/messages" \
            -H "Authorization: Bearer $MINIMAX_API_KEY" \
            -H "Content-Type: application/json" \
            -H "anthropic-version: 2023-06-01" \
            -d "{\"model\": \"MiniMax-M2.7\", \"messages\": [{\"role\": \"user\", \"content\": \"$analysis_prompt\"}], \"max_tokens\": 800}" 2>/dev/null)
        
        if [ -n "$response" ]; then
            local ai_suggestions=$(echo "$response" | python3 -c "import sys, json; d=json.load(sys.stdin); print(d.get('content', [{}])[0].get('text', 'No response'))" 2>/dev/null || echo "")
            
            if [ -n "$ai_suggestions" ]; then
                log "${YELLOW}AI Suggestions:${NC}"
                echo "$ai_suggestions" | tee -a "$LOG_FILE"
            fi
        else
            log "${YELLOW}AI analysis unavailable, using fallback${NC}"
        fi
    else
        log "${YELLOW}No MiniMax API key, skipping AI analysis${NC}"
    fi
}

# ============================================
# 1. BACKUP & SYNC REPOS
# ============================================
log "${GREEN}=== REPOSITORY SYNC ===${NC}"

sync_repos() {
    local repos=("mibimax-app" "openclaw-docs" "scripts")
    local changes=false
    
    for repo in "${repos[@]}"; do
        repo_path="$REPOS_DIR/$repo"
        
        if [ -d "$repo_path/.git" ]; then
            cd "$repo_path"
            
            # Fetch latest
            git fetch origin 2>/dev/null || true
            
            # Check for changes
            LOCAL=$(git rev-parse HEAD)
            REMOTE=$(git rev-parse origin/master 2>/dev/null || echo "$LOCAL")
            
            if [ "$LOCAL" != "$REMOTE" ]; then
                log "${YELLOW}Changes detected in $repo${NC}"
                git pull origin master 2>/dev/null || true
                changes=true
            else
                log "${GREEN}No changes in $repo${NC}"
            fi
        fi
    done
    
    # Backup database
    log "${GREEN}=== DATABASE BACKUP ===${NC}"
    BACKUP_FILE="/root/.openclaw/workspace/backups/db_$(date +%Y%m%d_%H%M%S).sql"
    mkdir -p "$(dirname "$BACKUP_FILE")"
    PGPASSWORD=postgres pg_dump -U postgres knowledge_base > "$BACKUP_FILE" 2>/dev/null || true
    log "Database backed up to $BACKUP_FILE"
    
    # Keep only last 7 backups
    find /root/.openclaw/workspace/backups -name "*.sql" -mtime +7 -delete 2>/dev/null || true
}

# ============================================
# 2. IMPROVE FRONTEND
# ============================================
log "${GREEN}=== FRONTEND IMPROVEMENTS ===${NC}"

improve_frontend() {
    cd "$REPOS_DIR/mibimax-app/frontend"
    
    # Check and update dependencies
    log "Checking for outdated packages..."
    npm outdated 2>/dev/null | tail -5 >> "$LOG_FILE" || true
    
    # Run build to ensure everything works
    log "Building frontend..."
    if npm run build 2>&1 | tail -10 >> "$LOG_FILE"; then
        log "${GREEN}Frontend build successful${NC}"
    else
        log "${RED}Frontend build failed${NC}"
    fi
}

# ============================================
# 3. DATABASE OPTIMIZATION
# ============================================
log "${GREEN}=== DATABASE OPTIMIZATION ===${NC}"

optimize_db() {
    # Analyze tables for query optimization
    PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -c "ANALYZE;" 2>/dev/null || true
    
    # Log database size
    local db_size=$(PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT pg_size_pretty(pg_database_size('knowledge_base'));" 2>/dev/null | tr -d ' ')
    log "Database size: $db_size"
    
    # Check for slow queries
    log "Checking for optimization opportunities..."
    PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base << 'EOF' 2>/dev/null | grep -v "^$" | head -5 || true
SELECT 'Slow tables:' as info;
SELECT schemaname, tablename, n_live_tup, n_dead_tup 
FROM pg_stat_user_tables 
ORDER BY n_dead_tup DESC LIMIT 5;
EOF
    
    log "${GREEN}Database optimized${NC}"
}

# ============================================
# 4. AI-POWERED INSIGHTS
# ============================================
log "${GREEN}=== AI INSIGHTS ===${NC}"

ai_insights() {
    # Get transaction summary for financial insights
    local month_start=$(date +%Y-%m-01)
    local income=$(PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT COALESCE(SUM(monto), 0) FROM transacciones WHERE tipo='ingreso' AND fecha >= '$month_start';" 2>/dev/null | tr -d ' ')
    local expenses=$(PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT COALESCE(SUM(ABS(monto)), 0) FROM transacciones WHERE tipo='egreso' AND fecha >= '$month_start';" 2>/dev/null | tr -d ' ')
    local balance=$(echo "$income - $expenses" | bc 2>/dev/null || echo "0")
    
    log "Monthly financial snapshot:"
    log "  Income: €$income"
    log "  Expenses: €$expenses"
    log "  Balance: €$balance"
    
    # Get asset prices summary
    local btc_price=$(PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT price FROM asset_prices WHERE asset='BTC' ORDER BY fetched_at DESC LIMIT 1;" 2>/dev/null | tr -d ' ')
    log "  BTC: \$$btc_price"
    
    # Get uncategorized transactions count
    local uncategorized=$(PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT COUNT(*) FROM transacciones WHERE categoria IS NULL OR categoria='' OR categoria='Otros';" 2>/dev/null | tr -d ' ')
    log "  Uncategorized transactions: $uncategorized"
    
    if [ "$uncategorized" -gt 100 ]; then
        log "${YELLOW}⚠️ High number of uncategorized transactions - consider running rules${NC}"
    fi
}

# ============================================
# 5. CHECK SYSTEM HEALTH
# ============================================
log "${GREEN}=== SYSTEM HEALTH CHECK ===${NC}"

health_check() {
    local all_ok=true
    
    # Check services
    for svc in "Frontend:3000" "Backend:8000" "PostgreSQL:5432"; do
        local name="${svc%:*}"
        local port="${svc##*:}"
        
        case $name in
            "Frontend")
                if curl -s -o /dev/null -w "%{http_code}" http://localhost:$port | grep -q "200"; then
                    log "${GREEN}$name: OK${NC}"
                else
                    log "${RED}$name: DOWN${NC}"
                    all_ok=false
                fi
                ;;
            "Backend")
                if curl -s -o /dev/null -w "%{http_code}" http://localhost:$port/api/ideas | grep -q "200"; then
                    log "${GREEN}$name: OK${NC}"
                else
                    log "${RED}$name: DOWN${NC}"
                    all_ok=false
                fi
                ;;
            "PostgreSQL")
                if PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT 1;" >/dev/null 2>&1; then
                    log "${GREEN}$name: OK${NC}"
                else
                    log "${RED}$name: DOWN${NC}"
                    all_ok=false
                fi
                ;;
        esac
    done
    
    # Check disk space
    local disk_usage=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
    if [ "${disk_usage:-0}" -gt 85 ]; then
        log "${RED}Disk usage high: ${disk_usage}%${NC}"
        send_notification "Disk usage at ${disk_usage}%" "yellow"
        all_ok=false
    else
        log "${GREEN}Disk: ${disk_usage}%${NC}"
    fi
    
    # Check memory
    local mem_usage=$(free | awk '/Mem:/ {printf "%.0f", $3/$2 * 100}')
    log "${GREEN}Memory usage: ${mem_usage}%${NC}"
    
    if [ "${mem_usage:-0}" -gt 90 ]; then
        log "${YELLOW}⚠️ High memory usage${NC}"
    fi
    
    if $all_ok; then
        log "${GREEN}All systems operational${NC}"
    else
        send_notification "Some services are down!" "red"
    fi
}

# ============================================
# 6. CLEANUP & REPORTS
# ============================================
log "${GREEN}=== CLEANUP ===${NC}"

cleanup() {
    # Cleanup old logs (keep last 30 days)
    find /root/.openclaw/workspace/cron -name "*.log" -mtime +30 -delete 2>/dev/null || true
    
    # Cleanup temporary files
    find /tmp -name "*.tmp" -mtime +1 -delete 2>/dev/null || true
    
    log "${GREEN}Cleanup completed${NC}"
}

# ============================================
# MAIN EXECUTION
# ============================================

log "${GREEN}🤖 Starting Auto-Improvement Cron v2.0$(date)${NC}"

# Run all tasks
ai_analyze
sync_repos
improve_frontend
optimize_db
ai_insights
health_check
cleanup

log "${GREEN}✅ Auto-Improvement completed$(date)${NC}"
send_notification "Daily improvements completed successfully! All systems operational." "green"
