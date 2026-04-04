<template>
  <div class="models-page">
    <h1>🤖 Gestión de Modelos</h1>
    
    <div class="actions">
      <button @click="showAdd = true" class="btn-add">➕ Añadir Modelo</button>
    </div>
    
    <div class="models-grid">
      <div v-for="model in models" :key="model.id" class="model-card">
        <div class="model-header">
          <h3>{{ model.nombre }}</h3>
          <span class="model-id">{{ model.id }}</span>
        </div>
        
        <div class="model-body">
          <div class="field">
            <label>Descripción:</label>
            <p>{{ model.descripcion || 'Sin descripción' }}</p>
          </div>
          
          <div class="field">
            <label>Prompt del Sistema:</label>
            <p class="prompt-text">{{ model.prompt || 'Sin prompt definido (usará prompt genérico)' }}</p>
          </div>
          
          <div class="field">
            <label>Parámetros:</label>
            <code>{{ model.parametros || 'Sin parámetros' }}</code>
          </div>
          
          <div class="field">
            <label>Plantilla:</label>
            <code class="template">{{ model.plantilla || 'Sin plantilla' }}</code>
          </div>
          
          <div class="field">
            <label>Ejemplos:</label>
            <p class="examples">{{ model.ejemplos || 'Sin ejemplos' }}</p>
          </div>
        </div>
        
        <div class="model-actions">
          <button @click="editModel(model)" class="btn-edit">✏️ Editar</button>
          <button @click="deleteModel(model.id)" class="btn-delete">🗑️ Eliminar</button>
        </div>
      </div>
    </div>
    
    <!-- Add/Edit Modal -->
    <div v-if="showAdd || editingModel" class="modal">
      <div class="modal-content">
        <h2>{{ editingModel ? 'Editar Modelo' : 'Añadir Modelo' }}</h2>
        
        <div class="form-group">
          <label>ID (único):</label>
          <input v-model="form.id" :disabled="editingModel" placeholder="zimage, flux, dalle..." />
        </div>
        
        <div class="form-group">
          <label>Nombre:</label>
          <input v-model="form.nombre" placeholder="ZImage, Flux..." />
        </div>
        
        <div class="form-group">
          <label>Descripción:</label>
          <textarea v-model="form.descripcion" rows="2" placeholder="Descripción del modelo..."></textarea>
        </div>
        
        <div class="form-group">
          <label>Prompt del Sistema:</label>
          <textarea v-model="form.prompt" rows="3" placeholder="Eres un experto en [temática]. Mejora este prompt añadiendo..."></textarea>
          <small>Este prompt se usará para guiar la mejora de prompts en Prompt Studio</small>
        </div>
        
        <div class="form-group">
          <label>Parámetros (separados por coma):</label>
          <input v-model="form.parametros" placeholder="lighting, mood, style..." />
        </div>
        
        <div class="form-group">
          <label>Plantilla:</label>
          <textarea v-model="form.plantilla" rows="3" placeholder="{{idea}}, {{lighting}}, {{style}}..."></textarea>
        </div>
        
        <div class="form-group">
          <label>Ejemplos:</label>
          <textarea v-model="form.ejemplos" rows="2" placeholder="Ejemplo 1...\nEjemplo 2..."></textarea>
        </div>
        
        <div class="modal-actions">
          <button @click="saveModel" class="btn-save">💾 Guardar</button>
          <button @click="closeModal" class="btn-cancel">Cancelar</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const API = '/api'
const models = ref([])
const showAdd = ref(false)
const editingModel = ref(null)
const form = ref({
  id: '',
  nombre: '',
  descripcion: '',
  prompt: '',
  parametros: '',
  plantilla: '',
  ejemplos: ''
})

const loadModels = async () => {
  try {
    const res = await fetch(API + '/models/all')
    models.value = await res.json()
  } catch (e) {
    console.error(e)
  }
}

