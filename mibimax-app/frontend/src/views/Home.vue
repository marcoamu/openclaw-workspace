<template>
  <div class="home">
    <h1>🏠 Mission Control</h1>
    
    <!-- System Status -->
    <div class="system-stats">
      <div class="stat-card">
        <div class="stat-icon">🧠</div>
        <div class="stat-info">
          <span class="stat-label">Memoria</span>
          <span class="stat-value">{{ system.memory }}%</span>
        </div>
        <div class="stat-bar"><div class="stat-fill" :style="{width: system.memory + '%', background: getColor(system.memory)}"></div></div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon">💾</div>
        <div class="stat-info">
          <span class="stat-label">Disco</span>
          <span class="stat-value">{{ system.disk }}%</span>
        </div>
        <div class="stat-bar"><div class="stat-fill" :style="{width: system.disk + '%', background: getColor(system.disk)}"></div></div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon">⚡</div>
        <div class="stat-info">
          <span class="stat-label">CPU</span>
          <span class="stat-value">{{ system.cpu }}%</span>
        </div>
        <div class="stat-bar"><div class="stat-fill" :style="{width: system.cpu + '%', background: getColor(system.cpu)}"></div></div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon">🌡️</div>
        <div class="stat-info">
          <span class="stat-label">Temperatura</span>
          <span class="stat-value">{{ system.temp }}°C</span>
        </div>
      </div>
    </div>

    <!-- Quick Links -->
    <h2>📌 Acceso Rápido</h2>
    <div class="quick-links">
      <router-link to="/finanzas" class="link-card">
        <span class="link-icon">💰</span>
        <span class="link-label">Finanzas</span>
      </router-link>
      <router-link to="/creators" class="link-card">
        <span class="link-icon">👥</span>
        <span class="link-label">Creadores</span>
      </router-link>
      <router-link to="/content" class="link-card">
        <span class="link-icon">📺</span>
        <span class="link-label">Contenido</span>
      </router-link>
      <router-link to="/kanban" class="link-card">
        <span class="link-icon">📋</span>
        <span class="link-label">Kanban</span>
      </router-link>
      <router-link to="/agent-dojo" class="link-card">
        <span class="link-icon">🎮</span>
        <span class="link-label">Agentes</span>
      </router-link>
      <router-link to="/news" class="link-card">
        <span class="link-icon">📰</span>
        <span class="link-label">Noticias</span>
      </router-link>
    </div>
    
    <h2>🔧 Herramientas</h2>
    <div class="quick-links">
      <router-link to="/research" class="link-card">
        <span class="link-icon">🔍</span>
        <span class="link-label">Research</span>
      </router-link>
      <router-link to="/research-links" class="link-card">
        <span class="link-icon">🔗</span>
        <span class="link-label">Links</span>
      </router-link>
      <router-link to="/analytics" class="link-card">
        <span class="link-icon">📊</span>
        <span class="link-label">Analytics</span>
      </router-link>
      <router-link to="/calendar" class="link-card">
        <span class="link-icon">📅</span>
        <span class="link-label">Calendario</span>
      </router-link>
      <router-link to="/ideas" class="link-card">
        <span class="link-icon">💡</span>
        <span class="link-label">Ideas</span>
      </router-link>
      <router-link to="/analyzed-content" class="link-card">
        <span class="link-icon">📊</span>
        <span class="link-label">Analizado</span>
      </router-link>
      <router-link to="/auto-reflexion" class="link-card">
        <span class="link-icon">🌙</span>
        <span class="link-label">Auto-Reflexión</span>
      </router-link>
      <router-link to="/kanban" class="link-card">
        <span class="link-icon">📋</span>
        <span class="link-label">Kanban</span>
      </router-link>
      <router-link to="/content" class="link-card">
        <span class="link-icon">📺</span>
        <span class="link-label">Contenido</span>
      </router-link>
      <router-link to="/agents" class="link-card">
        <span class="link-icon">🤖</span>
        <span class="link-label">Agentes</span>
      </router-link>
      <router-link to="/artemis" class="link-card">
        <span class="link-icon">🚀</span>
        <span class="link-label">Artemis</span>
      </router-link>
      <router-link to="/research" class="link-card">
        <span class="link-icon">🔍</span>
        <span class="link-label">Research</span>
      </router-link>
      <router-link to="/dashboard" class="link-card">
        <span class="link-icon">📊</span>
        <span class="link-label">Dashboard</span>
      </router-link>
      <router-link to="/import-csv" class="link-card">
          <span class="link-icon">📥</span>
          <span class="link-label">Importar CSV</span>
        </router-link>
      <router-link to="/artemis" class="link-card">
          <span class="link-icon">🚀</span>
          <span class="link-label">Artemis II</span>
        </router-link>
      <router-link to="/model-guides" class="link-card">
        <span class="link-icon">🤖</span>
        <span class="link-label">Modelos</span>
      </router-link>
      <router-link to="/plan-settings" class="link-card">
        <span class="link-icon">⚙️</span>
        <span class="link-label">Plan Settings</span>
      </router-link>
      <router-link to="/plan-usage" class="link-card">
        <span class="link-icon">📈</span>
        <span class="link-label">Plan Usage</span>
      </router-link>
      <router-link to="/prompt-enhancer" class="link-card">
        <span class="link-icon">✨</span>
        <span class="link-label">Mejorar Prompt</span>
      </router-link>
      <router-link to="/prompts" class="link-card">
        <span class="link-icon">🎨</span>
        <span class="link-label">Prompts</span>
      </router-link>
      <router-link to="/podcast" class="link-card">
        <span class="link-icon">🎬</span>
        <span class="link-label">Videos</span>
      </router-link>
      <router-link to="/news" class="link-card">
        <span class="link-icon">📰</span>
        <span class="link-label">Noticias</span>
      </router-link>
      <router-link to="/import-csv" class="link-card">
          <span class="link-icon">📥</span>
          <span class="link-label">Importar CSV</span>
        </router-link>
      <router-link to="/artemis" class="link-card">
          <span class="link-icon">🚀</span>
          <span class="link-label">Artemis II</span>
        </router-link>
      <router-link to="/model-guides" class="link-card">
          <span class="link-icon">🤖</span>
          <span class="link-label">Modelos IA</span>
        </router-link>
      <router-link to="/settings" class="link-card">
        <span class="link-icon">⚙️</span>
        <span class="link-label">Ajustes</span>
      </router-link>
      <router-link to="/videos" class="link-card">
        <span class="link-icon">🎙️</span>
        <span class="link-label">Podcast</span>
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const system = ref({ memory: 45, disk: 70, cpu: 15, temp: 48 })

