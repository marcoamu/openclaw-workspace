<template>
  <div class="auto-reflexion">
    <div class="header">
      <h1>🌙 Auto-Reflexión</h1>
      <p class="subtitle">Reportes de mejora continua del sistema de agentes</p>
    </div>

    <div class="controls">
      <button @click="loadReports" class="btn-refresh">
        🔄 Actualizar
      </button>
      <select v-model="selectedMonth" @change="filterByMonth" class="select-month">
        <option value="">Todos los meses</option>
        <option v-for="m in availableMonths" :key="m.value" :value="m.value">
          {{ m.label }}
        </option>
      </select>
    </div>

    <div v-if="loading" class="loading">Cargando...</div>

    <div v-else-if="groupedReports.length === 0" class="empty">
      <p>No hay reportes de auto-reflexión todavía.</p>
      <p class="hint">Se generan automáticamente cada noche a las 3 AM</p>
    </div>

    <div v-else class="reports-container">
      <div v-for="group in groupedReports" :key="group.month" class="month-group">
        <h2 class="month-header">{{ group.label }}</h2>
        
        <div class="reports-list">
          <div 
            v-for="report in group.reports" 
            :key="report.file"
            class="report-card"
            @click="selectedReport = report"
          >
            <div class="report-date">
              {{ formatDate(report.date) }}
            </div>
            <div class="report-preview">
              {{ getPreview(report.content) }}
            </div>
            <button @click.stop="deleteReport(report)" class="btn-delete" title="Eliminar">
              🗑️
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal for full report -->
    <div v-if="selectedReport" class="modal" @click="selectedReport = null">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h2>🌙 Reflexión del {{ formatDate(selectedReport.date) }}</h2>
          <button @click="selectedReport = null" class="btn-close">✕</button>
        </div>
        <div class="modal-body">
          <div class="markdown-body" v-html="renderMarkdown(selectedReport.content)"></div>
        </div>
        <div class="modal-footer">
          <button @click="openInObsidian(selectedReport)" class="btn-obsidian">
            📓 Abrir en Obsidian
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const reports = ref([])
const loading = ref(false)
const selectedMonth = ref('')
const selectedReport = ref(null)

const availableMonths = computed(() => {
  const months = {}
  reports.value.forEach(r => {
    const key = r.date.substring(0, 7) // YYYY-MM
    if (!months[key]) {
      const [year, month] = key.split('-')
      const date = new Date(year, parseInt(month) - 1)
      months[key] = {
        value: key,
        label: date.toLocaleDateString('es-ES', { year: 'numeric', month: 'long' })
      }
    }
  })
  return Object.values(months).sort((a, b) => b.value.localeCompare(a.value))
})

const groupedReports = computed(() => {
  let filtered = reports.value
  if (selectedMonth.value) {
    filtered = reports.value.filter(r => r.date.startsWith(selectedMonth.value))
  }
  
  const groups = {}
  filtered.forEach(r => {
    // Handle YYYYMMDD format
    const dateStr = r.date.length === 8 
      ? r.date.substring(0, 4) + '-' + r.date.substring(4, 6)
      : r.date.substring(0, 7)
    const key = dateStr.substring(0, 7)
    if (!groups[key]) {
      const [year, month] = key.split('-')
      const date = new Date(year, parseInt(month) - 1)
      groups[key] = {
        month: key,
        label: date.toLocaleDateString('es-ES', { year: 'numeric', month: 'long' }),
        reports: []
      }
    }
    groups[key].reports.push(r)
  })
  
  return Object.values(groups).sort((a, b) => b.month.localeCompare(a.month))
})

async function loadReports() {
  loading.value = true
  try {
    const res = await axios.get('/api/research/auto-reflexion')
    reports.value = res.data.reports || []
  } catch (e) {
    console.error('Error loading reports:', e)
    reports.value = []
  }
  loading.value = false
}

function formatDate(dateStr) {
  const date = new Date(dateStr.replace(/(\d{4})(\d{2})(\d{2})/, '$1-$2-$3'))
  return date.toLocaleDateString('es-ES', { 
    weekday: 'long', 
    year: 'numeric', 
    month: 'long', 
    day: 'numeric' 
  })
}

