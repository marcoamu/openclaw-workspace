<template>
  <div class="finanzas">
    <div class="page-header">
      <h1>💰 Finanzas</h1><button @click="renderMainCharts" class="btn-sec">📊 Render Charts</button>
      <button @click="showAddTx = true" class="btn-primary">➕ Nueva</button>
    </div>

    <div class="tabs">
      <button :class="{ active: tab === 'tx' }" @click="tab = 'tx'; nextTick(() => setTimeout(renderMainCharts, 300))">Transacciones</button>
      <button :class="{ active: tab === 'sin' }" @click="tab = 'sin'; loadSinCat()">Sin Categoría</button>
      <button :class="{ active: tab === 'cat' }" @click="tab = 'cat'">Categorías</button>
      <button :class="{ active: tab === 'reglas' }" @click="tab = 'reglas'; loadReglas()">Reglas</button>
      <button :class="{ active: tab === 'mes' }" @click="tab = 'mes'; loadMes(); nextTick(() => setTimeout(renderMesCharts, 300))">Por Mes</button>
    </div>

    <!-- Transacciones -->
    <div v-if="tab === 'tx'">
      <div class="summary-cards">
        <div class="card"><div class="label">Ingresos</div><div class="value pos">€{{ fmt(summary.ingresos) }}</div></div>
        <div class="card"><div class="label">Gastos</div><div class="value neg">€{{ fmt(summary.gastos) }}</div></div>
        <div class="card"><div class="label">Balance</div><div class="value" :class="summary.balance >= 0 ? 'pos' : 'neg'">€{{ fmt(summary.balance) }}</div></div>
      </div>
      <div class="filters">
        <select v-model="f.anio" @change="loadTx" class="select"><option value="all">Todos</option><option v-for="p in periodos" :key="p.anio" :value="p.anio">{{ p.anio }}</option></select>
        <select v-model="f.tipo" @change="loadTx" class="select"><option value="">Tipo</option><option value="ingreso">Ingreso</option><option value="egreso">Gasto</option></select>
        <input v-model="f.search" @input="loadTx" placeholder="Buscar..." class="input">
        </div>
      <div class="charts-row">
        <div class="chart-box">
          <h3>Gastos por Categoría</h3>
          <div class="bar-chart">
            <div v-for="c in catData" :key="c.cat" class="bar-row">
              <span class="bar-label">{{ c.cat }}</span>
              <div class="bar-wrap"><div class="bar" :style="{width: (c.val / catData[0]?.val * 100) + '%'}"></div></div>
              <span class="bar-value">€{{ fmt(c.val) }}</span>
            </div>
          </div>
        </div>
        <div class="chart-box">
          <h3>Distribución</h3>
          <div class="pie-chart">
            <div v-for="(c, i) in catData" :key="c.cat" class="pie-row">
              <span class="pie-color" :style="{background: pieColors[i % pieColors.length]}"></span>
              <span>{{ c.cat }}</span>
              <span class="pie-value">€{{ fmt(c.val) }}</span>
            </div>
          </div>
        </div>
      </div>
      <div class="table-wrap" v-if="f.anio !== 'all'">
        <table class="table"><thead><tr>
      <th @click="sortBy('fecha', 'tx')" class="sortable">Fecha {{ sortKeyTx === 'fecha' ? (sortDescTx ? '↓' : '↑') : '' }}</th>
      <th @click="sortBy('descripcion', 'tx')" class="sortable">Descripción {{ sortKeyTx === 'descripcion' ? (sortDescTx ? '↓' : '↑') : '' }}</th>
      <th @click="sortBy('categoria', 'tx')" class="sortable">Categoría {{ sortKeyTx === 'categoria' ? (sortDescTx ? '↓' : '↑') : '' }}</th>
      <th @click="sortBy('monto', 'tx')" class="sortable">Importe {{ sortKeyTx === 'monto' ? (sortDescTx ? '↓' : '↑') : '' }}</th>
      <th>Tipo</th><th></th>
    </tr></thead>
        <tbody><tr v-for="t in transacciones" :key="t.id">
          <td>{{ t.fecha }}</td>
          <td>{{ t.descripcion }}</td>
          <td><select :value="t.categoria" @change="updateCatMes(t.id, $event.target.value)" class="cat-select"><option v-for="c in categorias" :key="c.id" :value="c.nombre">{{ c.nombre }}</option></select></td>
          <td :class="t.tipo === 'ingreso' ? 'pos' : 'neg'">€{{ fmt(t.monto) }}</td>
          <td><span class="tag" :class="t.tipo">{{ t.tipo }}</span></td>
          <td><button @click="delTx(t.id)" class="btn-del">🗑️</button></td>
        </tr></tbody>
        </table>
      </div>
    </div>

    <!-- Sin Categoría -->
    <div v-if="tab === 'sin'">
      <h2>Transacciones sin categorizar ({{ sinCat.length }})</h2>
      <div class="table-wrap" v-if="sinCat.length">
        <table class="table"><thead><tr><th>Fecha</th><th>Descripción</th><th>Importe</th><th>Tipo</th><th>Acción</th></tr></thead>
        <tbody><tr v-for="t in sinCat" :key="t.id">
          <td>{{ t.fecha }}</td>
          <td>{{ t.descripcion }}</td>
          <td :class="t.tipo === 'ingreso' ? 'pos' : 'neg'">€{{ fmt(t.monto) }}</td>
          <td><span class="tag" :class="t.tipo">{{ t.tipo }}</span></td>
          <td><select @change="updateCatMes(t.id, $event.target.value)" class="cat-select"><option value="">Seleccionar</option><option v-for="c in categorias" :key="c.id" :value="c.nombre">{{ c.nombre }}</option></select></td>
        </tr></tbody></table>
      </div>
      <div v-else class="empty">¡Todas las transacciones están categorizadas! 🎉</div>
    </div>

    <!-- Categorías -->
    <div v-if="tab === 'cat'">
      <div class="cat-grid">
        <div v-for="c in categorias" :key="c.id" class="cat-card">
          <span class="cat-icon">{{ c.icono || '📁' }}</span>
          <div class="cat-info"><div class="cat-name">{{ c.nombre }}</div><div class="cat-type" :class="c.tipo">{{ c.tipo }}</div></div>
          <button @click="delCat(c.id)" class="btn-del">🗑️</button>
        </div>
      </div>
      <div class="add-form">
        <input v-model="newCat.nombre" placeholder="Nueva categoría" class="input">
        <select v-model="newCat.tipo" class="select"><option value="egreso">Gasto</option><option value="ingreso">Ingreso</option></select>
        <button @click="addCat" class="btn-primary">Añadir</button>
      </div>
    </div>

    <!-- Reglas -->
    <div v-if="tab === 'reglas'">
      <h2>Crear regla de categorización</h2>
      <div class="rule-form">
        <input v-model="newRule.palabra" placeholder="Palabra clave (ej:uber)" class="input">
        <select v-model="newRule.categoria" class="select"><option v-for="c in categorias" :key="c.id" :value="c.nombre">{{ c.nombre }}</option></select>
        <button @click="saveRule" class="btn-primary">💾 Guardar</button>
        <button @click="applyRule" class="btn-sec">🔄 Probar y aplicar</button>
      </div>
      <p class="info">Se categorizarán automáticamente todas las transacciones que contengan esa palabra.</p>
      <div v-if="reglas.length" class="rules-list">
        <h3>Reglas existentes ({{ reglas.length }})</h3>
        <button @click="applyAllRules" class="btn-primary">🔄 Actualizar Todo</button>
        <div v-for="r in reglas" :key="r.palabra" class="rule-item">
          <span class="rule-word">"{{ r.palabra }}"</span>
          <span class="arrow">→</span>
          <span class="rule-cat">{{ r.categoria }}</span>
          <button @click="delRegla(r.palabra)" class="btn-del">🗑️</button>
        </div>
      </div>
    </div>

    <!-- Por Mes -->
    <div v-if="tab === 'mes'">
      <div class="filters">
        <select v-model="fMes.anio" @change="loadMes" class="select">
          <option value="">Año</option>
          <option v-for="p in periodos" :key="p.anio" :value="p.anio">{{ p.anio }}</option>
        </select>
        <select v-model="fMes.mes" @change="loadMes" class="select">
          <option value="">Todos los meses</option>
          <option value="1">Enero</option>
          <option value="2">Febrero</option>
          <option value="3">Marzo</option>
          <option value="4">Abril</option>
          <option value="5">Mayo</option>
          <option value="6">Junio</option>
          <option value="7">Julio</option>
          <option value="8">Agosto</option>
          <option value="9">Septiembre</option>
          <option value="10">Octubre</option>
          <option value="11">Noviembre</option>
          <option value="12">Diciembre</option>
        </select>
        <select v-model="sortKey" @change="loadMes" class="select">
          <option value="fecha">Fecha</option>
          <option value="descripcion">Descripción</option>
          <option value="monto">Importe</option>
        </select>
        <button @click="sortDesc = !sortDesc; loadMes()" class="btn-sort">{{ sortDesc ? '↓' : '↑' }}</button>
      </div>
      <div class="summary-cards" v-if="mesData">
        <div class="card"><div class="label">Ingresos</div><div class="value pos">€{{ fmt(mesData.ingresos) }}</div></div>
        <div class="card"><div class="label">Gastos</div><div class="value neg">€{{ fmt(mesData.gastos) }}</div></div>
        <div class="card"><div class="label">Balance</div><div class="value" :class="mesData.balance >= 0 ? 'pos' : 'neg'">€{{ fmt(mesData.balance) }}</div></div>
      </div>
      <div class="charts-row" v-if="mesCatData.length">
        <div class="chart-box">
          <h3>Gastos por Categoría</h3>
          <div class="bar-chart">
            <div v-for="c in mesCatData" :key="c.cat" class="bar-row">
              <span class="bar-label">{{ c.cat }}</span>
              <div class="bar-wrap"><div class="bar" :style="{width: (c.val / mesCatData[0]?.val * 100) + '%'}"></div></div>
              <span class="bar-value">€{{ fmt(c.val) }}</span>
            </div>
          </div>
        </div>
        <div class="chart-box">
          <h3>Distribución</h3>
          <div class="pie-chart">
            <div v-for="(c, i) in mesCatData" :key="c.cat" class="pie-row">
              <span class="pie-color" :style="{background: pieColors[i % pieColors.length]}"></span>
              <span>{{ c.cat }}</span>
              <span class="pie-value">€{{ fmt(c.val) }}</span>
            </div>
          </div>
        </div>
      </div>
      <div class="table-wrap" v-if="mesTx.length">
        <table class="table"><thead><tr>
      <th @click="sortBy('fecha', 'mes')" class="sortable">Fecha {{ sortKey === 'fecha' ? (sortDesc ? '↓' : '↑') : '' }}</th>
      <th @click="sortBy('descripcion', 'mes')" class="sortable">Descripción {{ sortKey === 'descripcion' ? (sortDesc ? '↓' : '↑') : '' }}</th>
      <th>Categoría</th>
      <th @click="sortBy('monto', 'mes')" class="sortable">Importe {{ sortKey === 'monto' ? (sortDesc ? '↓' : '↑') : '' }}</th>
      <th>Tipo</th>
    </tr></thead>
        <tbody><tr v-for="t in mesTx" :key="t.id">
          <td>{{ t.fecha }}</td>
          <td>{{ t.descripcion }}</td>
          <td><select :value="t.categoria" @change="updateCatMes(t.id, $event.target.value)" class="cat-select"><option v-for="c in categorias" :key="c.id" :value="c.nombre">{{ c.nombre }}</option></select></td>
          <td :class="t.tipo === 'ingreso' ? 'pos' : 'neg'">€{{ fmt(t.monto) }}</td>
          <td><span class="tag" :class="t.tipo">{{ t.tipo }}</span></td>
        </tr></tbody></table>
      </div>
    </div>

    <!-- Add Modal -->
    <div v-if="showAddTx" class="modal" @click.self="showAddTx = false">
      <div class="modal-content">
        <h2>Nueva Transacción</h2>
        <input v-model="newTx.fecha" type="date" class="input">
        <input v-model="newTx.descripcion" placeholder="Descripción" class="input">
        <input v-model.number="newTx.monto" type="number" step="0.01" placeholder="Importe" class="input">
        <select v-model="newTx.tipo" class="input"><option value="egreso">Gasto</option><option value="ingreso">Ingreso</option></select>
        <select v-model="newTx.categoria" class="input"><option v-for="c in categorias" :key="c.id" :value="c.nombre">{{ c.nombre }}</option></select>
        <div class="modal-actions">
          <button @click="showAddTx = false" class="btn-sec">Cancelar</button>
          <button @click="addTx" class="btn-primary">Guardar</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'

