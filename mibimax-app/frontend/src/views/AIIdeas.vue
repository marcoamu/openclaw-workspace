<template>
  <div class="ideas-center">
    <div class="ideas-header">
      <h1>💡 Centro de Ideas IA</h1>
      <div class="header-actions">
        <button @click="testMode = !testMode" :class="testMode ? 'btn-test-active' : 'btn-test'">
          {{ testMode ? '🧪 Modo Prueba' : '🔬 Probar Fuentes' }}
        </button>
        <button @click="showSources = !showSources" class="btn-sources">
          ⚙️ Fuentes
        </button>
        <button @click="generateIdeas" :disabled="generating" class="btn-generate">
          {{ generating ? '🔄 Generando...' : '🤖 Generar Ideas' }}
        </button>
      </div>
    </div>

    <!-- Test Mode -->
    <div v-if="testMode" class="test-panel">
      <h3>🧪 Probar Fuentes de Búsqueda</h3>
      <div class="test-controls">
        <select v-model="testSource">
          <option v-for="s in sources" :key="s.id" :value="s.id" :disabled="!s.activo">
            {{ s.nombre }} {{ !s.activo ? '(inactivo)' : '' }}
          </option>
        </select>
        <input v-model="testQuery" placeholder="Query de búsqueda..." />
        <button @click="runTest" :disabled="testing" class="btn-run">
          {{ testing ? '⏳...' : '▶️ Ejecutar' }}
        </button>
      </div>
      <div v-if="testResults.length" class="test-results">
        <h4>Resultados de: {{ testSourceName }}</h4>
        <div v-for="(r, i) in testResults" :key="i" class="test-result">
          <span class="result-type">{{ r.type }}</span>
          <span class="result-title">{{ r.title }}</span>
        </div>
      </div>
    </div>

    <!-- Sources Panel -->
    <div v-if="showSources" class="sources-panel">
      <div class="sources-header">
        <h3>⚙️ Fuentes de Ideas</h3>
        <button @click="addSource" class="btn-add-source">➕ Añadir</button>
      </div>
      <div class="sources-list">
        <div v-for="s in sources" :key="s.id" class="source-item" :class="{ inactive: !s.activo }">
          <div class="source-info">
            <span class="source-name">{{ s.nombre }}</span>
            <span class="source-type">{{ s.tipo }}</span>
          </div>
          <div class="source-actions">
            <button @click="toggleSource(s)" :title="s.activo ? 'Desactivar' : 'Activar'">
              {{ s.activo ? '✅' : '❌' }}
            </button>
            <button @click="editSource(s)" title="Editar">✏️</button>
            <button @click="deleteSource(s.id)" title="Eliminar">🗑️</button>
          </div>
        </div>
      </div>
    </div>

    <div class="stats-bar">
      <div class="stat">
        <span class="stat-value">{{ stats.total }}</span>
        <span class="stat-label">Total</span>
      </div>
      <div class="stat" v-for="cat in categories" :key="cat.value">
        <span class="stat-value">{{ stats.by_category[cat.value] || 0 }}</span>
        <span class="stat-label">{{ cat.label }}</span>
      </div>
    </div>

    <div class="filters">
      <select v-model="filterCategory" @change="loadIdeas">
        <option value="">Todas</option>
        <option v-for="cat in categories" :key="cat.value" :value="cat.value">{{ cat.label }}</option>
      </select>
      <select v-model="sortBy" @change="loadIdeas">
        <option value="newest">Recientes</option>
        <option value="oldest">Antiguos</option>
        <option value="rating">Rating</option>
      </select>
      <input v-model="searchQuery" placeholder="🔍 Buscar..." @input="filterIdeas" />
    </div>

    <div class="ideas-grid">
      <div v-for="idea in filteredIdeas" :key="idea.id" class="idea-card">
        <div class="idea-header">
          <span class="category-badge" :style="{ background: getCategoryColor(idea.categoria) }">{{ idea.categoria }}</span>
          <span class="fecha">{{ formatDate(idea.fecha) }}</span>
          <span v-if="idea.fuente" class="fuente">🤖 {{ idea.fuente }}</span>
        </div>
        <h3>{{ idea.titulo }}</h3>
        <p>{{ idea.descripcion }}</p>
        <div class="tags">
          <span v-for="tag in (idea.tags || [])" :key="tag" class="tag">{{ tag }}</span>
        </div>
        <div class="idea-actions">
          <div class="rating">
            <button @click="rateIdea(idea, -1)">⬇️</button>
            <span>{{ idea.rating || 0 }}</span>
            <button @click="rateIdea(idea, 1)">⬆️</button>
          </div>
          <button @click="editIdea(idea)" class="btn-edit">✏️</button>
          <button @click="deleteIdea(idea.id)" class="btn-delete">🗑️</button>
        </div>
      </div>
    </div>

    <!-- Source Modal -->
    <div v-if="showSourceModal" class="modal-overlay" @click="showSourceModal = false">
      <div class="modal" @click.stop>
        <h2>{{ editingSource ? 'Editar Fuente' : 'Nueva Fuente' }}</h2>
        <label>Nombre</label>
        <input v-model="sourceForm.nombre" placeholder="Nombre de la fuente" />
        <label>Tipo</label>
        <select v-model="sourceForm.tipo">
          <option value="research">Research API</option>
          <option value="scraper">Web Scraper</option>
          <option value="youtube">YouTube</option>
          <option value="academic">Academic</option>
          <option value="manual">Manual</option>
        </select>
        <label>Endpoint/Config</label>
        <input v-model="sourceForm.endpoint" placeholder="Endpoint o configuración" />
        <label>Prioridad</label>
        <input v-model.number="sourceForm.prioridad" type="number" />
        <div class="modal-actions">
          <button @click="saveSource" class="btn-save">💾 Guardar</button>
          <button @click="showSourceModal = false" class="btn-cancel">❌</button>
        </div>
      </div>
    </div>

    <!-- Idea Modal -->
    <div v-if="showModal" class="modal-overlay" @click="showModal = false">
      <div class="modal" @click.stop>
        <h2>{{ editingIdea ? 'Editar Idea' : 'Nueva Idea' }}</h2>
        <label>Título</label>
        <input v-model="form.titulo" />
        <label>Descripción</label>
        <textarea v-model="form.descripcion" rows="3"></textarea>
        <label>Categoría</label>
        <select v-model="form.categoria">
          <option v-for="cat in categories" :key="cat.value" :value="cat.value">{{ cat.label }}</option>
        </select>
        <label>Tags</label>
        <input v-model="form.tagsInput" placeholder="tag1, tag2, tag3" />
        <div class="modal-actions">
          <button @click="saveIdea" class="btn-save">💾</button>
          <button @click="showModal = false" class="btn-cancel">❌</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const ideas = ref([]), categories = ref([]), sources = ref([])
