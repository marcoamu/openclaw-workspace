<template>
  <div class="view">
    <h1>🔗 Research Links</h1>
    <div class="actions">
      <input v-model="newUrl" placeholder="Nueva URL para investigar" class="input">
      <button @click="addUrl" class="btn">➕ Añadir</button>
    </div>
    <div class="links">
      <div v-for="link in links" :key="link.id" class="link-item">
        <a :href="link.url" target="_blank" class="url">{{ link.url }}</a>
        <span class="date">{{ link.date }}</span>
        <button @click="analyze(link)" class="btn-sm">🔍 Analizar</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const newUrl = ref('')
const links = ref([])

const addUrl = () => {
  if (!newUrl.value) return
  links.value.unshift({ id: Date.now(), url: newUrl.value, date: new Date().toISOString().split('T')[0] })
  newUrl.value = ''
}

const analyze = (link) => alert('Analizando: ' + link.url)
</script>

<style scoped>
.view { padding: 20px; }
.actions { display: flex; gap: 12px; margin: 20px 0; }
.input { flex: 1; background: #1e293b; border: 1px solid #334155; border-radius: 8px; padding: 12px; color: white; }
.btn { background: #8b5cf6; color: white; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; }
.links { display: flex; flex-direction: column; gap: 12px; }
.link-item { background: #1e293b; padding: 16px; border-radius: 12px; display: flex; align-items: center; gap: 16px; }
.url { color: #3b82f6; text-decoration: none; flex: 1; }
.date { color: #64748b; font-size: 12px; }
.btn-sm { background: #334155; color: white; border: none; padding: 6px 12px; border-radius: 6px; cursor: pointer; }
</style>
