<template>
  <div class="creators">
    <div class="page-header">
      <div>
        <h1>👥 Creadores</h1>
        <p>Gestiona tus creadores favoritos</p>
      </div>
      <button @click="openModal()" class="btn-primary">➕ Añadir</button>
    </div>

    <!-- Stats Summary -->
    <div class="stats-row">
      <div class="stat-card">
        <span class="stat-icon">📱</span>
        <div class="stat-info">
          <div class="stat-value">{{ creators.tiktok.length }}</div>
          <div class="stat-label">TikTok</div>
        </div>
      </div>
      <div class="stat-card">
        <span class="stat-icon">▶️</span>
        <div class="stat-info">
          <div class="stat-value">{{ creators.youtube.length }}</div>
          <div class="stat-label">YouTube</div>
        </div>
      </div>
      <div class="stat-card">
        <span class="stat-icon">💼</span>
        <div class="stat-info">
          <div class="stat-value">{{ creators.linkedin.length }}</div>
          <div class="stat-label">LinkedIn</div>
        </div>
      </div>
    </div>

    <div class="tabs">
      <button :class="{ active: tab === 'tiktok' }" @click="tab = 'tiktok'">
        📱 TikTok <span class="tab-count">{{ creators.tiktok.length }}</span>
      </button>
      <button :class="{ active: tab === 'youtube' }" @click="tab = 'youtube'">
        ▶️ YouTube <span class="tab-count">{{ creators.youtube.length }}</span>
      </button>
      <button :class="{ active: tab === 'linkedin' }" @click="tab = 'linkedin'">
        💼 LinkedIn <span class="tab-count">{{ creators.linkedin.length }}</span>
      </button>
    </div>

    <!-- Filters -->
    <div class="filters-row">
      <input v-model="search" placeholder="🔍 Buscar..." class="filter-input">
      <select v-model="filterCategory" class="filter-select">
        <option value="">Todas las categorías</option>
        <option v-for="cat in uniqueCategories" :key="cat" :value="cat">{{ cat }}</option>
      </select>
      <select v-model="sortBy" class="filter-select">
        <option value="score">Mejor puntuación</option>
        <option value="name">Alfabético</option>
        <option value="recent">Más recientes</option>
      </select>
    </div>

    <!-- Grid -->
    <div class="creators-grid" v-if="filteredCreators.length">
      <div v-for="c in filteredCreators" :key="c.name" class="creator-card" @click="edit(c)">
        <div class="card-header">
          <img v-if="c.foto" :src="c.foto" class="creator-photo" :alt="c.display">
          <div v-else class="creator-avatar">{{ (c.display || c.name || '?').substring(0,2).toUpperCase() }}</div>
          <div class="score-badge" :class="getScoreClass(c.score)">{{ c.score || '-' }}</div>
        </div>
        <div class="card-body">
          <div class="creator-name">{{ c.display || c.name }}</div>
          <div class="creator-handle">@{{ c.name }}</div>
          <div class="creator-category" v-if="c.categoria">{{ c.categoria }}</div>
        </div>
        <div class="card-stats" v-if="c.subscribers || c.seguidores">
          <span v-if="c.subscribers">👥 {{ fmtNumber(c.subscribers) }}</span>
          <span v-if="c.seguidores">👥 {{ fmtNumber(c.seguidores) }}</span>
        </div>
        <div class="card-actions">
          <button @click.stop="actualizar(c)" class="action-btn" title="Actualizar">🔄</button>
          <button @click.stop="extraerVideos(c)" class="action-btn" title="Ver videos">📺</button>
          <button @click.stop="delCreator(c)" class="action-btn delete" title="Eliminar">🗑️</button>
        </div>
      </div>
    </div>
    
    <div v-else class="empty-state">
      <p>No hay creadores que mostrar</p>
    </div>

    <!-- Add Modal -->
    <div v-if="showModal" class="modal" @click.self="showModal = false">
      <div class="modal-content">
        <h2>➕ Añadir Creador</h2>
        <div class="form-group">
          <label>Plataforma</label>
          <select v-model="form.platform" class="input">
            <option value="tiktok">📱 TikTok</option>
            <option value="youtube">▶️ YouTube</option>
            <option value="linkedin">💼 LinkedIn</option>
          </select>
        </div>
        <input v-model="form.url" @input="extractFromUrl" placeholder="URL del perfil" class="input">
        <input v-model="form.username" placeholder="Usuario *" class="input">
        <input v-model="form.display" placeholder="Nombre público" class="input">
        <input v-model="form.categoria" placeholder="Categoría" class="input">
        <input v-model.number="form.puntuacion" type="number" min="0" max="10" placeholder="Puntuación (0-10)" class="input">
        <div class="actions">
          <button @click="showModal = false" class="btn-sec">Cancelar</button>
          <button @click="saveCreator" class="btn-primary">💾 Guardar</button>
        </div>
      </div>
    </div>
  
    <!-- Edit Modal -->
    <div v-if="isEditing" class="modal" @click.self="isEditing = false">
      <div class="modal-content">
        <h2>✏️ Editar Creador</h2>
        <div class="form-group">
          <label>Usuario</label>
          <input v-model="editCreator.name" class="input" disabled>
        </div>
        <div class="form-group">
          <label>Nombre</label>
          <input v-model="editCreator.display" class="input">
        </div>
        <div class="form-group">
          <label>Categoría</label>
          <input v-model="editCreator.categoria" class="input">
        </div>
        <div class="form-group">
          <label>Puntuación (0-10)</label>
          <input v-model.number="editCreator.score" type="number" min="0" max="10" class="input">
        </div>
        <div class="form-group">
          <label>URL</label>
          <input v-model="editCreator.url" class="input">
        </div>
        <div class="actions">
          <button @click="scrapeCreator" class="btn-scrape">🕷️ Scrapear Info</button>
          <button @click="isEditing = false" class="btn-sec">Cancelar</button>
          <button @click="saveEdit" class="btn-primary">💾 Guardar</button>
        </div>
      </div>
    </div>
