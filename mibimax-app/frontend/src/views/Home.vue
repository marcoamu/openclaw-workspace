<template>
  <div class="home">
    <div class="welcome">
      <h1>👋 Bienvenido de nuevo</h1>
      <p>Aquí está el resumen de tu actividad</p>
    </div>

    <!-- Quick Stats -->
    <div class="stats-grid">
      <div class="stat-card finanzas" @click="$router.push('/finanzas')">
        <div class="stat-icon">💰</div>
        <div class="stat-content">
          <div class="stat-value">€{{ formatNumber(stats.balance) }}</div>
          <div class="stat-label">Balance</div>
        </div>
        <div class="stat-trend" :class="stats.balance >= 0 ? 'up' : 'down'">
          {{ stats.balance >= 0 ? '↑' : '↓' }}
        </div>
      </div>

      <div class="stat-card content" @click="$router.push('/content')">
        <div class="stat-icon">📺</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.contentCount }}</div>
          <div class="stat-label">Contenido</div>
        </div>
      </div>

      <div class="stat-card creators" @click="$router.push('/creators')">
        <div class="stat-icon">👥</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.creatorsCount }}</div>
          <div class="stat-label">Creadores</div>
        </div>
      </div>

      <div class="stat-card research" @click="$router.push('/research')">
        <div class="stat-icon">🔍</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.researchCount }}</div>
          <div class="stat-label">Research</div>
        </div>
      </div>
    </div>

    <!-- Quick Actions -->
    <div class="section">
      <h2>⚡ Acciones Rápidas</h2>
      <div class="actions-grid">
        <button class="action-btn" @click="$router.push('/agents')">
          <span class="action-icon">🤖</span>
          <span class="action-text">Nueva Tarea IA</span>
        </button>
        <button class="action-btn" @click="$router.push('/finanzas')">
          <span class="action-icon">📊</span>
          <span class="action-text">Ver Finanzas</span>
        </button>
        <button class="action-btn" @click="$router.push('/podcast')">
          <span class="action-icon">🎙️</span>
          <span class="action-text">Generar Podcast</span>
        </button>
        <button class="action-btn" @click="$router.push('/research-links')">
          <span class="action-icon">🔗</span>
          <span class="action-text">Añadir Link</span>
        </button>
      </div>
    </div>

    <!-- Recent Activity -->
    <div class="section">
      <h2>📝 Actividad Reciente</h2>
      <div class="activity-list">
        <div v-for="item in recentActivity" :key="item.id" class="activity-item">
          <div class="activity-icon">{{ item.icon }}</div>
          <div class="activity-content">
            <div class="activity-title">{{ item.title }}</div>
            <div class="activity-time">{{ item.time }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API = ''

const stats = ref({
  balance: 0,
  contentCount: 0,
  creatorsCount: 0,
  researchCount: 0
})

const recentActivity = ref([
  { id: 1, icon: '💰', title: 'Nueva transacción registrada', time: 'Hace 2 horas' },
  { id: 2, icon: '📺', title: 'Contenido extraído de TikTok', time: 'Hace 5 horas' },
  { id: 3, icon: '🤖', title: 'Tarea de investigación completada', time: 'Ayer' },
  { id: 4, icon: '🔍', title: 'Nuevo link añadido a research', time: 'Ayer' }
])

const formatNumber = (num) => {
  return new Intl.NumberFormat('es-ES').format(num || 0)
}

onMounted(async () => {
  try {
    const [finance, content, analytics] = await Promise.all([
      axios.get(`${API}/api/finanzas/summary`),
      axios.get(`${API}/api/content`),
      axios.get(`${API}/api/analytics`)
    ])
    
    stats.value.balance = finance.data.balance || 0
    const c = content.data
    stats.value.contentCount = (c.tiktok?.length || 0) + (c.youtube?.length || 0)
    stats.value.creatorsCount = (analytics.data.tiktok_creators || 0) + (analytics.data.youtube_creators || 0)
    stats.value.researchCount = analytics.data.transacciones || 0
  } catch (e) {
    console.error('Error loading stats:', e)
  }
})
</script>

<style scoped>
.home { padding: 0; }

.welcome { margin-bottom: 32px; }
.welcome h1 { font-size: 28px; font-weight: 700; margin-bottom: 8px; }
.welcome p { color: var(--text-secondary); }

/* Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.stat-card {
  background: var(--bg-secondary);
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  cursor: pointer;
  transition: all 0.3s;
  border: 1px solid transparent;
}

.stat-card:hover {
  transform: translateY(-4px);
  border-color: var(--accent);
  box-shadow: 0 8px 32px rgba(139, 92, 246, 0.15);
}

.stat-card.finanzas { border-left: 4px solid #10b981; }
.stat-card.content { border-left: 4px solid #f00; }
.stat-card.creators { border-left: 4px solid #8b5cf6; }
.stat-card.research { border-left: 4px solid #3b82f6; }

.stat-icon { font-size: 32px; }
.stat-content { flex: 1; }
.stat-value { font-size: 28px; font-weight: 700; }
.stat-label { color: var(--text-secondary); font-size: 14px; }
.stat-trend { font-size: 24px; }
.stat-trend.up { color: var(--success); }
.stat-trend.down { color: var(--danger); }

/* Section */
.section { margin-bottom: 40px; }
.section h2 { font-size: 18px; font-weight: 600; margin-bottom: 20px; color: var(--text-secondary); }

/* Actions Grid */
.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
}

.action-btn {
  background: var(--bg-secondary);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.action-btn:hover {
  background: var(--accent);
  border-color: var(--accent);
}

.action-icon { font-size: 28px; }
.action-text { color: var(--text-secondary); font-size: 14px; }
.action-btn:hover .action-text { color: white; }

/* Activity List */
.activity-list { display: flex; flex-direction: column; gap: 12px; }
.activity-item {
  background: var(--bg-secondary);
  border-radius: 12px;
  padding: 16px;
  display: flex;
  align-items: center;
  gap: 16px;
}
.activity-icon { font-size: 24px; }
.activity-title { font-weight: 500; }
.activity-time { color: var(--text-muted); font-size: 12px; }
</style>
