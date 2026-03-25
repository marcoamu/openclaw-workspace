<template>
  <div class="videos">
    <h1>🎬 Videos</h1>
    
    <div class="section">
      <h2>📰 Presentaciones</h2>
      <div class="video-grid">
        <div class="video-card">
          <video src="/videos/iran_conflicto.mp4" controls></video>
          <div class="info"><h3>🌍 Iran-Israel 2026</h3><p>Cronología del conflicto</p></div>
        </div>
        <div class="video-card">
          <video src="/videos/dashboard.mp4" controls></video>
          <div class="info"><h3>📊 Dashboard</h3><p>Estadísticas del sistema</p></div>
        </div>
        <div class="video-card">
          <video src="/videos/stats.mp4" controls></video>
          <div class="info"><h3>📈 Stats</h3><p>Gráficos animados</p></div>
        </div>
        <div class="video-card">
          <video src="/videos/charts.mp4" controls></video>
          <div class="info"><h3>📊 Charts</h3><p>Múltiples charts</p></div>
        </div>
        <div class="video-card">
          <video src="/videos/output.mp4" controls></video>
          <div class="info"><h3>🎙️ Podcast</h3><p>Audio TTS</p></div>
        </div>
        <div class="video-card">
          <video src="/videos/demo.mp4" controls></video>
          <div class="info"><h3>🎬 Demo</h3><p>Demo básico</p></div>
        </div>
      </div>
    </div>

    <div class="section">
      <h2>➕ Crear Nuevo</h2>
      <button @click="createVideo" :disabled="creating" class="btn">
        {{ creating ? 'Generando...' : 'Crear Video con IA' }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
const creating = ref(false)
const createVideo = () => { creating.value = true; setTimeout(() => creating.value = false, 2000) }
</script>

<style scoped>
.videos { padding: 20px; }
.videos h1 { font-size: 28px; margin-bottom: 20px; }
.section { margin-bottom: 30px; }
.section h2 { font-size: 18px; color: #888; margin-bottom: 15px; }
.video-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 20px; }
.video-card { background: #1a1a2e; border-radius: 12px; overflow: hidden; }
.video-card video { width: 100%; height: 180px; object-fit: cover; }
.info { padding: 12px; }
.info h3 { font-size: 14px; margin-bottom: 5px; }
.info p { font-size: 12px; color: #666; }
.btn { background: #e74c3c; color: white; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; }
</style>
