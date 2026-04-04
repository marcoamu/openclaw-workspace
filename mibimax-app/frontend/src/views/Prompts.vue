<template>
  <div class="prompts-page">
    <div class="header">
      <h1>💡 Prompts de IA</h1>
      <div class="header-actions">
        <button @click="collectNew" :disabled="collecting" class="btn-collect">
          {{ collecting ? '⏳ Collecting...' : '📥 Nuevo Prompt' }}
        </button>
        <button @click="loadPrompts" class="btn-refresh">🔄</button>
      </div>
    </div>

    <!-- Stats -->
    <div class="stats">
      <div class="stat high" @click="filterRating = 'high'">
        <span class="number">{{ counts.high }}</span>
        <span class="label">🔴 Alta</span>
      </div>
      <div class="stat medium" @click="filterRating = 'medium'">
        <span class="number">{{ counts.medium }}</span>
        <span class="label">🟡 Media</span>
      </div>
      <div class="stat low" @click="filterRating = 'low'">
        <span class="number">{{ counts.low }}</span>
        <span class="label">🟢 Baja</span>
      </div>
      <div class="stat total" @click="filterRating = ''">
        <span class="number">{{ counts.total }}</span>
        <span class="label">📊 Total</span>
      </div>
    </div>

    <!-- Filters -->
    <div class="filters">
      <select v-model="filterRating" @change="loadPrompts" class="select">
        <option value="">Todas las calificaciones</option>
        <option value="high">🔴 Alta</option>
        <option value="medium">🟡 Media</option>
        <option value="low">🟢 Baja</option>
      </select>
      <select v-model="filterCategory" @change="loadPrompts" class="select">
        <option value="">Todas las categorías</option>
        <option value="imagen">🖼️ Imagen</option>
        <option value="gitreverse">🔄 GitReverse</option>
        <option value="midjourney">Midjourney</option>
        <option value="dalle">DALL-E</option>
        <option value="stable_diffusion">Stable Diffusion</option>
        <option value="general">General</option>
      </select>
      <label class="checkbox">
        <input type="checkbox" v-model="filterUnused" @change="loadPrompts">
        Solo no usados
      </label>
    </div>

    <!-- Prompts Grid -->
    <div v-if="loading" class="loading">Cargando prompts...</div>
    
    <div v-else-if="prompts.length === 0" class="empty">
      <p>No hay prompts todavía.</p>
      <p class="hint">Se generan automáticamente cada día a las 5 AM</p>
    </div>

    <div v-else class="prompts-grid">
      <div 
        v-for="prompt in prompts" 
        :key="prompt.id" 
        class="prompt-card"
        :class="[prompt.rating, { used: prompt.used }]"
      >
        <div class="card-header">
          <span class="rating-badge" :class="prompt.rating">
            {{ prompt.rating === 'high' ? '🔴' : prompt.rating === 'medium' ? '🟡' : '🟢' }}
            {{ prompt.quality_score }}/{{ prompt.usefulness_score }}
          </span>
          <span class="category">{{ prompt.category || 'general' }}</span>
        </div>

        <h3>{{ prompt.title || 'Prompt sin título' }}</h3>
        
        <p class="prompt-text">{{ prompt.prompt_text }}</p>

        <div class="scores">
          <span title="Calidad">📷 {{ prompt.quality_score }}</span>
          <span title="Utilidad">📈 {{ prompt.usefulness_score }}</span>
          <span v-if="prompt.used" class="used-badge">✅ Usado</span>
        </div>

        <div class="card-footer">
          <span class="source">{{ prompt.source }}</span>
          <div class="actions">
            <button @click="copyPrompt(prompt)" class="btn-action" title="Copiar">📋</button>
            <button @click="markUsed(prompt)" v-if="!prompt.used" class="btn-action" title="Marcar usado">✅</button>
            <button @click="rateUp(prompt)" class="btn-action" title="Subir rating">⬆️</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Toast -->
    <div v-if="toast" class="toast">{{ toast }}</div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API = ''
const prompts = ref([])
const loading = ref(false)
const collecting = ref(false)
const toast = ref('')

const filterRating = ref('')
const filterCategory = ref('')
const filterUnused = ref(false)

const counts = computed(() => {
  const c = { high: 0, medium: 0, low: 0, total: prompts.value.length }
  prompts.value.forEach(p => {
    if (p.rating === 'high') c.high++
    else if (p.rating === 'medium') c.medium++
    else if (p.rating === 'low') c.low++
  })
  return c
})

