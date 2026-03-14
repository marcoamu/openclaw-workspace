<template>
  <div class="agents">
    <div class="page-header">
      <div>
        <h1>🤖 Agentes IA</h1>
        <p>Especialistas en diferentes tareas</p>
      </div>
    </div>

    <!-- Agent Cards -->
    <div class="agents-grid">
      <div 
        v-for="agent in agents" 
        :key="agent.id" 
        class="agent-card"
        :class="[agent.id, { active: selectedAgent === agent.id }]"
        @click="selectAgent(agent.id)"
      >
        <div class="agent-avatar">{{ agent.icon }}</div>
        <div class="agent-info">
          <div class="agent-name">{{ agent.name }}</div>
          <div class="agent-role">{{ agent.role }}</div>
          <div class="agent-desc">{{ agent.desc }}</div>
        </div>
        <div class="agent-status" :class="agent.status">{{ agent.status }}</div>
      </div>
    </div>

    <!-- Task Section -->
    <div class="task-section">
      <h2>🚀 Nueva Tarea</h2>
      
      <div class="task-input-area">
        <textarea 
          v-model="task" 
          placeholder="Describe tu tarea... (ej: 'Investiga sobre las últimas tendencias en IA' o 'Crea una web simple')"
          class="task-textarea"
        ></textarea>
        
        <div class="task-actions">
          <select v-model="selectedAgent" class="agent-select">
            <option value="">🤖 Auto-detectar agente</option>
            <option v-for="a in agents" :key="a.id" :value="a.id">{{ a.icon }} {{ a.name }}</option>
          </select>
          
          <button @click="runTask" class="btn-run" :disabled="loading || !task">
            {{ loading ? '⏳ Ejecutando...' : '▶ Ejecutar' }}
          </button>
        </div>
      </div>

      <!-- Results -->
      <div v-if="result" class="result-area">
        <div class="result-header">
          <h3>📋 Resultado</h3>
          <button @click="copyResult" class="btn-copy">📋 Copiar</button>
        </div>
        <pre class="result-content">{{ result }}</pre>
      </div>

      <!-- History -->
      <div v-if="history.length" class="history-section">
        <h3>📜 Historial</h3>
        <div class="history-list">
          <div v-for="(h, i) in history" :key="i" class="history-item" @click="task = h.task; result = h.result">
            <span class="history-agent">{{ h.agent }}</span>
            <span class="history-task">{{ h.task.substring(0, 50) }}...</span>
            <span class="history-time">{{ h.time }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'

const API = ''

const agents = ref([
  { id: 'researcher', icon: '🔍', name: 'Researcher', role: 'Investigador', desc: 'Investiga y analiza información', status: 'online' },
  { id: 'coder', icon: '💻', name: 'Coder', role: 'Programador', desc: 'Genera código frontend/backend', status: 'online' },
  { id: 'finance', icon: '💰', name: 'Finance', role: 'Analista', desc: 'Análisis financiero y presupuestos', status: 'online' },
  { id: 'content', icon: '📺', name: 'Content', role: 'Gestor', desc: 'Gestión de contenido y transcripciones', status: 'online' },
  { id: 'writer', icon: '✍️', name: 'Writer', role: 'Redactor', desc: 'Escritura, resúmenes y documentos', status: 'online' }
])

const selectedAgent = ref('')
const task = ref('')
const loading = ref(false)
const result = ref('')
const history = ref([])

const selectAgent = (id) => {
  selectedAgent.value = selectedAgent.value === id ? '' : id
}

const runTask = async () => {
  if (!task.value) return
  
  loading.value = true
  result.value = ''
  
  try {
    const res = await axios.post(`${API}/api/agents/run`, {
      task: task.value,
      session_id: 'web_' + Date.now()
    })
    
    result.value = JSON.stringify(res.data, null, 2)
    
    // Add to history
    history.value.unshift({
      agent: selectedAgent.value || '🤖 Auto',
      task: task.value,
      result: result.value,
      time: new Date().toLocaleTimeString()
    })
    
    // Keep only last 10
    if (history.value.length > 10) history.value.pop()
    
  } catch (e) {
    result.value = 'Error: ' + e.message
  } finally {
    loading.value = false
  }
}

const copyResult = () => {
  navigator.clipboard.writeText(result.value)
  alert('Copiado!')
}
</script>

<style scoped>
.agents { padding: 0; }

.page-header { margin-bottom: 32px; }
.page-header h1 { font-size: 28px; margin-bottom: 4px; }
.page-header p { color: var(--text-secondary); }

/* Agent Cards */
.agents-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 16px;
  margin-bottom: 40px;
}

