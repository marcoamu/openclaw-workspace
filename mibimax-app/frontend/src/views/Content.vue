<template>
  <div class="view">
    <div class="header">
      <h1>📺 Gestión de Contenido</h1>
      <button @click="load" class="btn-refresh">🔄</button>
    </div>
    
    <div class="tabs">
      <button :class="{ active: tab === 'tiktok' }" @click="tab = 'tiktok'">
        🎵 TikTok <span class="count">{{ content.tiktok.length }}</span>
      </button>
      <button :class="{ active: tab === 'youtube' }" @click="tab = 'youtube'">
        ▶️ YouTube <span class="count">{{ content.youtube.length }}</span>
      </button>
      <button :class="{ active: tab === 'linkedin' }" @click="tab = 'linkedin'">
        💼 LinkedIn <span class="count">{{ content.linkedin.length }}</span>
      </button>
    </div>

    <div class="filters">
      <select v-model="filterCreator" class="select">
        <option value="">Todos los creadores</option>
        <option v-for="c in allCreators" :key="c.id" :value="c.id">{{ c.display || c.name }}</option>
      </select>
    </div>

    <div class="content-grid" v-if="filteredContent.length">
      <div v-for="c in filteredContent" :key="c.id" class="content-card" :class="c.plataforma">
        <div class="card-header">
          <span class="platform" :class="c.plataforma">{{ c.plataforma }}</span>
          <div class="rating" @click="openEdit(c)">
            <span v-for="n in 5" :key="n" :class="{filled: n <= (c.calificacion || 0)}">★</span>
          </div>
        </div>
        <div class="card-body" @click="openEdit(c)">
          <h3>{{ c.titulo || 'Sin título' }}</h3>
          <p class="creator">👤 {{ getCreatorName(c.creator_id) }}</p>
          <div class="dates">
            <span v-if="c.fecha_publicacion" class="date-pub">📅 {{ formatDate(c.fecha_publicacion) }}</span>
            <span class="date-extract">🕒 Extraído: {{ formatDate(c.fecha_extraccion) }}</span>
          </div>
        </div>
        <div class="card-stats">
          <span v-if="c.views">👁️ {{ formatNum(c.views) }}</span>
          <span v-if="c.likes">❤️ {{ formatNum(c.likes) }}</span>
        </div>
        <div class="card-actions">
          <a :href="c.video_url || c.url" target="_blank" class="btn-link">🔗 Ver</a>
          <button v-if="c.transcripcion" @click="verTranscripcion(c)" class="btn-action">📄 Transcripción</button>
          <button @click="transcribir(c)" class="btn-action" :disabled="c.transcripcion_status === 'processing'">
            <span v-if="c.transcripcion_status === 'processing'">⏳</span>
            <span v-else-if="c.transcripcion">✅</span>
            <span v-else>📝</span>
          </button>
          <button @click="eliminar(c)" class="btn-delete">🗑️</button>
        </div>
      </div>
    </div>
    
    <div v-else class="empty">
      <p>No hay contenido disponible</p>
    </div>

    <!-- Edit Modal -->
    <div v-if="showEdit" class="modal" @click.self="showEdit = false">
      <div class="modal-content">
        <h2>Editar Contenido</h2>
        
        <div class="field">
          <label>Título</label>
          <input v-model="editData.titulo" class="input">
        </div>
        
        <div class="field">
          <label>Fecha de Publicación</label>
          <input v-model="editData.fecha_publicacion" type="date" class="input">
        </div>
        
        <div class="field">
          <label>Puntuación (1-5 estrellas)</label>
          <div class="star-input">
            <span v-for="n in 5" :key="n" @click="editData.calificacion = n" :class="{filled: n <= editData.calificacion}">★</span>
          </div>
        </div>
        
        <div class="field">
          <label>Transcripción</label>
          <textarea v-model="editData.transcripcion" class="input textarea" rows="6" placeholder="Transcripción del contenido..."></textarea>
        </div>
        
        <div class="modal-actions">
          <button @click="showEdit = false" class="btn-sec">Cancelar</button>
          <button @click="guardarEdicion" class="btn-primary">💾 Guardar</button>
        </div>
      </div>
    </div>

    <!-- Transcription Modal -->
    <div v-if="showTranscripcion" class="modal" @click.self="showTranscripcion = false">
      <div class="modal-content wide">
        <h2>📄 Transcripción</h2>
        <pre class="transcription-text">{{ currentTranscripcion }}</pre>
        <div class="modal-actions">
          <button @click="showTranscripcion = false" class="btn-primary">Cerrar</button>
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
const content = ref({ tiktok: [], youtube: [], linkedin: [] })
const creators = ref({ tiktok: [], youtube: [], linkedin: [] })
const filterCreator = ref('')
const showEdit = ref(false)
const showTranscripcion = ref(false)
const editData = ref({})
const currentTranscripcion = ref('')

