#!/bin/bash
# ============================================
# 📊 Daily Report Script con Playwright
# Sends summary to Telegram at 8 AM
# ============================================

export MINIMAX_API_KEY="sk-cp-GqHpEplSm4tcY6gLqJvCVyLQgu-Sv7BRQyIs3gD1wHlJm8gFQACI1Pl-XLM8jVb2PeyKe6vIY40RWrRdo1dVA5W1t0B6P8mOfsFdXhalkhFXoinBmZLGYtU"
BOT_TOKEN="7653978502:AAEVOBH3Z1tLlzVxEaFUeTWcFZcUyemVZtI"
CHAT_ID="291245843"

LOG="/root/.openclaw/workspace/cron/daily_report.log"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG"
}

send_telegram() {
    local message="$1"
    curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendMessage" \
        -d "chat_id=$CHAT_ID" \
        -d "text=$message" \
        -d "parse_mode=HTML" > /dev/null 2>&1
}

# ============================================
# GET TRENDING TOPICS (Playwright)
# ============================================
get_trending() {
    python3 << 'PYEOF'
import json
from playwright.sync_api import sync_playwright

trending = {}

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        
        # Hacker News
        page = browser.new_page()
        page.goto("https://news.ycombinator.com", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(1000)
        elements = page.query_selector_all('.titleline > a')[:5]
        trending['hackernews'] = [el.inner_text()[:100].strip() for el in elements]
        page.close()
        
        # GitHub Trending  
        page = browser.new_page()
        page.goto("https://github.com/trending", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(1000)
        elements = page.query_selector_all('.h3.lh-condensed')[:5]
        trending['github'] = [el.inner_text().strip()[:100] for el in elements]
        page.close()
        
        browser.close()
except Exception as e:
    print(f"Error: {e}", file=sys.stderr)

print(json.dumps(trending, ensure_ascii=False))
PYEOF
}

# ============================================
# GET FINANCIAL ADVICE (MiniMax)
# ============================================
get_financial_advice() {
    # Get current prices
    BTC=$(PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT price::text FROM asset_prices WHERE asset='BTC' ORDER BY fetched_at DESC LIMIT 1;" 2>/dev/null | tr -d ' ')
    ETH=$(PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT price::text FROM asset_prices WHERE asset='ETH' ORDER BY fetched_at DESC LIMIT 1;" 2>/dev/null | tr -d ' ')
    
    # Use MiniMax for financial advice
    curl -s -X POST "https://api.minimax.io/anthropic/v1/messages" \
        -H "Authorization: Bearer $MINIMAX_API_KEY" \
        -H "Content-Type: application/json" \
        -H "anthropic-version: 2023-06-01" \
        -d "{\"model\": \"MiniMax-M2.7\", \"messages\": [{\"role\": \"user\", \"content\": \"Eres un asesor financiero conservador. Analiza BTC=\$$BTC y ETH=\$$ETH y da UN SOLO consejo breve (máx 80 palabras) sobre comprar/vender/mantener. Responde en ESPAÑOL, sé directo.\"}], \"max_tokens\": 200}" 2>/dev/null | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('content',[{}])[0].get('text','')[:300])" 2>/dev/null || echo ""
}

# ============================================
# GENERATE REPORT
# ============================================

log "📊 Generando reporte diario..."

# Get trending topics
TRENDING_JSON=$(get_trending 2>/dev/null)
HN_TOPICS=$(echo "$TRENDING_JSON" | python3 -c "import sys,json; d=json.load(sys.stdin); print('\\n'.join(d.get('hackernews',[])[:3]))" 2>/dev/null || echo "No disponible")
GH_TOPICS=$(echo "$TRENDING_JSON" | python3 -c "import sys,json; d=json.load(sys.stdin); print('\\n'.join(d.get('github',[])[:3]))" 2>/dev/null || echo "No disponible")

# Get financial advice
FINANCIAL_ADVICE=$(get_financial_advice)

REPORT="🗓️ <b>REPORTE DIARIO</b> - $(date '+%d %b %Y')

━━━━━━━━━━━━━━━━━━━━"

# Services Status
FRONTEND=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000 2>/dev/null || echo "?")
BACKEND=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/ideas 2>/dev/null || echo "?")
DB=$(PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT 1;" >/dev/null 2>&1 && echo "✅" || echo "❌")

REPORT="$REPORT

🔧 <b>SERVICIOS</b>
├ Frontend: $([ "$FRONTEND" = "200" ] && echo "✅ OK" || echo "❌ DOWN")
├ Backend:  $([ "$BACKEND" = "200" ] && echo "✅ OK" || echo "❌ DOWN")
└ Database: $DB"

# Financial Summary
MONTH=$(date +%Y-%m)
INCOME=$(PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT COALESCE(SUM(monto), 0)::text FROM transacciones WHERE tipo='ingreso' AND fecha >= '$MONTH-01';" 2>/dev/null | tr -d ' ')
EXPENSES=$(PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT COALESCE(SUM(ABS(monto)), 0)::text FROM transacciones WHERE tipo='egreso' AND fecha >= '$MONTH-01';" 2>/dev/null | tr -d ' ')

REPORT="$REPORT

💰 <b>FINANZAS $MONTH</b>
├ Ingresos: €$INCOME
├ Gastos:   €$EXPENSES
└ Balance:  €$(echo "$INCOME - $EXPENSES" | bc 2>/dev/null || echo "?")

📈 <b>CRIPTO</b>"

# Crypto prices
for asset in BTC ETH SOL BNB; do
    PRICE=$(PGPASSWORD=postgres psql -h localhost -p 5432 -U postgres -d knowledge_base -t -c "SELECT price::text FROM asset_prices WHERE asset='$asset' ORDER BY fetched_at DESC LIMIT 1;" 2>/dev/null | tr -d ' ')
    if [ -n "$PRICE" ] && [ "$PRICE" != " " ]; then
        REPORT="$REPORT
├ $asset: \$$PRICE"
    fi
done

REPORT="$REPORT

📰 <b>TENDENCIAS TECH</b>
<b>Hacker News:</b>
$(echo "$HN_TOPICS" | sed 's/^/├ /')"

REPORT="$REPORT

<b>GitHub:</b>
$(echo "$GH_TOPICS" | sed 's/^/├ /')"

# Disk & Memory
DISK=$(df -h / | awk 'NR==2 {print $5}')
MEM=$(free | awk '/Mem:/ {printf "%.0f%%", $3/$2 * 100}')

REPORT="$REPORT

🖥️ <b>SISTEMA</b>
├ Disco: $DISK
└ RAM:   $MEM"

# Financial Advice
if [ -n "$FINANCIAL_ADVICE" ]; then
    REPORT="$REPORT

💎 <b>CONSEJO</b>
$FINANCIAL_ADVICE"
fi

REPORT="$REPORT

━━━━━━━━━━━━━━━━━━━━
⏰ $(date '+%H:%M')"

# Send to Telegram
send_telegram "$REPORT"
log "✅ Reporte enviado a Telegram"

log "✅ Reporte completado"
