<template>
  <div class="kanban">
    <div class="header">
      <h1>📋 Kanban de Tareas</h1>
      <button @click="openModal()" class="btn-add">➕ Nueva Tarea</button>
    </div>

    <!-- Agent Stats -->
    <div class="agent-stats">
      <div v-for="agent in agentStats" :key="agent.name" class="agent-stat">
        <span class="agent-emoji">{{ agent.emoji }}</span>
        <span class="agent-name">{{ agent.name }}</span>
        <span class="stat in-progress">{{ agent.inProgress }} ⏳</span>
        <span class="stat review">{{ agent.review }} 👀</span>
        <span class="stat done">✅ {{ agent.done }}</span>
      </div>
    </div>
    <div class="header">
      <h1>📋 Kanban de Tareas</h1>
      <button @click="openModal()" class="btn-add">➕ Nueva Tarea</button>
    </div>

    <div class="board">
      <div class="column" v-for="col in columns" :key="col.id">
        <div class="column-header" :class="col.id">
          <h2>{{ col.icon }} {{ col.name }}</h2>
          <span class="count">{{ getTasks(col.id).length }}</span>
        </div>
        <div class="tasks">
          <div v-for="task in getTasks(col.id)" :key="task.id" class="task" :class="[task.priority, { proposal: task.proposal_status === 'pending', info: task.info_requested }]">
            <div class="badges" v-if="task.proposal_status === 'pending' || task.info_requested">
              <span v-if="task.proposal_status === 'pending'" class="badge proposal">💡</span>
              <span v-if="task.info_requested" class="badge info">❓</span>
            </div>
            <span class="task-agent" :class="'agent-' + task.agent">{{ getAgentEmoji(task.agent) }} {{ task.agent }}</span>
            <h3>{{ task.title }}</h3>
            <p v-if="task.description">{{ task.description }}</p>
            
            <div v-if="task.proposal_text" class="proposal-text">
              <strong>💡 Propuesta:</strong> {{ task.proposal_text }}
            </div>
            <div v-if="task.info_question" class="info-text">
              <strong>❓ Pregunta:</strong> {{ task.info_question }}
            </div>
            <div v-if="task.result_text" class="result-text">
              <strong>✅ Resultado:</strong>
              <span v-if="task.result_text.length <= 120">{{ task.result_text }}</span>
              <span v-else>{{ task.result_text.substring(0, 120) }}...
                <button @click.stop="viewResult(task)" class="btn-more">Ver más</button>
              </span>
            </div>
            
            <div class="task-footer">
              <span class="date">{{ formatDate(task.created_at) }}</span>
              <span class="priority" :class="task.priority">{{ task.priority }}</span>
            </div>
            
            <div class="actions">
              <button @click="editTask(task)" class="btn-icon" title="Editar">✏️</button>
              <button v-if="col.id === 'backlog'" @click="moveTask(task, 'todo')" class="btn-icon" title="Mover →">→</button>
              <button v-if="col.id === 'backlog' && task.proposal_status === 'pending'" @click="acceptProposal(task.id)" class="btn-icon green" title="Aceptar">✓</button>
              <button v-if="col.id === 'backlog' && task.proposal_status === 'pending'" @click="rejectProposal(task.id)" class="btn-icon red" title="Rechazar">✕</button>
              <button v-if="col.id === 'backlog' && task.info_requested" @click="answerInfo(task)" class="btn-icon blue" title="Responder">💬</button>
              <button v-if="col.id === 'todo'" @click="moveTask(task, 'inprogress')" class="btn-icon" title="Mover →">→</button>
              <button v-if="col.id === 'todo'" @click="openProposal(task)" class="btn-icon orange" title="Proponer">💡</button>
              <button v-if="col.id === 'todo'" @click="openInfoRequest(task)" class="btn-icon blue" title="Solicitar info">❓</button>
              <button v-if="col.id === 'inprogress'" @click="moveTask(task, 'review')" class="btn-icon" title="Mover →">→</button>
              <button v-if="col.id === 'inprogress'" @click="openProposal(task)" class="btn-icon orange" title="Proponer">💡</button>
              <button v-if="col.id === 'review'" @click="openResult(task)" class="btn-icon green" title="Resultado">📝</button>
              <button v-if="col.id === 'review'" @click="moveTask(task, 'done')" class="btn-icon green" title="Completar">✓</button>
              <button v-if="col.id === 'done'" @click="viewTask(task)" class="btn-icon" title="Ver">👁️</button>
              <button @click="deleteTask(task.id)" class="btn-icon red" title="Eliminar">🗑️</button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Task Modal -->
    <div v-if="showModal" class="modal" @click.self="showModal = false">
      <div class="modal-content">
        <h2>{{ editing ? '✏️ Editar' : '➕ Nueva Tarea' }}</h2>
        <input v-model="form.title" placeholder="Título" class="input">
        <textarea v-model="form.description" placeholder="Descripción" class="input" rows="3"></textarea>
        <select v-model="form.agent" class="input">
          <option value="research">📚 Research</option>
          <option value="finance">📈 Finance</option>
          <option value="frontend">🎨 Frontend</option>
          <option value="backend">⚙️ Backend</option>
          <option value="general">🔧 General</option>
        </select>
        <select v-model="form.priority" class="input">
          <option value="low">🟢 Baja</option>
          <option value="medium">🟡 Media</option>
          <option value="high">🔴 Alta</option>
        </select>
        <select v-model="form.status" class="input">
          <option value="backlog">📦 Backlog</option>
          <option value="todo">📋 Por Hacer</option>
          <option value="inprogress">🔥 Progreso</option>
          <option value="review">👀 Revisión</option>
          <option value="done">✅ Done</option>
        </select>
        <div class="modal-actions">
          <button @click="showModal = false" class="btn-sec">Cancelar</button>
          <button v-if="editing" @click="deleteTask(form.id)" class="btn-danger">Eliminar</button>
          <button @click="saveTask" class="btn-primary">Guardar</button>
        </div>
      </div>
    </div>

    <!-- Proposal Modal -->
    <div v-if="showProposal" class="modal" @click.self="showProposal = false">
      <div class="modal-content">
        <h2>💡 Nueva Propuesta</h2>
        <p class="info">Original: {{ proposalTask?.description }}</p>
        <textarea v-model="proposalText" placeholder="Tu propuesta o mejora..." class="input" rows="4"></textarea>
        <div class="modal-actions">
          <button @click="showProposal = false" class="btn-sec">Cancelar</button>
          <button @click="submitProposal" class="btn-primary">Enviar</button>
        </div>
      </div>
    </div>

    <!-- Info Modal -->
    <div v-if="showInfo" class="modal" @click.self="showInfo = false">
      <div class="modal-content">
        <h2>❓ Solicitar Información</h2>
        <textarea v-model="infoQuestion" placeholder="¿Qué información necesitas?" class="input" rows="3"></textarea>
        <div class="modal-actions">
          <button @click="showInfo = false" class="btn-sec">Cancelar</button>
          <button @click="submitInfoRequest" class="btn-primary">Solicitar</button>
        </div>
      </div>
    </div>

    <!-- Result Modal -->
    <div v-if="showResult" class="modal" @click.self="showResult = false">
      <div class="modal-content">
        <h2>📝 Resultado</h2>
        <textarea v-model="resultText" placeholder="¿Qué se ha hecho? Resultado..." class="input" rows="4"></textarea>
        <div class="modal-actions">
          <button @click="showResult = false" class="btn-sec">Cancelar</button>
          <button @click="submitResult" class="btn-primary">Guardar</button>
        </div>
      </div>
    </div>

    <!-- Detail Modal -->
    <div v-if="showDetail" class="modal" @click.self="showDetail = false">
      <div class="modal-content wide">
        <h2>📋 Detalle</h2>
        <div class="detail-content">
          <span class="task-agent" :class="'agent-' + detailTask?.agent">{{ getAgentEmoji(detailTask?.agent) }} {{ detailTask?.agent }}</span>
          <h3>{{ detailTask?.title }}</h3>
          <p>{{ detailTask?.description }}</p>
          <div class="detail-meta">
            <span>📅 {{ formatDate(detailTask?.created_at) }}</span>
            <span :class="detailTask?.priority">Prioridad: {{ detailTask?.priority }}</span>
            <span>Estado: {{ detailTask?.status }}</span>
          </div>
          <div v-if="detailTask?.result_text" class="result-box">
            <strong>✅ Resultado:</strong> {{ detailTask?.result_text }}
          </div>
          <div v-if="detailTask?.comments" class="comments-box">
            <strong>📝 Comentarios:</strong> {{ detailTask?.comments }}
          </div>
        </div>
        <div class="modal-actions">
          <button @click="showDetail = false" class="btn-primary">Cerrar</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API = ''
