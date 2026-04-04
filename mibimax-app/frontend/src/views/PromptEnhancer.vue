<template>
  <div class="prompt-enhancer">
    <h1>🎨 Mejorador de Prompts</h1>
    
    <div class="enhance-form">
      <div class="input-section">
        <label>💡 Idea inicial</label>
        <textarea v-model="idea" placeholder="Ej: Un dragón volando" rows="3"></textarea>
        
        <label>Modelo</label>
        <select v-model="modelo">
          <option v-for="m in modelos" :key="m.id" :value="m.id">{{ m.nombre }}</option>
        </select>
        
        <label>🎯 Estilo</label>
        <select v-model="estilo">
          <option value="cinematic">Cinematic</option>
          <option value="photorealistic">Photorealistic</option>
          <option value="fantasy">Fantasy</option>
          <option value="anime">Anime</option>
          <option value="digital-art">Digital Art</option>
          <option value="concept-art">Concept Art</option>
        </select>
        
        <button @click="enhancePrompt" :disabled="loading" class="btn-enhance">
          {{ loading ? 'Mejorando...' : '✨ Mejorar' }}
        </button>
        <button @click="savePrompt" :disabled="!result || saving" class="btn-save">
          {{ saving ? 'Guardando...' : '💾 Guardar' }}
        </button>
      </div>
      
      <div class="result-section">
        <label>✨ Prompt mejorado</label>
        <textarea v-model="result" rows="10" class="enhanced-prompt"></textarea>
        <button @click="copyResult" class="btn-copy">📋 Copiar</button>
        <button @click="savePrompt" :disabled="!result || saving" class="btn-save">💾 Guardar</button>
      </div>
    </div>

    <div class="quick-prompts">
      <h3>⚡ Quick Enhance</h3>
      <div class="quick-buttons">
        <button @click="quickEnhance('cinematic')">🎬 Cinematic</button>
        <button @click="quickEnhance('photorealistic')">📸 Photo</button>
        <button @click="quickEnhance('fantasy')">🐉 Fantasy</button>
        <button @click="quickEnhance('anime')">🎌 Anime</button>
        <button @click="quickEnhance('digital-art')">🎨 Digital</button>
      </div>
    </div>

    <div class="prompts-list">
      <div class="prompts-header">
        <h2>📋 Prompts ({{ total }})</h2>
        <select v-model="sortBy" @change="loadPrompts">
          <option value="newest">Recientes</option>
          <option value="oldest">Antiguos</option>
          <option value="rating">Rating</option>
        </select>
      </div>
      
      <div v-for="p in paginatedPrompts" :key="p.id" class="prompt-card">
        <div class="prompt-header">
          <span class="model-badge" :style="{ background: getModelColor(p.modelo) }">{{ p.modelo }}</span>
          <span class="status-badge" :class="p.status">{{ getStatusIcon(p.status) }} {{ p.status }}</span>
          <span>{{ formatDate(p.created_at) }}</span>
          <button v-if="!p.editing" @click="toggleEdit(p)" class="btn-edit">✏️</button>
          <button @click="deletePrompt(p.id)" class="btn-delete">🗑️</button>
        </div>
        
        <div class="prompt-content">
          <div class="prompt-idea"><strong>💡:</strong> {{ p.idea_inicial }}</div>
          <div class="prompt-result"><strong>✨:</strong> {{ p.prompt_mejorado }}</div>
          
          <div v-if="p.editing" class="edit-area">
            <textarea v-model="p.idea_inicial" rows="2"></textarea>
            <textarea v-model="p.prompt_mejorado" rows="4"></textarea>
            <div class="edit-actions">
              <button @click="regenerateForEdit(p)" class="btn-regen">🔄</button>
              <button @click="saveEdit(p)" class="btn-save">✅</button>
              <button @click="cancelEdit(p)" class="btn-cancel">❌</button>
            </div>
          </div>
        </div>
        
        <div class="prompt-actions">
          <button @click="copyPromptItem(p.prompt_mejorado)" class="btn-use">📋 Copiar</button>
          <div class="rating">
            <input type="number" v-model="p.rating" min="0" max="10" @change="updateRating(p)" class="rating-input" />
          </div>
        </div>
      </div>

      <div class="pagination">
        <button @click="prevPage" :disabled="page === 1">◀</button>
        <span>{{ page }} / {{ totalPages }}</span>
        <button @click="nextPage" :disabled="page >= totalPages">▶</button>
      </div>
    </div>

    <div v-if="copyFeedback" class="copy-toast">✅ Copiado al portapapeles!</div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const idea = ref('')
const modelo = ref('zimage')
const estilo = ref('cinematic')
const loading = ref(false)
const saving = ref(false)
const result = ref('')
const prompts = ref([])
const modelos = ref([])
const page = ref(1)
const perPage = ref(10)
const total = ref(0)
const sortBy = ref('newest')
const copyFeedback = ref(false)

