<template>
  <div class="creators">
    <div class="page-header">
      <div>
        <h1>👥 Creadores</h1>
      <button @click="extraerTodos" class="btn-rules" :disabled="extrayendo">
        {{ extrayendo ? '⏳ Extrayendo...' : '📥 Extraer Todos' }}
      </button>
        <p>Gestiona tus creadores favoritos</p>
      </div>
      <button @click="openModal()" class="btn-primary">➕ Añadir</button>
    </div>

    <div class="tabs">
      <button :class="{ active: tab === 'tiktok' }" @click="tab = 'tiktok'">📱 TikTok</button>
      <button :class="{ active: tab === 'youtube' }" @click="tab = 'youtube'">▶️ YouTube</button>
      <button :class="{ active: tab === 'linkedin' }" @click="tab = 'linkedin'">💼 LinkedIn</button>
    </div>

    <div class="grid">
      <div v-for="c in creators[tab]" :key="c.name" class="card" @click="edit(c)">
        <div class="avatar">{{ (c.display || c.name || '?').substring(0,2).toUpperCase() }}</div>
        <div class="info">
          <div class="name">{{ c.display || c.name }}</div>
          <div class="handle">@{{ c.name }}</div>
        </div>
        <div class="score" :class="getScore(c.score)">{{ c.score || 5 }}</div>
        <button @click.stop="actualizar(c)" class="btn-update" :disabled="updating === c.name" title="Actualizar info">
  {{ updating === c.name ? '⏳' : '🔄' }}
</button>
<button @click.stop="extraerVideos(c)" class="btn-extract" :disabled="extracting === c.name" title="Extraer últimos 5 videos">
  {{ extracting === c.name ? '⏳' : '📺' }}
</button>
        <button @click.stop="delCreator(c)" class="btn-del">🗑️</button>
      </div>
    </div>

    <div v-if="showModal" class="modal" @click.self="showModal = false">
      <div class="modal-content">
        <h2>Añadir Creador</h2>
        <select v-model="form.platform" class="input">
          <option value="tiktok">TikTok</option>
          <option value="youtube">YouTube</option>
          <option value="linkedin">LinkedIn</option>
        </select>
        <input v-model="form.url" @input="extractFromUrl" placeholder="O URL del perfil" class="input">
        <input v-model="form.username" placeholder="Usuario *" class="input">
        <input v-model="form.display" placeholder="Nombre" class="input">
        <input v-model="form.categoria" placeholder="Categoría" class="input">
        <input v-model.number="form.puntuacion" type="number" min="0" max="10" placeholder="Puntuación" class="input">
        <div class="actions">
          <button @click="showModal = false" class="btn-sec">Cancelar</button>
          <button @click="extractProfileInfo" :disabled="extractingNew" class="btn-sec">
            {{ extractingNew ? '⏳' : '🔍' }} Info
          </button>
          <button @click="saveCreator" :disabled="extractingNew" class="btn-primary">
            {{ extractingNew ? '⏳' : '💾' }} Guardar
          </button>
        </div>
      </div>
    </div>

    <!-- Edit Modal -->
    <div v-if="isEditing" class="modal" @click.self="isEditing = false">
      <div class="modal-content edit-modal">
        <div class="edit-header">
          <div class="edit-avatar">{{ (editCreator.display || editCreator.name || '?').substring(0,2).toUpperCase() }}</div>
          <div class="edit-title">
            <h2>{{ editCreator.display || editCreator.name }}</h2>
            <span class="edit-handle">@{{ editCreator.name }}</span>
          </div>
        </div>
        
        <div class="field">
          <label>🔗 URL del perfil</label>
          <input v-model="editCreator.url" class="input" placeholder="https://...">
        </div>
        
        <div class="edit-section">
          <h3>📝 Información</h3>
          <div class="field">
            <label>Display Name</label>
            <input v-model="editCreator.display" class="input" placeholder="Nombre público">
          </div>
          <div class="field">
            <label>Descripción / Bio</label>
            <textarea v-model="editCreator.bio" class="input textarea" placeholder="Descripción del creador..." rows="3"></textarea>
          </div>
        </div>
        
        <div class="edit-section">
          <h3>📊 Estadísticas</h3>
          <div class="stats-row">
            <div class="stat-box">
              <label>Seguidores</label>
              <input v-model.number="editCreator.followers" type="number" class="input">
            </div>
            <div class="stat-box">
              <label>Puntuación (0-10)</label>
              <input v-model.number="editCreator.score" type="number" min="0" max="10" class="input">
            </div>
          </div>
        </div>
        
        <div class="edit-section">
          <h3>🏷️ Clasificación</h3>
          <div class="field">
            <label>Categoría</label>
            <select v-model="editCreator.categoria" class="input">
              <option>General</option>
              <option>Tecnología</option>
              <option>Educación</option>
              <option>Entretenimiento</option>
              <option>Negocios</option>
              <option>Salud</option>
              <option>Finanzas</option>
              <option>Gaming</option>
            </select>
          </div>
        </div>
        
        <div class="modal-actions">
          <button @click="scrapeAndUpdate" :disabled="scrapeLoading" class="btn-scrape">
            {{ scrapeLoading ? '⏳' : '🕷️' }} Scrapear
          </button>
          <button @click="isEditing = false" class="btn-sec">Cancelar</button>
          <button @click="updateCreator" class="btn-primary">💾 Guardar</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API = '' // Uses vite proxy to localhost:8000
