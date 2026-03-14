<template>
  <div class="view">
    <h1>🔍 Research</h1>
    <div class="task-section">
      <textarea v-model="query" placeholder="¿Qué quieres investigar?" class="task-input"></textarea>
      <button @click="search" class="btn">🔍 Investigar</button>
    </div>
    <div v-if="results" class="results">
      <h2>Resultados:</h2>
      <pre>{{ results }}</pre>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'

const API = ''
const query = ref('')
const results = ref('')

const search = async () => {
  if (!query.value) return
  const res = await axios.post(`${API}/api/agents/run`, { task: `Investiga sobre: ${query.value}` })
  results.value = JSON.stringify(res.data, null, 2)
}
</script>

<style scoped>
.view { padding: 20px; }
.task-input { width: 100%; height: 80px; background: #1e293b; border: 1px solid #334155; border-radius: 8px; padding: 12px; color: white; margin: 16px 0; }
.btn { background: #8b5cf6; color: white; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; }
.results { margin-top: 24px; }
.results pre { background: #1e293b; padding: 16px; border-radius: 8px; font-size: 12px; overflow-x: auto; }
</style>