const estilos = {
  cinematic: 'cinematic lighting, dramatic shadows, volumetric fog, bokeh, shallow depth of field, 8k, photorealistic, wide angle, epic composition',
  photorealistic: 'professional photography, hyper-detailed, 8k resolution, sharp focus, realistic textures, natural lighting, documentary style',
  fantasy: 'fantasy art, epic composition, mystical atmosphere, magical lighting, detailed creatures, masterpiece, dark fantasy aesthetic',
  anime: 'anime style, vibrant colors, clean lines, detailed background, anime illustration',
  'digital-art': 'digital painting, concept art, detailed illustration, artstation style, masterpiece',
  'concept-art': 'concept art, pre-visualization, production design, detailed, cinematic, film concept'
}

const paginatedPrompts = computed(() => prompts.value)
const totalPages = computed(() => Math.ceil(total.value / perPage.value))

const loadPrompts = async () => {
  const res = await fetch('/api/prompts-with-status')
  let data = await res.json()
  if (data.prompts) data = data.prompts
  if (sortBy.value === 'newest') data.sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
  else if (sortBy.value === 'oldest') data.sort((a, b) => new Date(a.created_at) - new Date(b.created_at))
  else data.sort((a, b) => (b.rating || 0) - (a.rating || 0))
  total.value = data.length
  prompts.value = data.slice((page.value - 1) * perPage.value, page.value * perPage.value).map(p => ({ ...p, editing: false }))
}

const nextPage = () => { if (page.value < totalPages.value) { page.value++; loadPrompts() }}
const prevPage = () => { if (page.value > 1) { page.value--; loadPrompts() }}

const enhancePrompt = async () => {
  if (!idea.value) return
  loading.value = true
  try {
    const res = await fetch('/api/prompts/enhance-smart', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ idea: idea.value, model: modelo.value, estilo: estilo.value }) })
    const data = await res.json()
    result.value = data.prompt
    await fetch('/api/prompts', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ idea_inicial: idea.value, prompt_mejorado: data.prompt, model: modelo.value, pautas: estilos[estilo.value] }) })
    page.value = 1
    loadPrompts()
  } catch (e) { result.value = idea.value + ", " + estilos[estilo.value] }
  loading.value = false
}

const quickEnhance = (s) => { if (!idea.value) return; result.value = idea.value + ", " + estilos[s] }

const savePrompt = async () => {
  if (!result.value) return
  saving.value = true
  try {
    await fetch('/api/prompts', { 
      method: 'POST', 
      headers: { 'Content-Type': 'application/json' }, 
      body: JSON.stringify({ 
        idea_inicial: idea.value, 
        prompt_mejorado: result.value, 
        modelo: modelo.value 
      }) 
    })
    showCopyFeedback('✅ Guardado!')
    page.value = 1
    loadPrompts()
  } catch (e) { 
    showCopyFeedback('❌ Error') 
  }
  saving.value = false
}

const loadModels = async () => { const res = await fetch('/api/models/all'); modelos.value = await res.json() }

const regenerateForEdit = async (p) => {
  try {
    const res = await fetch('/api/prompts/enhance-smart', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ idea: p.idea_inicial, modelo: p.modelo }) })
    const data = await res.json()
    p.prompt_mejorado = data.prompt
  } catch (e) { p.prompt_mejorado += ", highly detailed" }
}

const toggleEdit = (p) => { p.editing = !p.editing; p.original_idea = p.idea_inicial; p.original_prompt = p.prompt_mejorado }
const saveEdit = async (p) => { await fetch(`/api/prompts/${p.id}`, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ idea_inicial: p.idea_inicial, prompt_mejorado: p.prompt_mejorado, modelo: p.modelo }) }); p.editing = false; loadPrompts() }
const cancelEdit = (p) => { p.idea_inicial = p.original_idea; p.prompt_mejorado = p.original_prompt; p.editing = false }
const deletePrompt = async (id) => { await fetch(`/api/prompts/${id}`, { method: 'DELETE' }); loadPrompts() }
const updateRating = async (p) => { await fetch(`/api/prompts/${p.id}`, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ rating: p.rating }) }) }

const copyResult = () => { 
  if (!result.value) return
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(result.value).then(() => showCopyFeedback()).catch(() => fallbackCopy(result.value))
  } else {
    fallbackCopy(result.value)
  }
}

const fallbackCopy = (text) => {
  const textarea = document.createElement('textarea')
  textarea.value = text
  textarea.style.cssText = 'position:fixed;opacity:0'
  document.body.appendChild(textarea)
  textarea.select()
  try { document.execCommand('copy'); showCopyFeedback('📋 Copiado!') } catch { showCopyFeedback('❌ Error') }
  document.body.removeChild(textarea)
}