const stats = ref({ total: 0, by_category: {} })
const generating = ref(false)
const testMode = ref(false), showSources = ref(false)
const testSource = ref(1), testQuery = ref('AI trends 2026'), testResults = ref([]), testing = ref(false)
const filterCategory = ref(''), sortBy = ref('newest'), searchQuery = ref('')
const showModal = ref(false), showSourceModal = ref(false)
const editingIdea = ref(null), editingSource = ref(null)
const form = ref({ titulo: '', descripcion: '', categoria: 'proyecto', tagsInput: '' })
const sourceForm = ref({ nombre: '', tipo: 'research', endpoint: '', prioridad: 0 })

const testSourceName = computed(() => {
  const s = sources.value.find(x => x.id === testSource.value)
  return s?.nombre || ''
})

const filteredIdeas = computed(() => {
  let r = ideas.value
  if (filterCategory.value) r = r.filter(i => i.categoria === filterCategory.value)
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase()
    r = r.filter(i => i.titulo?.toLowerCase().includes(q) || i.descripcion?.toLowerCase().includes(q))
  }
  return r
})

const loadIdeas = async () => {
  ideas.value = await (await fetch(`/api/ideas?categoria=${filterCategory.value}&sort=${sortBy.value}`)).json()
}
const loadCategories = async () => { categories.value = await (await fetch('/api/ideas/categories')).json() }
const loadSources = async () => { sources.value = await (await fetch('/api/ideas/sources')).json() }
const loadStats = async () => { stats.value = await (await fetch('/api/ideas/stats')).json() }

