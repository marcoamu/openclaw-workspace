<template>
  <div class="research">
    <div class="header">
      <h1>🔍 Research AI</h1>
    </div>

    <!-- Search -->
    <div class="search-box">
      <input v-model="query" placeholder="¿Qué quieres investigar?" @keyup.enter="search" />
      <button @click="search" :disabled="loading">
        {{ loading ? '⏳' : '🔍' }}
      </button>
    </div>

    <!-- Results -->
    <div v-if="results.length" class="results">
      <div v-for="r in results" :key="r.url" class="result-card">
        <a :href="r.url" target="_blank" class="title">{{ r.title }}</a>
        <p class="content">{{ r.content }}</p>
        <div class="meta">
          <span class="score">📊 {{ Math.round(r.score * 100) }}%</span>
          <span class="url">{{ r.url }}</span>
        </div>
      </div>
    </div>

    <div v-else-if="searched" class="empty">
      No se encontraron resultados
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'

const API = ''
const query = ref('')
const results = ref([])
const loading = ref(false)
const searched = ref(false)

const search = async () => {
  if (!query.value.trim()) return
  
  loading.value = true
  searched.value = true
  
  try {
    const res = await axios.post(API + '/api/research/search?query=' + encodeURIComponent(query.value))
    results.value = res.data.results || []
  } catch (e) {
    console.error(e)
  }
  
  loading.value = false
}
</script>

<style scoped>
.research { padding: 20px; }
.header h1 { font-size: 24px; margin-bottom: 20px; background: linear-gradient(90deg, #9b59b6, #3498db); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }

.search-box { display: flex; gap: 10px; margin-bottom: 20px; }
.search-box input { flex: 1; padding: 12px 20px; background: #1a1a2e; border: 2px solid #333; border-radius: 10px; color: #fff; font-size: 16px; }
.search-box button { padding: 12px 24px; background: #9b59b6; border: none; border-radius: 10px; font-size: 18px; cursor: pointer; }

.results { display: flex; flex-direction: column; gap: 15px; }
.result-card { background: #1a1a2e; padding: 15px; border-radius: 12px; border-left: 3px solid #9b59b6; }
.result-card .title { font-size: 16px; color: #3498db; text-decoration: none; font-weight: bold; }
.result-card .content { font-size: 13px; color: #aaa; margin: 10px 0; }
.result-card .meta { display: flex; gap: 15px; font-size: 11px; }
.score { color: #27ae60; }
.url { color: #666; overflow: hidden; text-overflow: ellipsis; }
.empty { text-align: center; color: #666; padding: 40px; }
</style>