const allCreators = computed(() => [...creators.value.tiktok, ...creators.value.youtube, ...creators.value.linkedin])
const currentContent = computed(() => content.value[tab.value] || [])
const filteredContent = computed(() => {
  if (!filterCreator.value) return currentContent.value
  return currentContent.value.filter(c => c.creator_id === filterCreator.value)
})

const getCreatorName = (id) => {
  const c = allCreators.value.find(x => x.id === id)
  return c?.display || c?.name || 'Desconocido'
}

const load = async () => {
  const [c, t, y, l] = await Promise.all([
    axios.get(`${API}/api/content`),
    axios.get(`${API}/api/creators/tiktok`),
    axios.get(`${API}/api/creators/youtube`),
    axios.get(`${API}/api/creators/linkedin`)
  ])
  content.value = c.data
  creators.value = { tiktok: t.data || [], youtube: y.data || [], linkedin: l.data || [] }
}

const openEdit = (item) => {
  editData.value = { ...item, fecha_publicacion: item.fecha_publicacion?.split('T')[0] }
  showEdit.value = true
}

const guardarEdicion = async () => {
  try {
    await axios.put(`${API}/api/content/${editData.value.id}`, editData.value)
    showEdit.value = false
    load()
    alert('✅ Guardado!')
  } catch (e) {
    alert('Error: ' + e.message)
  }
}

const verTranscripcion = (item) => {
  currentTranscripcion.value = item.transcripcion || 'No hay transcripción'
  showTranscripcion.value = true
}

const transcribir = async (item) => {
  item.transcribiendo = true
  try {
    await axios.post(`${API}/api/content/${item.id}/transcribe`)
    alert('✅ Transcripción iniciada')
  } catch (e) {
    alert('⚠️ Error: ' + (e.response?.data?.error || e.message))
  }
  item.transcribiendo = false
}

const eliminar = async (item) => {
  if (!confirm('¿Eliminar este contenido?')) return
  try {
    await axios.delete(`${API}/api/content/${item.id}`)
    load()
    alert('✅ Eliminado')
  } catch (e) {
    alert('Error: ' + e.message)
  }
}

const formatDate = (d) => {
  if (!d) return ''
  return new Date(d).toLocaleDateString('es-ES', { day: '2-digit', month: 'short', year: 'numeric' })
}

const formatNum = (n) => {
  if (!n) return '0'
  if (n >= 1000000) return (n / 1000000).toFixed(1) + 'M'
  if (n >= 1000) return (n / 1000).toFixed(1) + 'K'
  return n
}

onMounted(load)
</script>

