<template>
  <div class="view">
    <div class="header">
      <h1>📚 Resultados de Investigación</h1>
      <button @click="load" class="btn-refresh">🔄</button>
    </div>

    <div class="stats">
      <div class="stat">📚 Research: {{ researchTasks.length }}</div>
      <div class="stat">✅ Completadas: {{ completedCount }}</div>
    </div>

    <div class="results-grid" v-if="researchTasks.length">
      <div v-for="task in researchTasks" :key="task.id" class="result-card">
        <div class="card-header">
          <span class="status" :class="task.status">{{ task.status }}</span>
          <span class="date">{{ formatDate(task.updated_at) }}</span>
        </div>
        <h3>{{ task.title }}</h3>
        <p class="description">{{ task.description }}</p>
        
        <div v-if="task.result_text" class="result-content">
          <h4>📝 Resultado:</h4>
          <pre>{{ task.result_text }}</pre>
        </div>
        
        <div v-if="task.comments" class="comments">
          <h4>💬 Comentarios:</h4>
          <p>{{ task.comments }}</p>
        </div>
        
        <div class="actions">
          <button @click="moveToDone(task)" v-if="task.status === 'review'" class="btn-done">✅ Completar</button>
        </div>
      </div>
    </div>
    
    <div v-else class="empty">
      <p>No hay investigaciones</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API = ''
const tasks = ref([])

const researchTasks = computed(() => tasks.value.filter(t => t.agent === 'research'))
const completedCount = computed(() => tasks.value.filter(t => t.status === 'done').length)

const load = async () => {
  const res = await axios.get(API + '/api/kanban/tasks')
  tasks.value = res.data
}

const formatDate = (d) => d ? new Date(d).toLocaleDateString('es-ES') : ''

const moveToDone = async (task) => {
  await axios.put(API + '/api/kanban/tasks/' + task.id, { status: 'done' })
  load()
}

onMounted(load)
</script>

<style scoped>
.view { padding: 20px; }
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.header h1 { font-size: 24px; margin: 0; }
.btn-refresh { background: var(--accent); color: white; border: none; width: 40px; height: 40px; border-radius: 8px; cursor: pointer; font-size: 18px; }
.stats { display: flex; gap: 20px; margin-bottom: 24px; }
.stat { background: var(--bg-secondary); padding: 12px 20px; border-radius: 8px; font-weight: 600; }
.results-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(400px, 1fr)); gap: 16px; }
.result-card { background: var(--bg-secondary); border-radius: 12px; padding: 20px; }
.card-header { display: flex; justify-content: space-between; margin-bottom: 12px; }
.status { padding: 4px 10px; border-radius: 4px; font-size: 12px; font-weight: bold; }
.status.review { background: #f59e0b; color: #000; }
.status.done { background: #22c55e; color: #fff; }
.date { color: var(--text-secondary); font-size: 12px; }
.result-card h3 { margin: 0 0 12px 0; font-size: 18px; }
.description { color: var(--text-secondary); font-size: 14px; margin-bottom: 16px; }
.result-content { background: #0f172a; padding: 16px; border-radius: 8px; margin-bottom: 12px; }
.result-content h4 { margin: 0 0 8px 0; color: #22c55e; font-size: 14px; }
.result-content pre { margin: 0; white-space: pre-wrap; font-size: 13px; color: #ccc; }
.comments { background: #3b82f620; border: 1px solid #3b82f6; padding: 12px; border-radius: 8px; margin-bottom: 12px; }
.comments h4 { margin: 0 0 8px 0; color: #3b82f6; font-size: 14px; }
.comments p { margin: 0; font-size: 13px; }
.actions { margin-top: 16px; }
.btn-done { background: #22c55e; color: white; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; }
.empty { text-align: center; padding: 60px; color: var(--text-secondary); }
</style>
