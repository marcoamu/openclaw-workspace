<template>
  <div class="app">
    <!-- Header -->
    <header class="header">
      <div class="logo">
        <span class="logo-icon">⚡</span>
        <span class="logo-text">MiMultiMax</span>
      </div>
      
      <nav class="nav-menu">
        <router-link v-for="item in menuItems" :key="item.path" :to="item.path" class="nav-item" :class="{ active: $route.path === item.path }">
          <span class="nav-icon">{{ item.icon }}</span>
          <span class="nav-label">{{ item.label }}</span>
        </router-link>
      </nav>
      
      <div class="header-actions">
        <button @click="refresh" class="icon-btn" title="Actualizar">🔄</button>
        <button @click="toggleTheme" class="icon-btn" title="Tema">🌙</button>
      </div>
    </header>

    <!-- Main Content -->
    <main class="main">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <!-- Status Bar -->
    <footer class="status-bar">
      <div class="status-item">
        <span class="status-dot" :class="systemStatus.backend === 'online' ? 'green' : 'red'"></span>
        Backend: {{ systemStatus.backend }}
      </div>
      <div class="status-item">
        <span class="status-dot green"></span>
        Agentes: 5 activos
      </div>
      <div class="status-item">
        {{ currentTime }}
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import axios from 'axios'

const API = 'http://localhost:8000'

const menuItems = [
  { path: '/', icon: '🏠', label: 'Home' },
  { path: '/finanzas', icon: '💰', label: 'Finanzas' },
  { path: '/content', icon: '📺', label: 'Contenido' },
  { path: '/creators', icon: '👥', label: 'Creadores' },
  { path: '/kanban', icon: '📋', label: 'Kanban' },
  { path: '/research-results', icon: '📚', label: 'Resultados' },
  { path: '/news', icon: '📰', label: 'Noticias' },
  { path: '/market', icon: '📈', label: 'Mercado' },
  { path: '/ideas', icon: '💡', label: 'Ideas' },
  { path: '/agent-dojo', icon: '🎮', label: 'Agent Dojo' },
  { path: '/ideas', icon: '💡', label: 'Ideas' },
  { path: '/research-links', icon: '🔗', label: 'Links' },
  { path: '/agents', icon: '🤖', label: 'Agentes' },
  { path: '/podcast', icon: '🎙️', label: 'Podcast' },
  { path: '/videos', icon: '🎬', label: 'Videos' },
  { path: '/newsletter', icon: '📰', label: 'News' },
  { path: '/analytics', icon: '📊', label: 'Stats' },
  { path: '/settings', icon: '⚙️', label: 'Ajustes' }
]

const systemStatus = ref({ backend: 'offline' })
const currentTime = ref('')
let timeInterval = null

const refresh = async () => {
  try {
    const res = await axios.get(`${API}/api/system/status`)
    systemStatus.value = res.data
  } catch (e) {
    systemStatus.value = { backend: 'offline' }
  }
}

const toggleTheme = () => {
  document.body.classList.toggle('light')
}

const updateTime = () => {
  currentTime.value = new Date().toLocaleString('es-ES')
}

onMounted(() => {
  refresh()
  updateTime()
  timeInterval = setInterval(updateTime, 1000)
})

onUnmounted(() => {
  if (timeInterval) clearInterval(timeInterval)
})
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }

:root {
  --bg-primary: #0f172a;
  --bg-secondary: #1e293b;
  --bg-tertiary: #334155;
  --text-primary: #f8fafc;
  --text-secondary: #94a3b8;
  --text-muted: #64748b;
  --accent: #8b5cf6;
  --accent-hover: #7c3aed;
  --success: #10b981;
  --danger: #ef4444;
  --warning: #f59e0b;
  --border: #334155;
}

body { 
  background: var(--bg-primary); 
  color: var(--text-primary); 
  font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
}

.app { 
  min-height: 100vh; 
  display: flex;
  flex-direction: column;
}

/* Header */
.header {
  background: var(--bg-secondary);
  padding: 12px 24px;
  display: flex;
  align-items: center;
  gap: 24px;
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 100;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 20px;
  font-weight: 700;
}

.logo-icon { font-size: 24px; }
.logo-text { background: linear-gradient(135deg, #8b5cf6, #ec4899); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }

/* Navigation */
.nav-menu {
  display: flex;
  gap: 4px;
  flex: 1;
  overflow-x: auto;
  padding: 4px 0;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  padding: 8px 12px;
  border-radius: 8px;
  text-decoration: none;
  color: var(--text-secondary);
  transition: all 0.2s;
  min-width: 60px;
}

.nav-item:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.nav-item.active {
  background: var(--accent);
  color: white;
}

.nav-icon { font-size: 18px; }
.nav-label { font-size: 10px; font-weight: 500; }

/* Header Actions */
.header-actions {
  display: flex;
  gap: 8px;
}

.icon-btn {
  background: var(--bg-tertiary);
  border: none;
  width: 36px;
  height: 36px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 16px;
  transition: all 0.2s;
}

.icon-btn:hover { background: var(--accent); }

/* Main */
.main {
  flex: 1;
  padding: 24px;
  max-width: 1600px;
  margin: 0 auto;
  width: 100%;
}

/* Status Bar */
.status-bar {
  background: var(--bg-secondary);
  padding: 8px 24px;
  display: flex;
  gap: 24px;
  font-size: 12px;
  color: var(--text-muted);
  border-top: 1px solid var(--border);
}

.status-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.status-dot.green { background: var(--success); }
.status-dot.red { background: var(--danger); }
.status-dot.yellow { background: var(--warning); }

/* Transitions */
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

/* Scrollbar */
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--bg-tertiary); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--accent); }
</style>