import axios from 'axios'

const API = ''
const tab = ref('tx')
const showAddTx = ref(false)
const summary = ref({ ingresos: 0, gastos: 0, balance: 0 })
const transacciones = ref([])
const sinCat = ref([])
const categorias = ref([])
const periodos = ref([])
const reglas = ref([])
const f = ref({ anio: '', tipo: '', search: '' })
const newTx = ref({ fecha: '', descripcion: '', monto: 0, tipo: 'egreso', categoria: 'General' })
const newCat = ref({ nombre: '', tipo: 'egreso' })
const newRule = ref({ palabra: '', categoria: '' })
const fMes = ref({ anio: 2026, mes: '' })
const mesData = ref(null)
const mesTx = ref([])
const catData = ref([])
const pieColors = ['#ef4444','#f59e0b','#10b981','#3b82f6','#8b5cf6','#ec4899','#14b8a6','#f97316']
const mesCatData = ref([])
const sortKey = ref('fecha')
const sortKeyTx = ref('fecha')
const sortDescTx = ref(true)
const sortDesc = ref(true)
const sortBy = (key, table) => {
  if (table === 'tx') {
    if (sortKeyTx.value === key) sortDescTx.value = !sortDescTx.value
    else { sortKeyTx.value = key; sortDescTx.value = true }
    loadTx()
  } else {
    if (sortKey.value === key) sortDesc.value = !sortDesc.value
    else { sortKey.value = key; sortDesc.value = true }
    loadMes()
  }
}

