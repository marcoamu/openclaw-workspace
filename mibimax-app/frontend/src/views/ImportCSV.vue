<template>
  <div class="import-page">
    <h1>📥 Importar CSV del Banco</h1>
    
    <div class="card">
      <h2>📁 Subir Archivo</h2>
      <div class="upload-area" 
           @drop.prevent="handleDrop" 
           @dragover.prevent="dragOver = true"
           @dragleave="dragOver = false"
           :class="{ dragover: dragOver }">
        <input type="file" accept=".csv" @change="handleFile" ref="fileInput" />
        <p v-if="!file">Arrastra el CSV del banco aquí o <button @click="$refs.fileInput.click()">busca un archivo</button></p>
        <p v-else>{{ file.name }}</p>
      </div>
      
      <div v-if="preview.length" class="preview">
        <h3>👁️ Vista Previa ({{ preview.length }} registros)</h3>
        <table>
          <thead>
            <tr>
              <th>Fecha</th>
              <th>Descripción</th>
              <th>Importe</th>
              <th>Tipo</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(row, i) in preview.slice(0, 20)" :key="i">
              <td>{{ row.fecha }}</td>
              <td>{{ row.descripcion }}</td>
              <td :class="row.tipo">{{ row.monto >= 0 ? '+' : '' }}{{ row.monto.toFixed(2) }}€</td>
              <td><span :class="row.tipo">{{ row.tipo }}</span></td>
            </tr>
          </tbody>
        </table>
        <p v-if="preview.length > 20" class="more">... y {{ preview.length - 20 }} más</p>
      </div>
      
      <div class="stats" v-if="preview.length">
        <span class="stat">📊 {{ preview.length }} registros</span>
        <span class="stat ingresos">{{ preview.filter(r => r.tipo === 'ingreso').length }} ingresos</span>
        <span class="stat gastos">{{ preview.filter(r => r.tipo === 'egreso').length }} gastos</span>
      </div>
      
      <div class="actions">
        <button @click="importCSV" :disabled="!preview.length || importing" class="btn-primary">
          {{ importing ? '⏳ Importando...' : '✅ Importar ' + preview.length + ' registros' }}
        </button>
        <button @click="clearFile" v-if="file" class="btn-secondary">Limpiar</button>
      </div>
    </div>

    <div class="card" v-if="result">
      <h2>📊 Resultado</h2>
      <div :class="result.success ? 'success' : 'error'">
        <p v-if="result.success">✅ {{ result.count }} transacciones importadas</p>
        <p v-if="result.skipped > 0">⚠️ {{ result.skipped }} duplicados omitidos</p>
        <p v-else-if="result.error">❌ Error: {{ result.error }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const API = ''

const fileInput = ref(null)
const file = ref(null)
const dragOver = ref(false)
const preview = ref([])
const importing = ref(false)
const result = ref(null)

const handleFile = (e) => {
  const f = e.target.files[0]
  if (!f) return
  file.value = f
  parseCSV(f)
}

const handleDrop = (e) => {
  dragOver.value = false
  const f = e.dataTransfer.files[0]
  if (!f || !f.name.endsWith('.csv')) return
  file.value = f
  parseCSV(f)
}

// Parse European number format: 1.234,56 -> 1234.56
// Handles: -50,00 | (50,00) | 50,00 | -1.234,56 | 1.234,56
const parseEuropeanNumber = (str) => {
  if (!str) return 0
  let s = str.trim()
  
  // Detect if negative (either - sign or parentheses)
  const isNegative = s.startsWith('-') || s.startsWith('(')
  
  // Remove currency symbols, spaces, minus, and parentheses
  s = s.replace(/[€$\s\-()]/g, '')
  
  // Handle European format: dots as thousands, comma as decimal
  // If there's a comma followed by 1-2 digits at end, it's decimal
  const hasCommaDecimal = /,\d{1,2}$/.test(s)
  if (hasCommaDecimal) {
    // Remove dots (thousands separators) and replace comma with dot
    s = s.replace(/\./g, '').replace(',', '.')
  } else {
    // Just remove dots and treat any remaining comma as nothing
    s = s.replace(/,/g, '')
  }
  
  let num = parseFloat(s) || 0
  return Math.abs(num)
}

const parseCSV = (f) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    const text = e.target.result
    const lines = text.split('\n').filter(l => l.trim())
    
    if (lines.length < 2) return
    
    // Detect separator
    const sep = lines[0].includes(';') ? ';' : ','
    const header = lines[0].toLowerCase()
    
    // Detect column positions
    const cols = header.split(sep).map(c => c.trim().toLowerCase())
    
    // Find column indices - look for bank format specifically
    let dateIdx = cols.findIndex(c => c.includes('fecha') || c === 'date')
    let descIdx = cols.findIndex(c => c.includes('concept') || c.includes('descrip') || c.includes('memo') || c === 'descripcion')
    let amountIdx = cols.findIndex(c => c.includes('import') || c.includes('mount') || c.includes('amount') || c.includes('valor') || c.includes('sum'))
    
    // If header contains # or is simple bank format, use positions directly
    if (header.includes('#') || cols.length === 5) {
      // Format: # ; FECHA ; DESCRIPCION ; IMPORTE ; TIPO
      dateIdx = 1
      descIdx = 2
      amountIdx = 3
    } else {
      // Fallbacks
      if (dateIdx === -1) dateIdx = 0
      if (descIdx === -1) descIdx = 1
      if (amountIdx === -1) amountIdx = 2
    }
    
    preview.value = []
    
    for (let i = 1; i < lines.length; i++) {
      const line = lines[i].trim()
      if (!line) continue
      
      // Remove leading # if present
      let parts = line.startsWith('#') ? line.substring(1).split(sep) : line.split(sep)
      parts = parts.map(p => p.trim())
      
      if (parts.length <= amountIdx || !parts[amountIdx]) continue
      
      const monto = parseEuropeanNumber(parts[amountIdx])
      if (monto === 0 && parts[amountIdx] !== '0' && parts[amountIdx] !== '0,00') continue
      
      const fecha = parts[dateIdx] || ''
      const descripcion = parts[descIdx] || ''
      // tipo determined by sign of monto: negative = egreso, positive = ingreso
      const tipo = monto < 0 ? 'egreso' : 'ingreso'
      
      preview.value.push({
        fecha,
        descripcion,
        monto,
        tipo
      })
    }
  }
  reader.readAsText(f)
}