const columns = [
  { id: 'backlog', name: 'Backlog', icon: '📦' },
  { id: 'todo', name: 'Por Hacer', icon: '📋' },
  { id: 'inprogress', name: 'Progreso', icon: '🔥' },
  { id: 'review', name: 'Revisión', icon: '👀' },
  { id: 'done', name: 'Done', icon: '✅' }
]

const tasks = ref([])
const agentStats = computed(() => {
  const stats = {}
  const agents = [
    { id: 'research', name: 'Research', emoji: '📚' },
    { id: 'finance', name: 'Finance', emoji: '💰' },
    { id: 'frontend', name: 'Frontend', emoji: '🎨' },
    { id: 'backend', name: 'Backend', emoji: '⚙️' },
    { id: 'general', name: 'General', emoji: '🔧' }
  ]
  
  agents.forEach(a => {
    stats[a.id] = { name: a.name, emoji: a.emoji, inProgress: 0, review: 0, done: 0 }
  })
  
  tasks.value.forEach(t => {
    const agent = t.agent || 'general'
    if (stats[agent]) {
      if (t.status === 'inprogress') stats[agent].inProgress++
      else if (t.status === 'review') stats[agent].review++
      else if (t.status === 'done') stats[agent].done++
    }
  })
  
  return Object.values(stats).filter(a => a.inProgress + a.review + a.done > 0)
})
const showModal = ref(false)
const showProposal = ref(false)
const showInfo = ref(false)
const showResult = ref(false)
const showDetail = ref(false)
const editing = ref(false)
const proposalTask = ref(null)
const detailTask = ref(null)
const proposalText = ref('')
const infoQuestion = ref('')
const resultText = ref('')
const form = ref({ title: '', description: '', agent: 'general', priority: 'medium', status: 'backlog' })

