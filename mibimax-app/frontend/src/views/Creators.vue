<template>
  <div class="creators">
    <div class="page-header">
      <div>
        <h1>👥 Creadores</h1>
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
      <div v-for="c in creators[tab]" :key="c.name" class="card">
        <div class="avatar">{{ (c.display || c.name || '?').substring(0,2).toUpperCase() }}</div>
        <div class="info">
          <div class="name">{{ c.display || c.name }}</div>
          <div class="handle">@{{ c.name }}</div>
        </div>
        <div class="score" :class="getScore(c.score)">{{ c.score || 5 }}</div>
        <button @click="delCreator(c)" class="btn-del">🗑️</button>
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
        <input v-model="form.username" placeholder="Usuario *" class="input">
        <input v-model="form.display" placeholder="Nombre" class="input">
        <input v-model="form.categoria" placeholder="Categoría" class="input">
        <input v-model.number="form.puntuacion" type="number" min="0" max="10" placeholder="Puntuación" class="input">
        <div class="actions">
          <button @click="showModal = false" class="btn-sec">Cancelar</button>
          <button @click="saveCreator" class="btn-primary">Guardar</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API = ''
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
  form.value = { platform: tab.value, username: '', display: '', categoria: 'General', puntuacion: 5 }
  showModal.value = true
}

const saveCreator = async () => {
  try {
    await axios.post(`${API}/api/creators/${form.value.platform}`, form.value)
    showModal.value = false
    load()
    alert('✅ Guardado!')
  } catch (e) {
    alert('Error: ' + e.message)
  }
}

const delCreator = async (c) => {
  if (!confirm('¿Eliminar?')) return
  try {
    await axios.delete(`${API}/api/creators/${tab.value}/${c.name}`)
    load()
  } catch (e) {
    alert('Error: ' + e.message)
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
.btn-del { background: none; border: none; cursor: pointer; opacity: 0.6; }
.btn-del:hover { opacity: 1; }
.modal { position: fixed; inset: 0; background: rgba(0,0,0,0.7); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal-content { background: var(--bg-secondary); padding: 24px; border-radius: 16px; width: 100%; max-width: 400px; }
.modal-content h2 { margin-bottom: 16px; }
.input { width: 100%; padding: 12px; margin-bottom: 12px; background: var(--bg-primary); border: 1px solid var(--border); border-radius: 8px; color: white; }
.actions { display: flex; gap: 12px; justify-content: flex-end; margin-top: 16px; }
</style>
