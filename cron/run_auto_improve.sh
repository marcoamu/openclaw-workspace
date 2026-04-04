#!/bin/bash
export MINIMAX_API_KEY="sk-cp-GqHpEplSm4tcY6gLqJvCVyLQgu-Sv7BRQyIs3gD1wHlJm8gFQACI1Pl-XLM8jVb2PeyKe6vIY40RWrRdo1dVA5W1t0B6P8mOfsFdXhalkhFXoinBmZLGYtU"
export TELEGRAM_BOT_TOKEN="7653978502:AAEVOBH3Z1tLlzVxEaFUeTWcFZcUyemVZtI"
export TELEGRAM_CHAT_ID="${TELEGRAM_CHAT_ID:-291245843}"
bash /root/.openclaw/workspace/cron/auto_improve.sh "$@"