const agentEmojis = { research: '📚', finance: '📈', frontend: '🎨', backend: '⚙️', general: '🔧', proposer: '💡' }
const getAgentEmoji = (a) => agentEmojis[a] || '🤖'

const loadTasks = async () => {
  const res = await axios.get(API + '/api/kanban/tasks')
  tasks.value = res.data
}

const getTasks = (status) => tasks.value.filter(t => t.status === status)

const formatDate = (d) => d ? new Date(d).toLocaleDateString('es-ES') : ''

const openModal = (task = null) => {
  if (task) {
    editing.value = true
    form.value = { ...task }
  } else {
    editing.value = false
    form.value = { title: '', description: '', agent: 'general', priority: 'medium', status: 'backlog' }
  }
  showModal.value = true
}

const editTask = (task) => openModal(task)

const saveTask = async () => {
  if (!form.value.title) return alert('Título requerido')
  if (editing.value && !form.value.id) return alert('Error: ID de tarea no encontrado')
  
  try {
    const taskData = {
      title: form.value.title,
      description: form.value.description || '',
      agent: form.value.agent || 'general',
      priority: form.value.priority || 'medium',
      status: form.value.status || 'backlog'
    }
    
    if (editing.value) {
      await axios.put(API + '/api/kanban/tasks/' + form.value.id, taskData)
    } else {
      await axios.post(API + '/api/kanban/tasks', taskData)
    }
    showModal.value = false
    loadTasks()
  } catch (e) {
    console.error('Error saving:', e)
    alert('Error al guardar: ' + (e.response?.data?.detail || e.message))
  }
}

