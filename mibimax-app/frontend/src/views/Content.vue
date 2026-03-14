<template>
  <div class="view">
    <h1>📺 Gestión de Contenido</h1>
    <div class="tabs">
      <button :class="{ active: tab === 'tiktok' }" @click="tab = 'tiktok'">TikTok</button>
      <button :class="{ active: tab === 'youtube' }" @click="tab = 'youtube'">YouTube</button>
    </div>
    <div class="content-list">
      <div v-for="c in currentContent" :key="c.id" class="item">
        <div class="platform" :class="c.plataforma">{{ c.plataforma }}</div>
        <div class="title">{{ c.titulo }}</div>
        <div class="creator">{{ c.creador }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API = ''
const tab = ref('tiktok')
const content = ref({ tiktok: [], youtube: [] })

const currentContent = computed(() => content.value[tab.value] || [])

onMounted(async () => {
  const res = await axios.get(`${API}/api/content`)
  content.value = res.data
})
</script>

<style scoped>
.view { padding: 20px; }
.tabs { display: flex; gap: 10px; margin: 20px 0; }
.tabs button { background: #1e293b; color: #94a3b8; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; }
.tabs button.active { background: #8b5cf6; color: white; }
.content-list { display: flex; flex-direction: column; gap: 12px; }
.item { background: #1e293b; padding: 16px; border-radius: 12px; display: flex; align-items: center; gap: 16px; }
.platform { padding: 4px 12px; border-radius: 20px; font-size: 12px; }
.platform.tiktok { background: #ff0050; }
.platform.youtube { background: #f00; }
.title { flex: 1; font-weight: bold; }
.creator { color: #64748b; }
</style>