const fmt = (n) => new Intl.NumberFormat('es-ES').format(n || 0)

const loadTx = async () => {
  const [s, t, p] = await Promise.all([
    axios.get(API + '/api/finanzas/summary?year=' + (f.value.anio || 'all')),
    axios.get(API + '/api/finanzas/transacciones?year=' + (f.value.anio || 'all') + '&limit=200'),
    axios.get(API + '/api/finanzas/periodos')
  ])
  summary.value = s.data
  let data = t.data
  if (f.value.tipo) data = data.filter(x => x.tipo === f.value.tipo)
  if (f.value.search) data = data.filter(x => x.descripcion?.toLowerCase().includes(f.value.search.toLowerCase()))
  data.sort((a, b) => {
      let va = a[sortKeyTx.value], vb = b[sortKeyTx.value]
      if (sortKeyTx.value === 'fecha') { va = new Date(va); vb = new Date(vb) }
      if (sortKeyTx.value === 'monto') { va = Math.abs(va); vb = Math.abs(vb) }
      return sortDescTx.value ? (vb > va ? 1 : -1) : (va > vb ? 1 : -1)
    })
    transacciones.value = data
    setTimeout(renderMainCharts, 300)
  periodos.value = p.data
}

const renderMainCharts = () => {
  // If year is 'all', use por_categoria from summary
  if (f.value.anio === 'all' && summary.value.por_categoria) {
    catData.value = summary.value.por_categoria
      .filter(c => c.total < 0)
      .map(c => ({ cat: c.categoria, val: Math.abs(c.total) }))
      .sort((a, b) => b.val - a.val)
    return
  }
  // Otherwise build from transactions
  const catMap = {}
  transacciones.value.forEach(t => {
    if (t.tipo === 'egreso' && t.categoria) {
      catMap[t.categoria] = (catMap[t.categoria] || 0) + Math.abs(t.monto)
    }
  })
  catData.value = Object.entries(catMap)
    .map(([cat, val]) => ({ cat, val }))
    .sort((a, b) => b.val - a.val)
}