const importCSV = async () => {
  if (!preview.value.length) return
  importing.value = true
  result.value = null
  
  try {
    const transactions = preview.value.map(t => ({
      fecha: t.fecha,
      descripcion: t.descripcion,
      monto: t.monto,
      tipo: t.tipo
    }))
    
    const res = await fetch(API + '/api/finanzas/import', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ transactions })
    })
    
    const data = await res.json()
    result.value = data
    
    if (res.ok) {
      preview.value = []
      file.value = null
    }
  } catch (e) {
    result.value = { success: false, error: e.message }
  }
  
  importing.value = false
}

const clearFile = () => {
  preview.value = []
  file.value = null
  result.value = null
}
</script>

<style scoped>
.import-page { padding: 20px; max-width: 1000px; margin: 0 auto; }
.import-page h1 { font-size: 28px; margin-bottom: 20px; }
h2 { font-size: 18px; margin-bottom: 15px; color: #4ecdc4; }

.card { background: #1a1a2e; padding: 20px; border-radius: 12px; margin-bottom: 20px; }

.upload-area { 
  border: 2px dashed #333; 
  border-radius: 12px; 
  padding: 40px; 
  text-align: center; 
  transition: all 0.3s;
  cursor: pointer;
}
.upload-area.dragover { border-color: #4ecdc4; background: rgba(78, 205, 196, 0.1); }
.upload-area input { display: none; }
.upload-area button { color: #4ecdc4; background: none; border: none; cursor: pointer; text-decoration: underline; }

.preview { margin-top: 20px; overflow-x: auto; }
.preview table { width: 100%; border-collapse: collapse; }
.preview th, .preview td { padding: 8px; text-align: left; border-bottom: 1px solid #333; font-size: 13px; }
.preview th { color: #4ecdc4; font-size: 11px; text-transform: uppercase; }
.preview .ingreso { color: #27ae60; }
.preview .egreso { color: #e74c3c; }
.preview .more { color: #888; font-size: 12px; margin-top: 10px; }

.stats { display: flex; gap: 15px; margin-top: 15px; flex-wrap: wrap; }
.stat { background: #0f0f23; padding: 8px 15px; border-radius: 20px; font-size: 13px; }
.stat.ingresos { color: #27ae60; }
.stat.gastos { color: #e74c3c; }

.actions { margin-top: 20px; display: flex; gap: 10px; }
.btn-primary { background: #4ecdc4; color: #0f0f23; border: none; padding: 12px 24px; border-radius: 8px; font-weight: bold; cursor: pointer; }
.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-secondary { background: #333; color: white; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; }

.success, .error { padding: 15px; border-radius: 8px; margin-top: 15px; }
.success { background: rgba(39, 174, 96, 0.2); color: #27ae60; }
.error { background: rgba(231, 76, 60, 0.2); color: #e74c3c; }
</style>