const deleteTask = async (id) => {
  if (!confirm('¿Eliminar?')) return
  await axios.delete(API + '/api/kanban/tasks/' + id)
  showModal.value = false
  loadTasks()
}

const moveTask = async (task, status) => {
  await axios.put(API + '/api/kanban/tasks/' + task.id, { status })
  loadTasks()
}

const openProposal = (task) => {
  proposalTask.value = task
  proposalText.value = ''
  showProposal.value = true
}

const submitProposal = async () => {
  if (!proposalText.value) return alert('Escribe una propuesta')
  await axios.post(API + '/api/kanban/tasks/' + proposalTask.value.id + '/propose', { proposal_text: proposalText.value, agent: proposalTask.value.agent })
  showProposal.value = false
  loadTasks()
}

const acceptProposal = async (id) => {
  await axios.post(API + '/api/kanban/tasks/' + id + '/accept-proposal')
  loadTasks()
}

const rejectProposal = async (id) => {
  await axios.post(API + '/api/kanban/tasks/' + id + '/reject-proposal')
  loadTasks()
}

const openInfoRequest = (task) => {
  proposalTask.value = task
  infoQuestion.value = ''
  showInfo.value = true
}

const submitInfoRequest = async () => {
  if (!infoQuestion.value) return alert('Escribe una pregunta')
  await axios.post(API + '/api/kanban/tasks/' + proposalTask.value.id + '/request-info', { question: infoQuestion.value })
  showInfo.value = false
  loadTasks()
}

const answerInfo = async (task) => {
  const answer = prompt('Pregunta: ' + task.info_question + '\n\nTu respuesta:')
  if (answer) {
    await axios.post(API + '/api/kanban/tasks/' + task.id + '/answer-info', { answer })
    loadTasks()
  }
}

const openResult = (task) => {
  proposalTask.value = task
  resultText.value = task.result_text || ''
  showResult.value = true
}

const submitResult = async () => {
  await axios.post(API + '/api/kanban/tasks/' + proposalTask.value.id + '/result', { result_text: resultText.value })
  showResult.value = false
  loadTasks()
}

const viewResult = (task) => {
  resultText.value = task.result_text || 'Sin resultado'
  showResult.value = true
}

const viewTask = (task) => {
  detailTask.value = task
  showDetail.value = true
}

onMounted(loadTasks)
</script>