function getPreview(content) {
  if (!content) return ''
  const lines = content.split('\n').filter(l => l.trim() && !l.startsWith('#'))
  return lines.slice(0, 3).join(' | ').substring(0, 150) + '...'
}

function renderMarkdown(content) {
  if (!content) return ''
  // Simple markdown rendering
  return content
    .replace(/^### (.+)$/gm, '<h3>$1</h3>')
    .replace(/^## (.+)$/gm, '<h2>$1</h2>')
    .replace(/^# (.+)$/gm, '<h1>$1</h1>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/^- (.+)$/gm, '<li>$1</li>')
    .replace(/\n\n/g, '</p><p>')
    .replace(/\n/g, '<br>')
}

function openInObsidian(report) {
  const path = `/root/.obsidian/Research/AutoReflexion/${report.file}`
  window.open(`obsidian://open?vault=obsidian&file=Research/AutoReflexion/${report.file.replace('.md', '')}`, '_blank')
}

async function deleteReport(report) {
  if (!confirm(`Eliminar ${report.file}?`)) return
  try {
    await axios.delete(`/api/research/auto-reflexion/${report.file}`)
    loadReports()
  } catch (e) {
    console.error('Error deleting:', e)
  }
}

onMounted(loadReports)
</script>

<style scoped>
.auto-reflexion {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.header {
  text-align: center;
  margin-bottom: 30px;
}

.header h1 {
  font-size: 2rem;
  color: #2c3e50;
  margin-bottom: 5px;
}

.subtitle {
  color: #666;
  font-size: 0.95rem;
}

.controls {
  display: flex;
  gap: 15px;
  margin-bottom: 25px;
  justify-content: center;
}

.btn-refresh {
  padding: 10px 20px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9rem;
}

.btn-refresh:hover {
  background: #2980b9;
}

.select-month {
  padding: 10px 15px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 0.9rem;
  min-width: 200px;
}

.loading {
  text-align: center;
  padding: 40px;
  color: #666;
}

.empty {
  text-align: center;
  padding: 60px 20px;
  background: #f8f9fa;
  border-radius: 12px;
  color: #666;
}

.hint {
  font-size: 0.85rem;
  color: #999;
  margin-top: 10px;
}

.reports-container {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.month-group {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

.month-header {
  font-size: 1.2rem;
  color: #2c3e50;
  margin-bottom: 15px;
  padding-bottom: 10px;
  border-bottom: 2px solid #3498db;
}

.reports-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.report-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.report-card:hover {
  background: #e8f4fc;
  transform: translateX(5px);
}

.report-date {
  font-weight: 600;
  color: #3498db;
  min-width: 120px;
}

.report-preview {
  flex: 1;
  color: #666;
  font-size: 0.9rem;
  line-height: 1.4;
}

.btn-delete {
  background: none;
  border: none;
  cursor: pointer;
  opacity: 0.3;
  transition: opacity 0.2s;
  padding: 5px;
}

.report-card:hover .btn-delete {
  opacity: 1;
}

.btn-delete:hover {
  transform: scale(1.2);
}

/* Modal */
.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.modal-content {
  background: white;
  border-radius: 16px;
  max-width: 900px;
  max-height: 85vh;
  width: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 25px;
  border-bottom: 1px solid #eee;
}

.modal-header h2 {
  margin: 0;
  font-size: 1.3rem;
  color: #2c3e50;
}

.btn-close {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #999;
  padding: 5px 10px;
}

.btn-close:hover {
  color: #333;
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 25px;
}

.markdown-body {
  line-height: 1.7;
  color: #333;
}

.markdown-body :deep(h1),
.markdown-body :deep(h2),
.markdown-body :deep(h3) {
  color: #2c3e50;
  margin-top: 20px;
}

.markdown-body :deep(li) {
  margin: 8px 0;
}

.modal-footer {
  padding: 15px 25px;
  border-top: 1px solid #eee;
  display: flex;
  justify-content: flex-end;
}

.btn-obsidian {
  padding: 10px 20px;
  background: #7c3aed;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9rem;
}

.btn-obsidian:hover {
  background: #6d28d9;
}
</style>
