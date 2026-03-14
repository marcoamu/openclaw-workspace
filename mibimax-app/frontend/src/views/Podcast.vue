<template>
  <div class="view">
    <h1>🎙️ Podcast Generator</h1>
    <div class="card">
      <textarea v-model="url" placeholder="URL del contenido a convertir en podcast" class="input"></textarea>
      <button @click="generate" class="btn">🎙️ Generar Podcast</button>
      <div v-if="loading" class="loading">Generando...</div>
      <div v-if="audioUrl" class="audio-player">
        <audio :src="audioUrl" controls></audio>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const url = ref('')
const loading = ref(false)
const audioUrl = ref('')

const generate = () => {
  loading.value = true
  setTimeout(() => {
    loading.value = false
    audioUrl.value = ''
  }, 3000)
}
</script>

<style scoped>
.view { padding: 20px; }
.card { background: #1e293b; padding: 24px; border-radius: 16px; }
.input { width: 100%; height: 80px; background: #0f172a; border: 1px solid #334155; border-radius: 8px; padding: 12px; color: white; margin: 16px 0; }
.btn { background: #8b5cf6; color: white; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; }
.loading { margin: 16px 0; color: #f59e0b; }
.audio-player { margin: 16px 0; }
audio { width: 100%; }
</style>