.agent-card {
  background: var(--bg-secondary);
  border-radius: 16px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s;
  border: 2px solid transparent;
  display: flex;
  gap: 16px;
}

.agent-card:hover { transform: translateY(-2px); }
.agent-card.active { border-color: var(--accent); }

.agent-card.researcher { border-left: 4px solid #3b82f6; }
.agent-card.coder { border-left: 4px solid #10b981; }
.agent-card.finance { border-left: 4px solid #f59e0b; }
.agent-card.content { border-left: 4px solid #ec4899; }
.agent-card.writer { border-left: 4px solid #8b5cf6; }

.agent-avatar { font-size: 40px; }
.agent-info { flex: 1; }
.agent-name { font-weight: 700; font-size: 18px; }
.agent-role { color: var(--text-secondary); font-size: 14px; margin-bottom: 4px; }
.agent-desc { color: var(--text-muted); font-size: 12px; }

.agent-status {
  font-size: 10px;
  padding: 4px 8px;
  border-radius: 10px;
  text-transform: uppercase;
}

.agent-status.online { background: rgba(16, 185, 129, 0.2); color: #10b981; }

/* Task Section */
.task-section h2 { margin-bottom: 20px; }

.task-input-area {
  background: var(--bg-secondary);
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
}

.task-textarea {
  width: 100%;
  height: 120px;
  background: var(--bg-primary);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 16px;
  color: var(--text-primary);
  font-family: inherit;
  font-size: 14px;
  resize: vertical;
  margin-bottom: 16px;
}

.task-textarea:focus { outline: none; border-color: var(--accent); }

.task-actions {
  display: flex;
  gap: 12px;
}

.agent-select {
  flex: 1;
  background: var(--bg-primary);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 12px 16px;
  color: var(--text-primary);
}

.btn-run {
  background: var(--accent);
  color: white;
  border: none;
  padding: 12px 32px;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-run:hover:not(:disabled) { background: var(--accent-hover); }
.btn-run:disabled { opacity: 0.5; cursor: not-allowed; }

/* Result */
.result-area {
  background: var(--bg-secondary);
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.result-header h3 { color: var(--text-secondary); font-size: 14px; }

.btn-copy {
  background: var(--bg-tertiary);
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  color: var(--text-primary);
  cursor: pointer;
}

.result-content {
  background: var(--bg-primary);
  padding: 16px;
  border-radius: 8px;
  font-size: 12px;
  overflow-x: auto;
  max-height: 300px;
  white-space: pre-wrap;
  word-wrap: break-word;
}

/* History */
.history-section h3 { margin-bottom: 16px; color: var(--text-secondary); }

.history-list { display: flex; flex-direction: column; gap: 8px; }

.history-item {
  background: var(--bg-secondary);
  padding: 12px 16px;
  border-radius: 8px;
  display: flex;
  gap: 12px;
  font-size: 14px;
  cursor: pointer;
}

.history-item:hover { background: var(--bg-tertiary); }

.history-agent { color: var(--accent); }
.history-task { flex: 1; color: var(--text-secondary); }
.history-time { color: var(--text-muted); font-size: 12px; }
</style>