const generateIdeas = async () => {
  generating.value = true
  try {
    const res = await fetch('/api/ideas/generate', { method: 'POST', headers: {'Content-Type': 'application/json'}, 
      body: JSON.stringify({ cantidad: 5, categoria: filterCategory.value || 'proyecto' })})
    const result = await res.json()
    loadIdeas(); loadStats()
  } finally { generating.value = false }
}

const runTest = async () => {
  testing.value = true
  try {
    const res = await fetch('/api/ideas/test-source', { method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ source_id: testSource.value, query: testQuery.value })})
    const data = await res.json()
    testResults.value = data.results || []
  } catch(e) { testResults.value = [{type: 'error', title: e.message}] }
  testing.value = false
}

const addSource = () => { editingSource.value = null; sourceForm.value = { nombre: '', tipo: 'research', endpoint: '', prioridad: 5 }; showSourceModal.value = true }
const editSource = (s) => { editingSource.value = s; sourceForm.value = {...s}; showSourceModal.value = true }
const saveSource = async () => {
  const url = editingSource.value ? `/api/ideas/sources/${editingSource.value.id}` : '/api/ideas/sources'
  await fetch(url, { method: editingSource.value ? 'PUT' : 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(sourceForm.value) })
  showSourceModal.value = false; loadSources()
}
const deleteSource = async (id) => { await fetch(`/api/ideas/sources/${id}`, { method: 'DELETE' }); loadSources() }
const toggleSource = async (s) => {
  await fetch(`/api/ideas/sources/${s.id}`, { method: 'PUT', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({ activo: !s.activo }) })
  loadSources()
}

const rateIdea = async (idea, delta) => {
  idea.rating = (idea.rating || 0) + delta
  await fetch(`/api/ideas/${idea.id}`, { method: 'PUT', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({ rating: idea.rating })})
}
const editIdea = (idea) => { editingIdea.value = idea; form.value = { titulo: idea.titulo, descripcion: idea.descripcion, categoria: idea.categoria, tagsInput: (idea.tags||[]).join(', ') }; showModal.value = true }
const saveIdea = async () => {
  const data = { titulo: form.value.titulo, descripcion: form.value.descripcion, categoria: form.value.categoria, tags: form.value.tagsInput.split(',').map(t=>t.trim()).filter(t=>t) }
  const url = editingIdea.value ? `/api/ideas/${editingIdea.value.id}` : '/api/ideas'
  await fetch(url, { method: editingIdea.value ? 'PUT' : 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data) })
  showModal.value = false; editingIdea.value = null; loadIdeas(); loadStats()
    if(result.skipped) dupInfo = ` (${result.skipped} duplicados omitidos)`
}
const deleteIdea = async (id) => { await fetch(`/api/ideas/${id}`, { method: 'DELETE' }); loadIdeas(); loadStats()
    if(result.skipped) dupInfo = ` (${result.skipped} duplicados omitidos)` }
const getCategoryColor = (cat) => categories.value.find(x => x.value === cat)?.color || '#6b7280'
const formatDate = (d) => d ? new Date(d).toLocaleDateString('es') : ''

onMounted(() => { loadIdeas(); loadCategories(); loadSources(); loadStats() })
</script>

