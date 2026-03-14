#!/bin/bash
# MCP Setup for OpenClaw

echo "🤖 MCP Configuration for OpenClaw"
echo "================================"
echo ""

# Get GitHub token
echo "📝 Para GitHub MCP:"
echo "1. Ve a https://github.com/settings/tokens"
echo "2. Crea un token (repo, workflow)"
read -p "Pega el token: " GITHUB_TOKEN

# Get Brave Search key
echo ""
echo "🔍 Para Brave Search:"
echo "1. Ve a https://brave.com/search/api/"
echo "2. Crea una API key"
read -p "Pega la API key: " BRAVE_API_KEY

# Update config
sed -i "s/\"GITHUB_TOKEN\": \"\"/\"GITHUB_TOKEN\": \"$GITHUB_TOKEN\"/" /root/.openclaw/workspace/mcp/config.json
sed -i "s/\"BRAVE_API_KEY\": \"\"/\"BRAVE_API_KEY\": \"$BRAVE_API_KEY\"/" /root/.openclaw/workspace/mcp/config.json

echo ""
echo "✅ Configuración guardada!"
echo ""
echo "Para usar con Claude Code:"
echo "claude mcp add -s global -c /root/.openclaw/workspace/mcp/config.json"