const renderMesCharts = () => {
  const catMap = {}
  mesTx.value.forEach(t => {
    if (t.tipo === 'egreso' && t.categoria) {
      catMap[t.categoria] = (catMap[t.categoria] || 0) + Math.abs(t.monto)
    }
  })
  mesCatData.value = Object.entries(catMap)
    .map(([cat, val]) => ({ cat, val }))
    .sort((a, b) => b.val - a.val)
}

const loadSinCat = async () => {
  const r = await axios.get(API + '/api/finanzas/transacciones-sin-cat')
  sinCat.value = r.data
}

const loadCat = async () => {
  const r = await axios.get(API + '/api/finanzas/categorias')
  categorias.value = r.data
}

const updateCatMes = async (id, cat) => { await axios.put(API + '/api/finanzas/transacciones/' + id + '/categoria', { categoria: cat }); showToast('Categoría actualizada'); loadMes(); }
const loadMes = async () => {
  const anio = fMes.value.anio || 'all'
  const mes = fMes.value.mes
  let url = `/api/finanzas/transacciones?year=${anio}&limit=200`
  if (mes) url += `&month=${mes}`
  const r = await axios.get(API + url)
  let data = r.data
  data.sort((a, b) => {
      let va = a[sortKey.value], vb = b[sortKey.value]
      if (sortKey.value === 'fecha') { va = new Date(va); vb = new Date(vb) }
      return sortDesc.value ? (vb > va ? 1 : -1) : (va > vb ? 1 : -1)
    })
    mesTx.value = data
    setTimeout(renderMesCharts, 300)
  const ingresos = data.filter(x => x.tipo === 'ingreso').reduce((s, x) => s + x.monto, 0)
  const gastos = data.filter(x => x.tipo === 'egreso').reduce((s, x) => s + Math.abs(x.monto), 0)
  mesData.value = { ingresos, gastos, balance: ingresos - gastos }
}

