<template>
  <div class="analyzed-content">
    <div class="header">
      <h1>📊 Contenido Analizado</h1>
      <button @click="load" class="btn-refresh">🔄</button>
    </div>

    <div class="days-filter">
      <button 
        v-for="d in days" 
        :key="d"
        :class="{ active: selectedDay === d }"
        @click="selectedDay = selectedDay === d ? '' : d"
        class="day-btn"
      >
        {{ formatDayLabel(d) }}
      </button>
    </div>

    <div class="stats">
      <div class="stat high">
        <span class="number">{{ highCount }}</span>
        <span class="label">🔴 Alta Prioridad</span>
      </div>
      <div class="stat medium">
        <span class="number">{{ mediumCount }}</span>
        <span class="label">🟡 Media Prioridad</span>
      </div>
      <div class="stat total">
        <span class="number">{{ items.length }}</span>
        <span class="label">📊 Total Analizado</span>
      </div>
    </div>

    <div v-if="loading" class="loading">Cargando...</div>
    
    <div v-else-if="items.length === 0" class="empty">
      <p>No hay contenido analizado todavía.</p>
      <p class="hint">Se genera automáticamente cada día a las 5 AM</p>
    </div>

    <div v-else class="items-list">
      <div 
        v-for="item in filteredItems" 
        :key="item.id" 
        class="item-card"
        :class="item.classification"
      >
        <div class="card-header">
          <span class="classification-badge" :class="item.classification">
            {{ item.classification === 'high' ? '🔴 ALTA' : '🟡 MEDIA' }}
          </span>
          <span class="source">{{ item.source_table }}</span>
        </div>
        
        <h3>{{ item.original_title }}</h3>
        
        <div class="scores">
          <div class="score">
            <span class="score-label">Importancia</span>
            <div class="score-bar">
              <div class="score-fill" :style="{width: item.importance_score * 10 + '%'}"></div>
            </div>
            <span class="score-value">{{ item.importance_score }}/10</span>
          </div>
          <div class="score">
            <span class="score-label">Aplicabilidad</span>
            <div class="score-bar">
              <div class="score-fill applicability" :style="{width: item.applicability_score * 10 + '%'}"></div>
            </div>
            <span class="score-value">{{ item.applicability_score }}/10</span>
          </div>
        </div>

        <div class="reason">
          <strong>Razón:</strong> {{ item.selection_reason }}
        </div>

        <div v-if="item.analysis_full" class="analysis">
          <strong>📝 Análisis:</strong>
          <p>{{ item.analysis_full }}</p>
        </div>

        <div class="card-footer">
          <span class="date">📅 {{ formatDate(item.analyzed_at) }}</span>
          <a v-if="item.original_url" :href="item.original_url" target="_blank" class="btn-link">🔗 Ver original</a>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API = ''
const items = ref([])
const loading = ref(false)
const selectedDay = ref('')

const days = computed(() => {
  const daySet = new Set()
  items.value.forEach(item => {
    if (item.analyzed_at) {
      daySet.add(item.analyzed_at.split('T')[0])
    }
  })
  return Array.from(daySet).sort().reverse()
})

const filteredItems = computed(() => {
  if (!selectedDay.value) return items.value
  return items.value.filter(item => item.analyzed_at?.startsWith(selectedDay.value))
})

const highCount = computed(() => items.value.filter(i => i.classification === 'high').length)
const mediumCount = computed(() => items.value.filter(i => i.classification === 'medium').length)

const formatDayLabel = (d) => {
  const today = new Date().toISOString().split('T')[0]
  const yesterday = new Date(Date.now() - 86400000).toISOString().split('T')[0]
  if (d === today) return 'Hoy'
  if (d === yesterday) return 'Ayer'
  return new Date(d).toLocaleDateString('es-ES', { month: 'short', day: 'numeric' })
}

