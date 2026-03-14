# TOOLS.md - Local Notes

Skills define _how_ tools work. This file is for _your_ specifics — the stuff that's unique to your setup.

---

## 🎯 Agentes Especializados

| Agente | Especialidad |
|--------|---------------|
| 📚 Research Agent | Investigaciones, búsqueda |
| 📈 Finance Agent | Bolsa, crypto, commodities |
| 🎨 Frontend Agent | UI/UX, responsive, componentes |
| ⚙️ Backend Agent | APIs, DB, Docker |

---

## 📊 Research System

- **DB:** `/root/.openclaw/workspace/data/research.db`
- **Scripts:** 
  - `research-agent.js` - AI Architecture
  - `finance-agent.js` - Bolsa/Crypto
  - `content-agent.js` - Content Ideas
  - `youtube-research-agent.js` - YouTube real data
  - `fetch-transcripts.js` - Transcripciones
  - `morning-summary.js` - Resumen matutino
- **Crons:**
  - YouTube Research (2:00 AM)
  - AI Research (3:00 AM)
  - Fetch Transcripts (4:00 AM)
  - Content Ideas (8AM, 8PM)

---

## 🌐 Web Services

| Servicio | Puerto | URL |
|----------|--------|-----|
| Dashboard | 4000 | http://212.227.107.120:4000/dashboard.html |
| Research DB | 4000 | http://212.227.107.120:4000/research.html |
| ER Diagram | 4000 | http://212.227.107.120:4000/er-diagram.html |
| Iran Conflict | 4000 | http://212.227.107.120:4000/iran-conflict.html |

---

## 📦 Installed Skills (58)

### 🤖 AI & Agents
| Skill | Descripción |
|-------|-------------|
| ai-agent-helper | AI Agent Helper |
| ai-agent-setup | AI Agent Setup |
| agent-development | Agent Development |
| agent-orchestrator | Agent Orchestrator |
| ai-presentation-maker | AI Presentation Maker |

### 🔧 Desarrollo & Git
| Skill | Descripción |
|-------|-------------|
| openclaw-master-skills | OpenClaw Master Skills |
| jarvis-skills | JARVIS AI Skills |
| openclaw-claude-code | Claude Code Agent |
| context-driven-development | Context Driven Dev |
| task-development-workflow | Task Workflow |
| senior-dev | Senior Dev |
| github, github GitHub |
| git,-cli | git-workflows | Git |

### 🎨 Frontend
| Skill | Descripción |
|-------|-------------|
| react | React.js |
| nextjs-expert | Next.js |
| typescript | TypeScript |
| tailwindcss | Tailwind CSS |
| frontend | Frontend Design |
| ui-ux-design | UI/UX Design |

### ⚙️ Backend
| Skill | Descripción |
|-------|-------------|
| nodejs | Node.js |
| python-executor | Python |
| api-dev | API Development |
| senior-backend | Senior Backend |

### 🗄️ Databases
| Skill | Descripción |
|-------|-------------|
| sql-toolkit | SQL Toolkit |
| database-operations | Database Operations |
| supabase | Supabase |
| mongodb | MongoDB |
| pg | PostgreSQL |
| sqlite | SQLite |

### 🐳 Docker & Kubernetes
| Skill | Descripción |
|-------|-------------|
| docker | Docker |
| docker-essentials | Docker Essentials |
| docker-compose | Docker Compose |
| kubernetes | Kubernetes |
| kubectl | kubectl |
| container-debug | Container Debug |

### 🌐 Web & Automation
| Skill | Descripción |
|-------|-------------|
| ai-web-automation | AI Web Automation |
| browserautomation-skill | Browser Automation |
| playwright-scraper-skill | Playwright Scraper |
| automation-workflows | Automation Workflows |
| jina-web-fetcher | Jina Web Fetcher |

### 🔍 Búsqueda
| Skill | Descripción |
|-------|-------------|
| tavily-search | Tavily Search |
| ddg-web-search | DuckDuckGo Search |
| youtube | YouTube |
| youtube-transcript | YouTube Transcript |

### 📊 Análisis & Productividad
| Skill | Descripción |
|-------|-------------|
| data-analysis | Data Analysis |
| ai-data-analysis | AI Data Analysis |
| productivity | Productivity |
| generate-presentation | Generate Presentation |

### 🔒 Seguridad & Monitoring
| Skill | Descripción |
|-------|-------------|
| security-auditor | Security Auditor |
| openclaw-security-auditor | OpenClaw Security |
| openclaw-security-monitor | Security Monitor |
| monitoring | System Monitoring |
| sysadmin-toolbox | Sysadmin Toolbox |

### 📓 Documentación
| Skill | Descripción |
|-------|-------------|
| notebooklm-skill | NotebookLM |
| open-notebook-integration | Notebook Integration |

### 🎥 Media
| Skill | Descripción |
|-------|-------------|
| presentation-html-generator | HTML Presentations |
| mermaid-diagram | Mermaid Diagrams |

---

## 🔑 API Keys & Config

- **YouTube API:** Configurada ✅
- **yt-dlp:** Instalado ✅
- **API Tracker:** Activo (límite 8000/día)

---

## 🎧 NotebookLM

- **CLI:** `notebooklm` (npm global)
- **Docs:** `/root/.openclaw/workspace/scripts/notebooklm/README.md`
- **Uso:** `notebooklm login` → autenticarse con Google

### Comandos:
```bash
notebooklm list                    # Ver notebooks
notebooklm create "Título"        # Crear notebook
notebooklm source add <id> <url>  # Añadir fuente
notebooklm generate audio <id>    # Generar podcast
```

---

## 🎧 Podcast Generator (NotebookLM Alternative)

### Instalado:
- **gTTS** - Google TTS for Python
- **Ollama** - Local AI (llama3.2:1b)

### Scripts:
- `/root/.openclaw/workspace/scripts/notebooklm/podcast_generator.py`

### Uso:
```bash
python3 /root/.openclaw/workspace/scripts/notebooklm/podcast_generator.py <url> <titulo>

# Ejemplo:
python3 /root/.openclaw/workspace/scripts/notebooklm/podcast_generator.py "https://example.com" "Mi Podcast"
```

### Output:
- Audio: `/root/.openclaw/workspace/data/podcasts/*.mp3`

---

## 🚀 RTK - Token Optimization

**RTK (Reduce Token Consumption)** installed at: `/root/.local/bin/rtk`

### Usage
Wrap common commands with rtk to reduce token usage 60-90%:

| Command | RTK equivalent |
|---------|---------------|
| `ls -la` | `rtk ls` |
| `cat file` | `rtk read file` |
| `git status` | `rtk git status` |
| `git diff` | `rtk git diff` |
| `npm test` | `rtk test npm test` |
| `pytest` | `rtk pytest` |
| `docker ps` | `rtk docker ps` |

### Benefits
- **60-90% less tokens** on command outputs
- **<10ms overhead**
- Filters noise, keeps essential info


---

## 🌐 Ollama Chat UI

**URL:** http://212.227.107.120:4000/chat-ollama.html

Simple web interface to chat with Ollama (llama3.2:1b)