const loadPeriodos = async () => {
  const r = await axios.get(API + '/api/finanzas/periodos')
  periodos.value = r.data
}

const loadReglas = async () => {
  try {
    const r = await axios.get(API + '/api/finanzas/reglas')
    reglas.value = r.data
  } catch(e) { reglas.value = [] }
}

const addTx = async () => {
  await axios.post(API + '/api/finanzas/transacciones', newTx.value)
  showAddTx.value = false
  loadTx()
}

const delTx = async (id) => {
  if (!confirm('¿Eliminar?')) return
  await axios.delete(API + '/api/finanzas/transacciones/' + id)
  loadTx()
}

const updateCat = async (id, cat) => {
  await axios.put(API + '/api/finanzas/transacciones/' + id + '/categoria', { categoria: cat })
  loadTx()
  loadSinCat()
}

const addCat = async () => {
  if (!newCat.value.nombre) return
  await axios.post(API + '/api/finanzas/categorias', newCat.value)
  newCat.value = { nombre: '', tipo: 'egreso' }
  loadCat()
}

const delCat = async (id) => {
  if (!confirm('¿Eliminar categoría?')) return
  await axios.delete(API + '/api/finanzas/categorias/' + id)
  loadCat()
}

const delRegla = async (palabra) => {
  if (!confirm('¿Eliminar regla?')) return
  await axios.delete(API + '/api/finanzas/reglas/' + palabra)
  loadReglas()
}

const applyAllRules = async () => {
  if (!confirm('¿Aplicar todas las reglas a todas las transacciones?')) return
  const r = await axios.post(API + '/api/finanzas/aplicar-reglas-todas')
  alert('✅ ' + r.data.transacciones_actualizadas + ' transacciones actualizadas con ' + r.data.reglas_aplicadas + ' reglas')
  loadTx()
  loadSinCat()
}

const saveRule = async () => {
  if (!newRule.value.palabra || !newRule.value.categoria) return
  await axios.post(API + '/api/finanzas/reglas', newRule.value)
  alert('✅ Regla guardada')
  loadReglas()
  newRule.value = { palabra: '', categoria: '' }
}

const applyRule = async () => {
  if (!newRule.value.palabra || !newRule.value.categoria) return
  const r = await axios.post(API + '/api/finanzas/aplicar-regla', newRule.value)
  alert('✅ ' + r.data.actualizadas + ' transacciones actualizadas')
  loadTx()
  loadSinCat()
  newRule.value = { palabra: '', categoria: '' }
}

onMounted(() => { loadTx(); loadCat(); loadPeriodos() })
</script>