const tab = ref('tiktok')
const showModal = ref(false)
const creators = ref({ tiktok: [], youtube: [], linkedin: [] })
const form = ref({ platform: 'tiktok', username: '', display: '', categoria: 'General', puntuacion: 5 })

const getScore = (s) => s >= 8 ? 'high' : s >= 5 ? 'med' : 'low'

const load = async () => {
  const [t, y, l] = await Promise.all([
    axios.get(`${API}/api/creators/tiktok`),
    axios.get(`${API}/api/creators/youtube`),
    axios.get(`${API}/api/creators/linkedin`)
  ])
  creators.value = { tiktok: t.data || [], youtube: y.data || [], linkedin: l.data || [] }
}

const openModal = () => {
  form.value = { platform: tab.value, username: '', display: '', categoria: 'General', puntuacion: 5, url: '' }
  showModal.value = true
}

const saveCreator = async () => {
  let username = form.value.username.trim()
  
  // Extract username from URL if provided
  if (username.includes('tiktok.com/')) {
    username = username.split('tiktok.com/')[1].split('/')[0].replace('@','')
  } else if (username.includes('youtube.com/')) {
    username = username.split('@')[1] || username.split('youtube.com/')[1].split('/')[0]
  } else if (username.includes('linkedin.com/in/')) {
    username = username.split('linkedin.com/in/')[1].split('/')[0]
  }
  
  form.value.username = username.replace('@','')
  
  try {
    await axios.post(`${API}/api/creators/${form.value.platform}`, form.value)
    showModal.value = false
    load()
    alert('✅ Guardado y actualizado!')
  } catch (e) {
    alert('Error: ' + (e.response?.data?.error || e.message))
  }
}

const editCreator = ref(null)
const isEditing = ref(false)

const updating = ref(null)
const extracting = ref(null)
const extractingNew = ref(false)
const scrapeLoading = ref(false)
const extrayendo = ref(false)

const extraerTodos = async () => {
  if (!confirm('¿Extraer contenido de todos los creadores activos?')) return
  extrayendo.value = true
  try {
    const res = await axios.post(`${API}/api/creators/extraer-reglas`)
    alert(`✅ Extraídos: ${res.data.extraidos}, Duplicados: ${res.data.duplicados}, Errores: ${res.data.errores}`)
  } catch (e) {
    alert('Error: ' + e.message)
  }
  extrayendo.value = false
}

const extraerVideos = async (c) => {
  extracting.value = c.name
  try {
    const res = await axios.post(`${API}/api/creators/${tab.value}/extraer-videos?username=${c.name}`)
    if (res.data.success) {
      alert(`✅ Extraídos: ${res.data.nuevos} nuevos, ${res.data.duplicados} duplicados`)
    } else {
      alert('⚠️ ' + (res.data.error || 'Error'))
    }
  } catch (e) {
    alert('Error: ' + e.message)
  }
  extracting.value = null
}