const formatDate = (d) => {
  if (!d) return ''
  return new Date(d).toLocaleDateString('es-ES', { 
    day: '2-digit', 
    month: 'short', 
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const load = async () => {
  loading.value = true
  try {
    const res = await axios.get(`${API}/api/research/analyzed-content`)
    items.value = res.data.items || []
  } catch (e) {
    console.error('Error loading:', e)
    items.value = []
  }
  loading.value = false
}

onMounted(load)
</script>

<style scoped>
.analyzed-content {
  padding: 20px;
  max-width: 1000px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header h1 {
  font-size: 1.8rem;
  color: #2c3e50;
}

.btn-refresh {
  background: var(--accent, #3498db);
  color: white;
  border: none;
  width: 40px;
  height: 40px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 18px;
}

.days-filter {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 20px;
}

.day-btn {
  padding: 6px 14px;
  border: 1px solid #ddd;
  border-radius: 20px;
  background: white;
  cursor: pointer;
  font-size: 0.85rem;
}

.day-btn:hover { background: #f0f0f0; }
.day-btn.active { background: #3498db; color: white; border-color: #3498db; }

.stats {
  display: flex;
  gap: 20px;
  margin-bottom: 25px;
}

.stat {
  flex: 1;
  padding: 15px;
  border-radius: 12px;
  text-align: center;
}

.stat.high { background: #7f1d1d; }
.stat.medium { background: #78350f; }
.stat.total { background: #312e81; }

.stat .number {
  display: block;
  font-size: 2rem;
  font-weight: bold;
}

.stat.high .number { color: #fca5a5; }
.stat.medium .number { color: #fcd34d; }
.stat.total .number { color: #a5b4fc; }

.loading, .empty {
  text-align: center;
  padding: 60px;
  background: #f3f4f6;
  border-radius: 12px;
  color: #4b5563;
}

.hint { font-size: 0.85rem; color: #999; margin-top: 10px; }

.items-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.item-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  border-left: 4px solid #ddd;
}

.item-card.high { border-left-color: #fca5a5; }
.item-card.medium { border-left-color: #fcd34d; }

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.classification-badge {
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: bold;
}

.classification-badge.high { background: #7f1d1d; color: #fca5a5; }
.classification-badge.medium { background: #78350f; color: #fcd34d; }

.source {
  color: #4b5563;
  font-size: 0.85rem;
  text-transform: uppercase;
}

.item-card h3 {
  margin: 0 0 15px 0;
  color: #2c3e50;
  font-size: 1.1rem;
}

.scores {
  display: flex;
  gap: 20px;
  margin-bottom: 15px;
}

.score {
  flex: 1;
}

.score-label {
  font-size: 0.8rem;
  color: #4b5563;
  display: block;
  margin-bottom: 5px;
}

.score-bar {
  height: 8px;
  background: #e5e7eb;
  border-radius: 4px;
  overflow: hidden;
}

.score-fill {
  height: 100%;
  background: #3498db;
  border-radius: 4px;
  transition: width 0.3s;
}

.score-fill.applicability { background: #10b981; }

.score-value {
  font-size: 0.85rem;
  font-weight: bold;
  color: #2c3e50;
}

.reason {
  font-size: 0.9rem;
  color: #1f2937;
  padding: 10px;
  background: #f3f4f6;
  border-radius: 8px;
  margin-bottom: 10px;
}

.analysis {
  font-size: 0.9rem;
  color: #111827;
  padding: 10px;
  background: #fef3c7; color: #92400e;
  border-radius: 8px;
  margin-bottom: 10px;
}

.analysis p { margin: 5px 0 0 0; }

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 10px;
  border-top: 1px solid #eee;
}

.date { font-size: 0.8rem; color: #999; }

.btn-link {
  padding: 6px 12px;
  background: #3498db;
  color: white;
  text-decoration: none;
  border-radius: 6px;
  font-size: 0.85rem;
}
</style>