<style scoped>
.finanzas { padding: 0; }
.page-header { display: flex; justify-content: space-between; margin-bottom: 20px; align-items: center; }
.page-header h1 { font-size: 28px; }
.tabs { display: flex; gap: 8px; margin-bottom: 20px; }
.tabs button { background: var(--bg-secondary); color: var(--text-secondary); border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; }
.tabs button.active { background: var(--accent); color: white; }
.btn-primary { background: var(--accent); color: white; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; }
.btn-sec { background: var(--bg-tertiary); color: white; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; }
.summary-cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 24px; }
.card { background: var(--bg-secondary); padding: 20px; border-radius: 12px; }
.label { color: var(--text-secondary); font-size: 14px; }
.value { font-size: 28px; font-weight: bold; margin-top: 8px; }
.value.pos { color: #10b981; }
.value.neg { color: #ef4444; }
.filters { display: flex; gap: 12px; margin-bottom: 20px; flex-wrap: wrap; }
.select, .input { background: var(--bg-secondary); border: 1px solid var(--border); border-radius: 8px; padding: 10px 14px; color: white; }
.select { min-width: 120px; }
.input { flex: 1; }
.table-wrap { background: var(--bg-secondary); border-radius: 12px; overflow: hidden; }
.table { width: 100%; border-collapse: collapse; }
.table th, .table td { padding: 14px; text-align: left; border-bottom: 1px solid var(--border); }
.table th { background: var(--bg-primary); color: var(--text-secondary); font-size: 14px; }
.cat-select { background: var(--bg-tertiary); border: none; padding: 4px 8px; border-radius: 4px; color: white; font-size: 12px; }
.tag { background: var(--bg-tertiary); padding: 4px 10px; border-radius: 4px; font-size: 12px; }
.tag.ingreso { background: rgba(16,185,129,0.2); color: #10b981; }
.tag.egreso { background: rgba(239,68,68,0.2); color: #ef4444; }
.pos { color: #10b981; }
.neg { color: #ef4444; }
.btn-del { background: none; border: none; cursor: pointer; opacity: 0.6; }
.cat-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 12px; margin-bottom: 20px; }
.cat-card { background: var(--bg-secondary); padding: 16px; border-radius: 12px; display: flex; align-items: center; gap: 12px; }
.cat-icon { font-size: 24px; }
.cat-info { flex: 1; }
.cat-name { font-weight: 600; }
.cat-type { font-size: 12px; color: var(--text-secondary); }
.cat-type.ingreso { color: #10b981; }
.cat-type.egreso { color: #ef4444; }
.add-form, .rule-form { display: flex; gap: 12px; margin-bottom: 20px; }
.info { color: var(--text-secondary); font-size: 14px; margin-bottom: 20px; }
.rules-list { margin-top: 24px; }
.rules-list h3 { margin-bottom: 12px; }
.rule-item { display: flex; align-items: center; gap: 12px; background: var(--bg-secondary); padding: 12px 16px; border-radius: 8px; margin-bottom: 8px; }
.rule-word { color: #f59e0b; font-weight: 600; }
.arrow { color: var(--text-secondary); }
.rule-cat { color: #10b981; }
.sortable { cursor: pointer; user-select: none; }
.sortable:hover { color: var(--accent); }
.charts-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 24px; }
.chart-box { background: var(--bg-secondary); padding: 16px; border-radius: 12px; }
.chart-box canvas { max-height: 250px; }
.bar-chart { display: flex; flex-direction: column; gap: 8px; }
.bar-row { display: flex; align-items: center; gap: 8px; }
.bar-label { width: 100px; font-size: 12px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.bar-wrap { flex: 1; background: var(--bg-tertiary); height: 20px; border-radius: 4px; overflow: hidden; }
.bar { height: 100%; background: linear-gradient(90deg, #ef4444, #f97316); }
.bar-value { width: 80px; text-align: right; font-size: 12px; }
.pie-chart { display: flex; flex-direction: column; gap: 6px; }
.pie-row { display: flex; align-items: center; gap: 8px; font-size: 12px; }
.pie-color { width: 12px; height: 12px; border-radius: 2px; }
.pie-value { margin-left: auto; }
.empty { text-align: center; padding: 40px; color: var(--text-secondary); }
.modal { position: fixed; inset: 0; background: rgba(0,0,0,0.7); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal-content { background: var(--bg-secondary); padding: 24px; border-radius: 16px; width: 100%; max-width: 400px; }
.modal-content h2 { margin-bottom: 16px; }
.modal-content .input { margin-bottom: 12px; display: block; width: 100%; }
.modal-actions { display: flex; gap: 12px; justify-content: flex-end; margin-top: 16px; }
</style>
