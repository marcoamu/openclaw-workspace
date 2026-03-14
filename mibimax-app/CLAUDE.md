# MiMultiMax - AI Agent Platform

## Architecture
```
Vue.js (3000) → FastAPI (8000) → PostgreSQL
                         ↓
              LangGraph Agents (Python)
                         ↓
              Claude Code (MiniMax)
```

## Important Paths
- Frontend: `/root/.openclaw/workspace/mibimax-app/frontend`
- Backend: `/root/.openclaw/workspace/mibimax-app/backend`
- Agents: `/root/.openclaw/workspace/agents/mibimax`

## Environment
- Python 3.12
- Node.js 22
- PostgreSQL

## First: Read Skills
Check `/root/.claude/skills/` for detailed guides on:
- vue.md - Vue.js development
- fastapi.md - Python backend
- project.md - Project overview
- deploy.md - Deployment

## Development Flow
1. Make changes to code
2. Test locally
3. Commit to GitHub