</div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API = ''
const tab = ref('tiktok')
const creators = ref({ tiktok: [], youtube: [], linkedin: [] })
const showModal = ref(false)
const isEditing = ref(false)
const search = ref('')
const filterCategory = ref('')
const sortBy = ref('score')

const form = ref({ platform: 'tiktok', username: '', display: '', categoria: '', puntuacion: 5, url: '' })
const editCreator = ref({})
const updating = ref('')
const extracting = ref('')

const uniqueCategories = computed(() => {
  const cats = new Set()
  creators.value[tab.value]?.forEach(c => {
    if (c.categoria) cats.add(c.categoria)
  })
  return Array.from(cats).sort()
})

const filteredCreators = computed(() => {
  let list = creators.value[tab.value] || []
  
  if (search.value) {
    const s = search.value.toLowerCase()
    list = list.filter(c => 
      (c.name || '').toLowerCase().includes(s) ||
      (c.display || '').toLowerCase().includes(s) ||
      (c.categoria || '').toLowerCase().includes(s)
    )
  }
  
  if (filterCategory.value) {
    list = list.filter(c => c.categoria === filterCategory.value)
  }
  
  if (sortBy.value === 'score') {
    list = [...list].sort((a, b) => (b.score || 0) - (a.score || 0))
  } else if (sortBy.value === 'name') {
    list = [...list].sort((a, b) => (a.display || a.name || '').localeCompare(b.display || b.name || ''))
  }
  
  return list
})

const getScoreClass = (score) => {
  if (!score) return 'neutral'
  if (score >= 8) return 'high'
  if (score >= 5) return 'medium'
  return 'low'
}

const fmtNumber = (n) => {
  if (!n) return '0'
  if (n >= 1000000) return (n / 1000000).toFixed(1) + 'M'
  if (n >= 1000) return (n / 1000).toFixed(1) + 'K'
  return n.toString()
}

const loadCreators = async () => {
  try {
    const [t, y, l] = await Promise.all([
      axios.get(`${API}/api/creators/tiktok`),
      axios.get(`${API}/api/creators/youtube`),
      axios.get(`${API}/api/creators/linkedin`)
    ])
    creators.value = { 
      tiktok: t.data?.tiktok || t.data || [], 
      youtube: y.data?.youtube || y.data || [], 
      linkedin: l.data?.linkedin || l.data || [] 
    }
  } catch (e) {
    console.error('Error loading creators:', e)
  }
}

const openModal = () => {
  form.value = { platform: tab.value, username: '', display: '', categoria: '', puntuacion: 5, url: '' }
  showModal.value = true
}

const edit = (c) => {
  editCreator.value = { ...c }
  isEditing.value = true
}

const saveCreator = async () => {
  if (!form.value.username) return
  try {
    await axios.post(`${API}/api/creators/${form.value.platform}`, form.value)
    showModal.value = false
    loadCreators()
  } catch (e) {
    alert('Error: ' + (e.response?.data?.error || e.message))
  }
}

const extractFromUrl = () => {
  const url = form.value.url
  if (url.includes('tiktok.com/')) {
    form.value.platform = 'tiktok'
    form.value.username = url.split('tiktok.com/')[1]?.split('/')[0]?.replace('@','')
  } else if (url.includes('youtube.com/') || url.includes('@')) {
    form.value.platform = 'youtube'
    form.value.username = url.split('@')[1] || url.split('youtube.com/')[1]?.split('/')[0]
  } else if (url.includes('linkedin.com/in/')) {
    form.value.platform = 'linkedin'
    form.value.username = url.split('linkedin.com/in/')[1]?.split('/')[0]
  }
}