const getColor = (val) => {
  if (val < 50) return '#4ecdc4'
  if (val < 80) return '#f39c12'
  return '#e74c3c'
}

let interval
onMounted(() => {
  // Mock data - in production would call API
  interval = setInterval(() => {
    system.value = {
      memory: 40 + Math.random() * 30,
      disk: 70,
      cpu: 5 + Math.random() * 25,
      temp: 45 + Math.random() * 15
    }
  }, 5000)
})
onUnmounted(() => clearInterval(interval))
</script>

<style scoped>
.home { padding: 20px; }
.home h1 { font-size: 28px; margin-bottom: 20px; background: linear-gradient(90deg, #ff6b6b, #4ecdc4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.home h2 { font-size: 18px; color: #888; margin: 25px 0 15px; }

.system-stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; }
.stat-card { background: #1a1a2e; padding: 15px; border-radius: 12px; }
.stat-icon { font-size: 24px; margin-bottom: 8px; }
.stat-info { display: flex; justify-content: space-between; margin-bottom: 8px; }
.stat-label { color: #888; font-size: 12px; }
.stat-value { color: #fff; font-weight: bold; font-size: 18px; }
.stat-bar { height: 6px; background: #333; border-radius: 3px; overflow: hidden; }
.stat-fill { height: 100%; transition: width 0.5s; }

.quick-links { display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px; }
.link-card { background: #1a1a2e; padding: 20px; border-radius: 12px; text-align: center; text-decoration: none; transition: all 0.3s; }
.link-card:hover { transform: translateY(-3px); background: #2d2d44; }
.link-icon { display: block; font-size: 28px; margin-bottom: 8px; }
.link-label { color: #aaa; font-size: 12px; }
</style>