<style scoped>
.kanban { padding: 20px; }
.agent-stats { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 20px; background: #1e293b; padding: 16px; border-radius: 12px; }
.agent-stat { display: flex; align-items: center; gap: 8px; background: #0f172a; padding: 10px 16px; border-radius: 8px; }
.agent-emoji { font-size: 20px; }
.agent-name { font-weight: bold; font-size: 14px; }
.stat { font-size: 12px; padding: 2px 8px; border-radius: 4px; }
.stat.in-progress { background: #f59e0b20; color: #f59e0b; }
.stat.review { background: #8b5cf620; color: #8b5cf6; }
.stat.done { background: #22c55e20; color: #22c55e; }
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.header h1 { font-size: 24px; margin: 0; }
.btn-add { background: #8b5cf6; color: white; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; }
.board { display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; overflow-x: auto; }
.column { background: #1e293b; border-radius: 12px; padding: 12px; min-width: 250px; }
.column-header { display: flex; justify-content: space-between; align-items: center; padding-bottom: 12px; margin-bottom: 12px; border-bottom: 2px solid; }
.column-header.backlog { border-color: #475569; }
.column-header.todo { border-color: #6366f1; }
.column-header.inprogress { border-color: #f59e0b; }
.column-header.review { border-color: #8b5cf6; }
.column-header.done { border-color: #22c55e; }
.column-header h2 { font-size: 14px; margin: 0; }
.count { background: #334155; padding: 2px 8px; border-radius: 10px; font-size: 12px; }
.tasks { min-height: 200px; }
.task { background: #0f172a; border-radius: 8px; padding: 12px; margin-bottom: 10px; border-left: 3px solid #334155; }
.task.priority-high { border-left-color: #ef4444; }
.task.priority-medium { border-left-color: #f59e0b; }
.task.priority-low { border-left-color: #22c55e; }
.task.proposal { border: 2px solid #f59e0b; }
.task.info { border: 2px solid #3b82f6; }
.badges { margin-bottom: 8px; }
.badge { margin-right: 4px; font-size: 12px; }
.task-agent { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; margin-bottom: 8px; }
.agent-research { background: #3b82f6; }
.agent-finance { background: #22c55e; }
.agent-frontend { background: #ec4899; }
.agent-backend { background: #f59e0b; }
.agent-general { background: #6b7280; }
.task h3 { font-size: 14px; margin: 0 0 8px 0; }
.task p { font-size: 12px; color: #94a3b8; margin: 0 0 8px 0; }
.proposal-text { background: #f59e0b20; border: 1px solid #f59e0b; padding: 8px; border-radius: 6px; font-size: 12px; margin-bottom: 8px; }
.info-text { background: #3b82f620; border: 1px solid #3b82f6; padding: 8px; border-radius: 6px; font-size: 12px; margin-bottom: 8px; }
.btn-more { background: #22c55e; color: white; border: none; padding: 2px 8px; border-radius: 4px; font-size: 10px; cursor: pointer; margin-left: 8px; }
.result-text { background: #22c55e20; border: 1px solid #22c55e; padding: 8px; border-radius: 6px; font-size: 12px; margin-bottom: 8px; }
.task-footer { display: flex; justify-content: space-between; font-size: 11px; color: #64748b; margin-bottom: 8px; }
.priority.high { color: #ef4444; }
.priority.medium { color: #f59e0b; }
.priority.low { color: #22c55e; }
.actions { display: flex; gap: 4px; flex-wrap: wrap; }
.btn-icon { background: #334155; border: none; padding: 4px 8px; border-radius: 4px; cursor: pointer; font-size: 12px; }
.btn-icon:hover { background: #475569; }
.btn-icon.green { background: #22c55e; }
.btn-icon.red { background: #ef4444; }
.btn-icon.blue { background: #3b82f6; }
.btn-icon.orange { background: #f59e0b; color: #000; }
.modal { position: fixed; inset: 0; background: rgba(0,0,0,0.8); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal-content { background: #1e293b; padding: 24px; border-radius: 16px; width: 100%; max-width: 450px; }
.modal-content.wide { max-width: 600px; }
.modal-content h2 { margin: 0 0 16px 0; }
.input { width: 100%; padding: 12px; background: #0f172a; border: 1px solid #334155; border-radius: 8px; color: white; margin-bottom: 12px; box-sizing: border-box; }
.modal-actions { display: flex; gap: 8px; justify-content: flex-end; margin-top: 16px; }
.btn-primary { background: #8b5cf6; color: white; border: none; padding: 10px 16px; border-radius: 8px; cursor: pointer; }
.btn-sec { background: #334155; color: white; border: none; padding: 10px 16px; border-radius: 8px; cursor: pointer; }
.btn-danger { background: #ef4444; color: white; border: none; padding: 10px 16px; border-radius: 8px; cursor: pointer; }
.info { color: #94a3b8; font-size: 12px; margin-bottom: 12px; }
.detail-content { background: #0f172a; padding: 16px; border-radius: 8px; }
.detail-meta { display: flex; gap: 16px; margin-top: 16px; font-size: 12px; color: #94a3b8; }
.result-box, .comments-box { background: #22c55e20; border: 1px solid #22c55e; padding: 12px; border-radius: 8px; margin-top: 12px; font-size: 13px; }
</style>
