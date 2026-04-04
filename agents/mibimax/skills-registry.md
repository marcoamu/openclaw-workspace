# Skills Registry - MiMultiMax Agents

## Agent Capabilities with MCPs

### 🤖 Research Agent
**MCPs:**
- 🔍 Brave Search → Web research
- 📁 Filesystem → Save research data
- 🗄️ PostgreSQL → Store findings

**Tools:**
- `web_search` - Search the web
- `read` - Read files
- `write` - Save research
- `psql` - Query database

### 💰 Finance Agent
**MCPs:**
- 🗄️ PostgreSQL → Transaction data

**Tools:**
- `psql` - Query transactions
- `read` - Load CSVs
- `write` - Export reports

### 🎨 Frontend Agent  
**MCPs:**
- 📁 Filesystem → Read/write code
- 🗄️ PostgreSQL → Store components

**Tools:**
- `read` - Read Vue files
- `write` - Create components
- `exec` - Run npm build

### ⚙️ Backend Agent
**MCPs:**
- 📁 Filesystem → Python code
- 🗄️ PostgreSQL → Database
- 🐳 Docker → Container mgmt

**Tools:**
- `read` - Read Python files
- `write` - Create endpoints
- `psql` - Schema changes

## Usage

Agents automatically use these tools based on their skills.