const actualizar = async (c) => {
  updating.value = c.name
  try {
    const res = await axios.post(`${API}/api/creators/${tab.value}/actualizar?username=${c.name}`)
    if (res.data.success) {
      alert(`✅ Actualizado: ${res.data.followers || 0} followers`)
    } else if (res.data.blocked) {
      alert('⚠️ TikTok está bloqueando el scraping. Puedes editar manualmente los datos.')
    } else {
      alert('⚠️ ' + (res.data.error || 'No se pudo actualizar - puede que la cuenta no exista o esté bloqueada'))
    }
  } catch (e) {
    alert('Error: ' + e.message)
  }
  updating.value = null
  load()
}

const edit = (c) => {
  editCreator.value = { ...c, platform: tab.value }
  isEditing.value = true
}

const updateCreator = async () => {
  // For now, delete and recreate
  try {
    await axios.delete(`${API}/api/creators/${editCreator.value.platform}/${editCreator.value.name}`)
    await axios.post(`${API}/api/creators/${editCreator.value.platform}`, {
      username: editCreator.value.name,
      display: editCreator.value.display || editCreator.value.name,
      categoria: editCreator.value.categoria || 'General',
      puntuacion: editCreator.value.score || 5,
      followers: editCreator.value.followers || 0
    })
    isEditing.value = false
    editCreator.value = null
    load()
    alert('✅ Actualizado!')
  } catch (e) {
    alert('Error: ' + e.message)
  }
}

const delCreator = async (c) => {
  if (!confirm('¿Eliminar ' + (c.display || c.name) + '?')) return
  try {
    const platform = tab.value
    const name = c.name
    await axios.delete(`${API}/api/creators/${platform}/${name}`, { maxRedirects: 0 })
    load()
  } catch (e) {
    console.error('Delete error:', e)
    alert('Error al eliminar: ' + (e.response?.data?.error || e.message))
  }
}

onMounted(load)
</script>

<style scoped>
.creators { padding: 0; }
.page-header { display: flex; justify-content: space-between; margin-bottom: 24px; }
.page-header h1 { font-size: 28px; }
.page-header p { color: var(--text-secondary); }
.btn-primary { background: var(--accent); color: white; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; }
.btn-sec { background: var(--bg-tertiary); color: white; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; }
.tabs { display: flex; gap: 8px; margin-bottom: 20px; }
.tabs button { background: var(--bg-secondary); color: var(--text-secondary); border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; }
.tabs button.active { background: var(--accent); color: white; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 12px; }
.card { background: var(--bg-secondary); padding: 16px; border-radius: 12px; display: flex; align-items: center; gap: 12px; }
.avatar { width: 48px; height: 48px; background: linear-gradient(135deg, var(--accent), #ec4899); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; }
.info { flex: 1; }
.name { font-weight: 600; }
.handle { color: var(--text-muted); font-size: 14px; }
.score { padding: 6px 12px; border-radius: 8px; font-weight: bold; }
.score.high { background: rgba(16,185,129,0.2); color: #10b981; }
.score.med { background: rgba(245,158,11,0.2); color: #f59e0b; }
.score.low { background: rgba(239,68,68,0.2); color: #ef4444; }
.btn-update { background: #10b981; color: white; border: none; padding: 6px 10px; border-radius: 6px; cursor: pointer; margin-right: 4px; }
.btn-update:disabled { opacity: 0.7; cursor: wait; }
.btn-scrape { background: #10b981; color: white; border: none; padding: 10px 16px; border-radius: 8px; cursor: pointer; margin-right: 8px; }
.btn-extract { background: #8b5cf6; color: white; border: none; padding: 6px 10px; border-radius: 6px; cursor: pointer; margin-right: 4px; }
.btn-extract:disabled { opacity: 0.7; cursor: wait; }
.btn-edit { background: #3b82f6; color: white; border: none; padding: 6px 10px; border-radius: 6px; cursor: pointer; margin-right: 4px; }
.btn-del { background: none; border: none; cursor: pointer; opacity: 0.6; }
.btn-del:hover { opacity: 1; }
.modal { position: fixed; inset: 0; background: rgba(0,0,0,0.7); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal-content { background: var(--bg-secondary); padding: 24px; border-radius: 16px; width: 100%; max-width: 400px; }
.modal-content h2 { margin-bottom: 16px; }
.input { width: 100%; padding: 12px; margin-bottom: 12px; background: var(--bg-primary); border: 1px solid var(--border); border-radius: 8px; color: white; }
.actions { display: flex; gap: 12px; justify-content: flex-end; margin-top: 16px; }
</style>