const actualizar = async (c) => {
  updating.value = c.name
  try {
    await axios.post(`${API}/api/creators/${tab.value}/actualizar?username=${c.name}`)
    alert('✅ Actualizado')
    loadCreators()
  } catch (e) {
    alert('⚠️ Error al actualizar')
  }
  updating.value = ''
}

const extraerVideos = async (c) => {
  extracting.value = c.name
  try {
    await axios.post(`${API}/api/creators/${tab.value}/extraer-videos?username=${c.name}`)
    alert('✅ Videos extraídos')
  } catch (e) {
    alert('⚠️ Error')
  }
  extracting.value = ''
}

const delCreator = async (c) => {
  if (!confirm(`¿Eliminar a ${c.display || c.name}?`)) return
  try {
    await axios.delete(`${API}/api/creators/${tab.value}/${c.name}`)
    loadCreators()
  } catch (e) {
    alert('Error al eliminar')
  }
}

const saveEdit = async () => {
  try {
    await axios.put(`${API}/api/creators/${tab.value}/${editCreator.value.name}`, editCreator.value)
    isEditing.value = false
    loadCreators()
  } catch (e) {
    alert('Error: ' + (e.response?.data?.error || e.message))
  }
}

onMounted(loadCreators)
</script>

<style scoped>
.creators {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h1 {
  margin: 0;
  font-size: 28px;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: var(--bg-secondary, #1e1e2e);
  padding: 16px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.stat-icon {
  font-size: 32px;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
}

.stat-label {
  font-size: 12px;
  opacity: 0.7;
}

.tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.tabs button {
  background: var(--bg-secondary, #1e1e2e);
  border: none;
  padding: 12px 20px;
  border-radius: 8px;
  cursor: pointer;
  color: white;
  font-size: 14px;
  transition: all 0.2s;
}

.tabs button.active {
  background: #6366f1;
}

.tab-count {
  background: rgba(255,255,255,0.2);
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  margin-left: 8px;
}

.filters-row {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
  flex-wrap: wrap;
}

.filter-input, .filter-select {
  background: var(--bg-secondary, #1e1e2e);
  border: 1px solid #333;
  padding: 10px 16px;
  border-radius: 8px;
  color: white;
  min-width: 150px;
}

.creators-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 16px;
}

.creator-card {
  background: var(--bg-secondary, #1e1e2e);
  border-radius: 12px;
  padding: 16px;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.creator-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.3);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.creator-photo {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  object-fit: cover;
}

.creator-avatar {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  font-weight: bold;
}

.score-badge {
  background: #333;
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: bold;
}

.score-badge.high { background: #10b981; }
.score-badge.medium { background: #f59e0b; }
.score-badge.low { background: #ef4444; }
.score-badge.neutral { background: #666; }

.creator-name {
  font-weight: bold;
  font-size: 16px;
  margin-bottom: 4px;
}

.creator-handle {
  color: #888;
  font-size: 13px;
  margin-bottom: 8px;
}

.creator-category {
  background: rgba(99, 102, 241, 0.2);
  color: #818cf8;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  display: inline-block;
}

.card-stats {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #333;
  font-size: 13px;
  color: #888;
}

.card-stats span {
  margin-right: 12px;
}

.card-actions {
  display: flex;
  gap: 8px;
  margin-top: 12px;
}

.action-btn {
  flex: 1;
  background: #333;
  border: none;
  padding: 8px;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s;
}

.action-btn:hover {
  background: #444;
}

.action-btn.delete:hover {
  background: #ef4444;
}

.empty-state {
  text-align: center;
  padding: 60px;
  color: #666;
}

.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.modal-content {
  background: var(--bg-secondary, #1e1e2e);
  padding: 24px;
  border-radius: 16px;
  width: 90%;
  max-width: 400px;
}

.modal-content h2 {
  margin-top: 0;
  margin-bottom: 20px;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-size: 14px;
  color: #888;
}

.input {
  width: 100%;
  background: #2a2a3e;
  border: 1px solid #333;
  padding: 12px;
  border-radius: 8px;
  color: white;
  margin-bottom: 12px;
  box-sizing: border-box;
}

.actions {
  display: flex;
  gap: 12px;
  margin-top: 20px;
}

.btn-scrape {
  background: #f59e0b;
  color: white;
  padding: 12px 24px;
  border-radius: 8px;
  border: none;
  cursor: pointer;
}

.btn-primary, .btn-sec {
  padding: 12px 24px;
  border-radius: 8px;
  border: none;
  cursor: pointer;
  font-size: 14px;
}

.btn-primary {
  background: #6366f1;
  color: white;
}

.btn-sec {
  background: #333;
  color: white;
}
</style>