<style scoped>
.ideas-center { padding: 20px; max-width: 1400px; margin: 0 auto; }
.ideas-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 10px; }
.ideas-header h1 { font-size: 28px; }
.header-actions { display: flex; gap: 10px; flex-wrap: wrap; }
.btn-generate { background: linear-gradient(135deg, #8b5cf6, #ec4899); border: none; padding: 12px 20px; border-radius: 8px; color: white; font-weight: bold; cursor: pointer; }
.btn-generate:disabled { opacity: 0.6; }
.btn-test, .btn-test-active { border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; }
.btn-test { background: #333; color: white; }
.btn-test-active { background: #f59e0b; color: black; }
.btn-sources { background: #4ecdc4; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; }

.test-panel, .sources-panel { background: #1a1a2e; padding: 20px; border-radius: 12px; margin-bottom: 20px; }
.test-controls { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 15px; }
.test-controls select, .test-controls input { background: #0f0f23; border: 1px solid #333; border-radius: 8px; padding: 10px; color: white; flex: 1; }
.btn-run { background: #f59e0b; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; }
.test-results { background: #0f0f23; padding: 15px; border-radius: 8px; }
.test-result { padding: 8px; border-bottom: 1px solid #333; display: flex; gap: 10px; }
.result-type { color: #4ecdc4; font-size: 12px; }
.result-title { color: #aaa; }

.sources-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
.btn-add-source { background: #4ecdc4; border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer; }
.source-item { display: flex; justify-content: space-between; align-items: center; padding: 12px; background: #0f0f23; border-radius: 8px; margin-bottom: 8px; }
.source-item.inactive { opacity: 0.5; }
.source-info { display: flex; gap: 15px; }
.source-name { font-weight: bold; }
.source-type { color: #888; font-size: 12px; }
.source-actions button { background: none; border: none; cursor: pointer; font-size: 16px; }

.stats-bar { display: flex; gap: 15px; margin-bottom: 20px; flex-wrap: wrap; }
.stat { background: #1a1a2e; padding: 12px 20px; border-radius: 10px; text-align: center; }
.stat-value { display: block; font-size: 20px; font-weight: bold; color: #4ecdc4; }
.stat-label { font-size: 11px; color: #888; }

.filters { display: flex; gap: 10px; margin-bottom: 20px; flex-wrap: wrap; }
.filters select, .filters input { background: #1a1a2e; border: 1px solid #333; border-radius: 8px; padding: 10px; color: white; }
.filters input { flex: 1; min-width: 150px; }

.ideas-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 15px; }
.idea-card { background: #1a1a2e; padding: 18px; border-radius: 12px; }
.idea-header { display: flex; gap: 10px; align-items: center; margin-bottom: 10px; flex-wrap: wrap; font-size: 12px; }
.category-badge { padding: 3px 10px; border-radius: 15px; color: white; text-transform: capitalize; }
.fecha { color: #666; }
.fuente { color: #4ecdc4; }
.idea-card h3 { margin: 8px 0; font-size: 17px; }
.idea-card p { color: #999; font-size: 13px; line-height: 1.4; }
.tags { display: flex; gap: 6px; flex-wrap: wrap; margin: 10px 0; }
.tag { background: #0f0f23; padding: 3px 8px; border-radius: 4px; font-size: 11px; color: #4ecdc4; }
.idea-actions { display: flex; gap: 10px; align-items: center; }
.rating { display: flex; align-items: center; gap: 5px; background: #0f0f23; padding: 5px 10px; border-radius: 6px; }
.rating button { background: none; border: none; cursor: pointer; }
.btn-edit, .btn-delete { background: #333; border: none; padding: 6px 10px; border-radius: 6px; cursor: pointer; }

.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.85); display: flex; align-items: center; justify-content: center; z-index: 1000; }
.modal { background: #1a1a2e; padding: 25px; border-radius: 16px; width: 90%; max-width: 450px; }
.modal h2 { margin-bottom: 15px; }
.modal label { display: block; margin: 12px 0 5px; color: #4ecdc4; font-size: 13px; }
.modal input, .modal textarea, .modal select { width: 100%; background: #0f0f23; border: 1px solid #333; border-radius: 8px; padding: 10px; color: white; }
.modal-actions { display: flex; gap: 10px; margin-top: 20px; }
.btn-save { background: #4ecdc4; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-weight: bold; }
.btn-cancel { background: #333; border: none; padding: 10px 20px; border-radius: 8px; color: white; cursor: pointer; }
</style>