<style scoped>
.view { padding: 20px; }
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.header h1 { font-size: 24px; margin: 0; }
.btn-refresh { background: var(--accent); color: white; border: none; width: 40px; height: 40px; border-radius: 8px; cursor: pointer; font-size: 18px; }
.tabs { display: flex; gap: 10px; margin-bottom: 16px; }
.tabs button { background: #1e293b; color: #94a3b8; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; display: flex; align-items: center; gap: 8px; }
.tabs button.active { background: #8b5cf6; color: white; }
.count { background: rgba(255,255,255,0.2); padding: 2px 8px; border-radius: 10px; font-size: 12px; }
.filters { margin-bottom: 20px; }
.select { background: #1e293b; border: 1px solid #334155; color: white; padding: 10px 16px; border-radius: 8px; min-width: 200px; }
.content-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; }
.content-card { background: #1e293b; border-radius: 12px; overflow: hidden; transition: transform 0.2s; border-left: 4px solid; cursor: pointer; }
.content-card.tiktok { border-color: #ff0050; }
.content-card.youtube { border-color: #f00; }
.content-card.linkedin { border-color: #0077b5; }
.content-card:hover { transform: translateY(-2px); }
.card-header { display: flex; justify-content: space-between; padding: 12px 16px; background: rgba(0,0,0,0.2); }
.platform { padding: 4px 10px; border-radius: 4px; font-size: 11px; font-weight: bold; text-transform: uppercase; }
.platform.tiktok { background: #ff0050; }
.platform.youtube { background: #f00; }
.platform.linkedin { background: #0077b5; }
.rating { color: #fbbf24; cursor: pointer; }
.rating span { opacity: 0.3; }
.rating span.filled { opacity: 1; }
.card-body { padding: 16px; }
.card-body h3 { margin: 0 0 8px 0; font-size: 15px; line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.creator { color: #94a3b8; font-size: 14px; margin: 0 0 8px 0; }
.dates { display: flex; flex-direction: column; gap: 4px; font-size: 11px; color: #64748b; }
.date-pub { color: #10b981; }
.card-stats { display: flex; gap: 16px; padding: 0 16px; font-size: 13px; color: #64748b; }
.card-stats span { display: flex; align-items: center; gap: 4px; }
.card-actions { padding: 12px 16px; border-top: 1px solid #334155; display: flex; gap: 8px; flex-wrap: wrap; }
.btn-link { flex: 1; text-align: center; background: #334155; color: white; padding: 8px; border-radius: 6px; text-decoration: none; min-width: 60px; }
.btn-link:hover { background: #475569; }
.btn-action { background: #3b82f6; color: white; border: none; padding: 8px 12px; border-radius: 6px; cursor: pointer; font-size: 12px; }
.btn-action:disabled { opacity: 0.7; }
.btn-delete { background: #ef4444; color: white; border: none; padding: 8px 12px; border-radius: 6px; cursor: pointer; }
.empty { text-align: center; padding: 60px; color: #64748b; }
.modal { position: fixed; inset: 0; background: rgba(0,0,0,0.8); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal-content { background: #1e293b; padding: 24px; border-radius: 16px; width: 100%; max-width: 450px; max-height: 90vh; overflow-y: auto; }
.modal-content.wide { max-width: 700px; }
.modal-content h2 { margin: 0 0 20px 0; }
.field { margin-bottom: 16px; }
.field label { display: block; font-size: 12px; color: #94a3b8; margin-bottom: 6px; }
.input { width: 100%; padding: 12px; background: #0f172a; border: 1px solid #334155; border-radius: 8px; color: white; box-sizing: border-box; }
.textarea { resize: vertical; min-height: 100px; }
.star-input { font-size: 24px; color: #fbbf24; cursor: pointer; }
.star-input span { opacity: 0.3; margin-right: 4px; }
.star-input span.filled { opacity: 1; }
.modal-actions { display: flex; gap: 12px; justify-content: flex-end; margin-top: 20px; }
.btn-primary { background: #8b5cf6; color: white; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; }
.btn-sec { background: #334155; color: white; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; }
.transcription-text { background: #0f172a; padding: 16px; border-radius: 8px; white-space: pre-wrap; font-size: 13px; max-height: 400px; overflow-y: auto; }
</style>