const loadPrompts = async () => {
  loading.value = true
  try {
    const params = new URLSearchParams()
    if (filterRating.value) params.append('rating', filterRating.value)
    if (filterCategory.value) params.append('category', filterCategory.value)
    if (filterUnused.value) params.append('used', 'false')
    params.append('limit', '100')
    
    const res = await axios.get(`${API}/api/prompts?${params}`)
    prompts.value = res.data.prompts || []
  } catch (e) {
    console.error('Error:', e)
    showToast('Error cargando prompts')
  }
  loading.value = false
}

const collectNew = async () => {
  collecting.value = true
  try {
    await axios.post(`${API}/api/prompts/collect`)
    showToast('✅ Recolección completada')
    await loadPrompts()
  } catch (e) {
    showToast('Error: ' + e.message)
  }
  collecting.value = false
}

const copyPrompt = async (prompt) => {
  try {
    await navigator.clipboard.writeText(prompt.prompt_text)
    showToast('📋 Copiado!')
  } catch {
    showToast('Error al copiar')
  }
}

const markUsed = async (prompt) => {
  try {
    await axios.post(`${API}/api/prompts/${prompt.id}/use`)
    prompt.used = true
    showToast('✅ Marcado como usado')
  } catch (e) {
    showToast('Error: ' + e.message)
  }
}

const rateUp = async (prompt) => {
  try {
    const newQuality = Math.min(10, prompt.quality_score + 1)
    await axios.post(`${API}/api/prompts/rate/${prompt.id}`, { quality: newQuality })
    prompt.quality_score = newQuality
    showToast('⬆️ Rating subido')
  } catch (e) {
    showToast('Error: ' + e.message)
  }
}

const showToast = (msg) => {
  toast.value = msg
  setTimeout(() => toast.value = '', 3000)
}

onMounted(loadPrompts)
</script>

<style scoped>
.prompts-page {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header h1 { font-size: 1.8rem; color: #2c3e50; }

.header-actions { display: flex; gap: 10px; }

.btn-collect {
  background: #8b5cf6;
  color: white;
  border: none;
  padding: 10px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.btn-collect:disabled { opacity: 0.7; }

.btn-refresh {
  background: #3498db;
  color: white;
  border: none;
  width: 40px;
  height: 40px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 18px;
}

.stats {
  display: flex;
  gap: 15px;
  margin-bottom: 20px;
}

.stat {
  flex: 1;
  padding: 15px;
  border-radius: 12px;
  text-align: center;
  cursor: pointer;
  transition: transform 0.2s;
}

.stat:hover { transform: scale(1.02); }

.stat.high { background: #7f1d1d; color: white; }
.stat.medium { background: #78350f; color: white; }
.stat.low { background: #14532d; color: white; }
.stat.total { background: #312e81; color: white; }

.stat .number { display: block; font-size: 2rem; font-weight: bold; }
.stat .label { font-size: 0.85rem; }

.filters {
  display: flex;
  gap: 15px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.select {
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
}

.checkbox {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #666;
}

.loading, .empty {
  text-align: center;
  padding: 60px;
  background: #f8f9fa;
  border-radius: 12px;
  color: #666;
}

.hint { font-size: 0.85rem; color: #999; margin-top: 10px; }

.prompts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.prompt-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  border-left: 4px solid #ddd;
}

.prompt-card.high { border-left-color: #dc2626; }
.prompt-card.medium { border-left-color: #d97706; }
.prompt-card.low { border-left-color: #16a34a; }
.prompt-card.used { opacity: 0.7; }

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.rating-badge { padding: 4px 8px; border-radius: 4px; font-size: 0.8rem; }
.rating-badge.high { background: #fee2e2; color: #dc2626; }
.rating-badge.medium { background: #fef3c7; color: #d97706; }
.rating-badge.low { background: #dcfce7; color: #16a34a; }

.category {
  font-size: 0.75rem;
  color: #666;
  text-transform: uppercase;
}

.prompt-card h3 {
  margin: 0 0 10px 0;
  font-size: 1rem;
  color: #2c3e50;
}

.prompt-text {
  font-size: 0.9rem;
  color: #444;
  line-height: 1.5;
  margin: 10px 0;
  max-height: 120px;
  overflow: hidden;
  background: #f8f9fa;
  padding: 10px;
  border-radius: 8px;
}

.scores {
  display: flex;
  gap: 15px;
  margin: 10px 0;
  font-size: 0.85rem;
  color: #666;
}

.used-badge { color: #16a34a; font-weight: bold; }

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 10px;
  border-top: 1px solid #eee;
}

.source { font-size: 0.8rem; color: #999; }

.actions { display: flex; gap: 8px; }

.btn-action {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 16px;
  padding: 4px 8px;
  border-radius: 4px;
  transition: background 0.2s;
}

.btn-action:hover { background: #f0f0f0; }

.toast {
  position: fixed;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  background: #333;
  color: white;
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 14px;
  z-index: 1000;
}
</style>