const copyPromptItem = (text) => { 
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(() => showCopyFeedback()).catch(() => fallbackCopy(text))
  } else {
    fallbackCopy(text)
  }
}

const showCopyFeedback = () => {
  copyFeedback.value = true
  setTimeout(() => copyFeedback.value = false, 2000)
}

const getStatusIcon = (s) => ({ pending: "🟡", processing: "🔵", completed: "✅" }[s] || "🟡")
const getModelColor = (m) => ({ zimage: '#8b5cf6', sd: '#3b82f6', dalle: '#10b981', midjourney: '#f59e0b' }[m] || '#6b7280')
const formatDate = (d) => d ? new Date(d).toLocaleDateString('es') : ''

onMounted(() => { loadPrompts(); loadModels() })
</script>

<style scoped>
.prompt-enhancer { padding: 20px; max-width: 1400px; margin: 0 auto; }
.prompt-enhancer h1 { font-size: 28px; margin-bottom: 20px; }
.prompt-enhancer h2, .prompt-enhancer h3 { font-size: 20px; margin: 30px 0 15px; }
.enhance-form { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; background: #1a1a2e; padding: 20px; border-radius: 12px; }
.input-section, .result-section { display: flex; flex-direction: column; gap: 10px; }
.input-section label, .result-section label { font-weight: bold; color: #4ecdc4; }
textarea, select { background: #0f0f23; border: 1px solid #333; border-radius: 8px; padding: 12px; color: white; font-size: 14px; }
.enhanced-prompt { font-family: monospace; color: #4ecdc4; resize: vertical; }
.btn-save { background: #10b981; margin-left: 10px; }
.btn-enhance { background: linear-gradient(135deg, #8b5cf6, #ec4899); border: none; padding: 14px; border-radius: 8px; color: white; font-weight: bold; cursor: pointer; }
.btn-enhance:disabled { opacity: 0.6; }
.btn-copy, .btn-use { background: #4ecdc4; border: none; padding: 10px 16px; border-radius: 8px; cursor: pointer; color: #0f0f23; font-weight: bold; }
.quick-prompts { margin-top: 20px; background: #1a1a2e; padding: 15px; border-radius: 12px; }
.quick-buttons { display: flex; gap: 10px; flex-wrap: wrap; }
.quick-buttons button { background: #333; border: none; padding: 10px 20px; border-radius: 8px; color: white; cursor: pointer; }
.quick-buttons button:hover { background: #4ecdc4; }
.prompts-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
.prompts-header select { background: #1a1a2e; border: 1px solid #333; border-radius: 8px; padding: 8px; color: white; }
.prompt-card { background: #1a1a2e; padding: 20px; border-radius: 12px; margin-bottom: 15px; }
.prompt-header { display: flex; gap: 15px; align-items: center; margin-bottom: 15px; flex-wrap: wrap; }
.model-badge { padding: 4px 12px; border-radius: 20px; font-size: 12px; color: white; }
.status-badge { padding: 4px 12px; border-radius: 20px; font-size: 11px; font-weight: bold; text-transform: uppercase; }
.status-badge.pending { background: #f59e0b; color: white; }
.status-badge.processing { background: #3b82f6; color: white; }
.status-badge.completed { background: #10b981; color: white; }
.btn-edit, .btn-delete { background: #333; border: none; padding: 6px 10px; border-radius: 6px; cursor: pointer; }
.prompt-content { margin-bottom: 15px; }
.prompt-idea, .prompt-result { padding: 10px; background: #0f0f23; border-radius: 8px; margin-bottom: 8px; font-size: 13px; }
.prompt-idea strong, .prompt-result strong { color: #f39c12; }
.prompt-result { color: #4ecdc4; font-family: monospace; word-break: break-all; }
.edit-area { margin-top: 10px; }
.edit-area textarea { width: 100%; margin-bottom: 10px; }
.edit-actions { display: flex; gap: 10px; }
.btn-regen { background: #3498db; border: none; padding: 8px 12px; border-radius: 8px; cursor: pointer; }
.btn-save { background: #27ae60; border: none; padding: 8px 12px; border-radius: 8px; cursor: pointer; }
.btn-cancel { background: #e74c3c; border: none; padding: 8px 12px; border-radius: 8px; cursor: pointer; }
.prompt-actions { display: flex; gap: 10px; align-items: center; }
.rating { margin-left: auto; }
.rating-input { width: 50px; padding: 5px; background: #0f0f23; border: 1px solid #333; border-radius: 8px; color: white; }
.pagination { display: flex; justify-content: center; gap: 20px; margin-top: 30px; }
.pagination button { background: #4ecdc4; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; }
.pagination button:disabled { opacity: 0.5; }
.copy-toast { position: fixed; bottom: 20px; right: 20px; background: #27ae60; color: white; padding: 15px 25px; border-radius: 8px; font-weight: bold; z-index: 1000; animation: fadeIn 0.3s; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
</style>
