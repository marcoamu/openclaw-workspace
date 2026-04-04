<template>
  <div class="research-page">
    <div class="header">
      <h1>🔬 Research Hub</h1>
      <p>Centro de investigaciones guardadas</p>
    </div>

    <div class="actions">
      <button @click="loadResearches" class="btn">🔄 Refresh</button>
      <button @click="syncFromKanban" class="btn">📥 Sync from Kanban</button>
    </div>

    <div v-if="loading" class="loading">Cargando...</div>
    
    <div v-else class="research-grid">
      <div v-for="r in researches" :key="r.id" class="research-card">
        <div class="card-header">
          <span class="category">{{ r.category }}</span>
          <span class="date">{{ formatDate(r.created_at) }}</span>
        </div>
        <h3>{{ r.title }}</h3>
        <p class="preview">{{ r.summary }}</p>
        <div class="card-footer">
          <button @click="viewDetail(r)" class="btn-small">📖 Ver más</button>
          <button @click="openInObsidian(r)" class="btn-small">📓 Abrir en Obsidian</button>
        </div>
      </div>
    </div>

    <div v-if="researches.length === 0 && !loading" class="empty">
      <p>No hay investigaciones guardadas.</p>
      <p>Crea una tarea en el Kanban con categoría "research" para iniciar.</p>
    </div>

    <!-- Modal Detail -->
    <div v-if="selected" class="modal">
      <div class="modal-content">
        <span class="close" @click="selected = null">&times;</span>
        <h2>{{ selected.title }}</h2>
        <div class="meta">
          <span>Categoría: {{ selected.category }}</span>
          <span>Creado: {{ formatDate(selected.created_at) }}</span>
        </div>
        <div class="content">{{ selected.full_text }}</div>
        <div class="actions">
          <button @click="saveToObsidian(selected)" class="btn">💾 Guardar en Obsidian</button>
          <button @click="deleteResearch(selected.id)" class="btn btn-danger">🗑️ Eliminar</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API = ''
const researches = ref([])
const loading = ref(false)
const selected = ref(null)

const loadResearches = async () => {
  loading.value = true
  try {
    const r = await axios.get(API + '/api/research/list')
    researches.value = r.data
  } catch (e) {
    console.error(e)
  }
  loading.value = false
}

const syncFromKanban = async () => {
  loading.value = true
  try {
    await axios.post(API + '/api/research/sync-from-kanban')
    await loadResearches()
  } catch (e) {
    console.error(e)
  }
  loading.value = false
}

const viewDetail = (r) => {
  selected.value = r
}

const formatDate = (d) => {
  if (!d) return ''
  return new Date(d).toLocaleDateString('es-ES', { year: 'numeric', month: 'short', day: 'numeric' })
}

const openInObsidian = (r) => {
  // Open in Obsidian via file system
  const path = `/root/.obsidian/Research/${r.id}.md`
  window.open(`file://${path}`)
}

const saveToObsidian = async (r) => {
  try {
    await axios.post(API + '/api/research/save-obsidian', { id: r.id })
    alert('Guardado en Obsidian!')
  } catch (e) {
    alert('Error: ' + e.message)
  }
}

const deleteResearch = async (id) => {
  if (!confirm('¿Eliminar esta investigación?')) return
  try {
    await axios.delete(API + '/api/research/' + id)
    researches.value = researches.value.filter(r => r.id !== id)
    selected.value = null
  } catch (e) {
    console.error(e)
  }
}

onMounted(loadResearches)
</script>

<style scoped>
.research-page { padding: 20px; max-width: 1200px; margin: 0 auto; }
.header { text-align: center; margin-bottom: 30px; }
.header h1 { color: #4ecdc4; font-size: 32px; }
.header p { color: #888; }

.actions { display: flex; gap: 10px; margin-bottom: 20px; }
.btn { background: #4ecdc4; color: #0f0f23; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; }
.btn-danger { background: #e74c3c; color: white; }

.loading { text-align: center; padding: 40px; color: #888; }
.empty { text-align: center; padding: 60px; color: #666; }

.research-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(350px, 1fr)); gap: 20px; }
.research-card { background: #1a1a2e; border-radius: 12px; padding: 20px; }
.card-header { display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 12px; }
.category { background: #4ecdc4; color: #0f0f23; padding: 3px 10px; border-radius: 15px; }
.date { color: #666; }
.research-card h3 { color: #fff; margin-bottom: 10px; font-size: 16px; }
.preview { color: #aaa; font-size: 13px; line-height: 1.5; max-height: 80px; overflow: hidden; }
.card-footer { margin-top: 15px; display: flex; gap: 10px; }
.btn-small { background: #333; color: #fff; border: none; padding: 6px 12px; border-radius: 6px; cursor: pointer; font-size: 12px; }

.modal { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.8); display: flex; align-items: center; justify-content: center; z-index: 1000; }
.modal-content { background: #1a1a2e; border-radius: 12px; padding: 30px; max-width: 800px; width: 90%; max-height: 80vh; overflow-y: auto; }
.close { float: right; font-size: 24px; cursor: pointer; color: #888; }
.modal-content h2 { color: #4ecdc4; margin-bottom: 15px; }
.meta { display: flex; gap: 20px; color: #888; font-size: 13px; margin-bottom: 20px; }
.content { color: #ccc; line-height: 1.7; white-space: pre-wrap; }
</style>