const editModel = (model) => {
  editingModel.value = model
  form.value = { ...model }
  showAdd.value = true
}

const deleteModel = async (id) => {
  if (!confirm('¿Eliminar este modelo?')) return
  try {
    await fetch(API + '/models/' + id, { method: 'DELETE' })
    loadModels()
  } catch (e) {
    alert('Error: ' + e.message)
  }
}

const saveModel = async () => {
  if (!form.value.id || !form.value.nombre) {
    alert('ID y Nombre son requeridos')
    return
  }
  
  try {
    if (editingModel.value) {
      await fetch(API + '/models/' + form.value.id, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form.value)
      })
    } else {
      await fetch(API + '/models', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form.value)
      })
    }
    closeModal()
    loadModels()
  } catch (e) {
    alert('Error: ' + e.message)
  }
}

const closeModal = () => {
  showAdd.value = false
  editingModel.value = null
  form.value = { id: '', nombre: '', descripcion: '', prompt: '', parametros: '', plantilla: '', ejemplos: '' }
}

onMounted(() => loadModels())
</script>

<style scoped>
.models-page { padding: 20px; max-width: 1200px; margin: 0 auto; }
h1 { font-size: 28px; margin-bottom: 20px; }
h2 { font-size: 20px; margin-bottom: 15px; }

.actions { margin-bottom: 20px; }
.btn-add { background: #4ecdc4; border: none; padding: 12px 24px; border-radius: 8px; color: #0f0f23; font-weight: bold; cursor: pointer; }

.models-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(400px, 1fr)); gap: 20px; }

.model-card { background: #1a1a2e; border-radius: 12px; overflow: hidden; }
.model-header { display: flex; justify-content: space-between; align-items: center; padding: 15px; background: #2d2d44; }
.model-header h3 { margin: 0; font-size: 18px; }
.model-id { font-size: 12px; color: #888; background: #1a1a2e; padding: 2px 8px; border-radius: 4px; }

.model-body { padding: 15px; }
.field { margin-bottom: 12px; }
.field label { display: block; font-size: 11px; color: #4ecdc4; text-transform: uppercase; margin-bottom: 4px; }
.field p { margin: 0; font-size: 13px; color: #ccc; }
.field .prompt-text { background: #2d2d44; padding: 8px; border-radius: 4px; font-style: italic; }
.field code { display: block; font-size: 11px; color: #888; background: #0f0f23; padding: 8px; border-radius: 4px; word-break: break-all; }
.field code.template { font-size: 10px; }
.field .examples { white-space: pre-wrap; font-size: 11px; }

.model-actions { display: flex; gap: 10px; padding: 15px; border-top: 1px solid #333; }
.model-actions button { flex: 1; padding: 8px; border: none; border-radius: 6px; cursor: pointer; font-size: 12px; }
.btn-edit { background: #4ecdc4; color: #0f0f23; }
.btn-delete { background: #ef4444; color: white; }

/* Modal */
.modal { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.8); display: flex; align-items: center; justify-content: center; z-index: 1000; }
.modal-content { background: #1a1a2e; padding: 25px; border-radius: 12px; width: 90%; max-width: 600px; max-height: 90vh; overflow-y: auto; }

.form-group { margin-bottom: 15px; }
.form-group label { display: block; font-size: 12px; color: #4ecdc4; margin-bottom: 5px; }
.form-group input, .form-group textarea { width: 100%; padding: 10px; background: #0f0f23; border: 1px solid #333; border-radius: 6px; color: white; font-size: 14px; }
.form-group input:disabled { opacity: 0.5; }
.form-group small { display: block; margin-top: 4px; font-size: 10px; color: #888; }

.modal-actions { display: flex; gap: 10px; margin-top: 20px; }
.modal-actions button { flex: 1; padding: 12px; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; }
.btn-save { background: #4ecdc4; color: #0f0f23; }
.btn-cancel { background: #333; color: white; }
</style>
