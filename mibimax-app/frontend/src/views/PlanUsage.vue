<template>
  <div class="plan-usage">
    <h1>📊 Uso del Plan Developer</h1>
    
    <div class="usage-grid">
      <!-- Plan Info -->
      <div class="usage-card plan-info">
        <h3>🎯 Plan MiniMax Developer</h3>
        <div class="plan-details">
          <div class="detail">
            <span class="label">Modelo</span>
            <span class="value">MiniMax-M2.7</span>
          </div>
          <div class="detail">
            <span class="label">Contexto</span>
            <span class="value">200K tokens</span>
          </div>
          <div class="detail">
            <span class="label">Tipo</span>
            <span class="value">Developer Code</span>
          </div>
        </div>
      </div>
      
      <!-- Usage Stats -->
      <div class="usage-card usage-stats">
        <h3>📈 Uso Estimado</h3>
        <div class="stats-grid">
          <div class="stat">
            <span class="stat-value">{{ formatNumber(usage.apiCalls) }}</span>
            <span class="stat-label">Llamadas API</span>
          </div>
          <div class="stat">
            <span class="stat-value">{{ formatNumber(usage.totalTokens) }}</span>
            <span class="stat-label">Tokens (estimado)</span>
          </div>
          <div class="stat">
            <span class="stat-value">{{ formatNumber(usage.costEstimate) }}€</span>
            <span class="stat-label">Coste estimado</span>
          </div>
        </div>
        
        <div class="progress-bar">
          <div class="progress" :style="{ width: usagePercentage + '%' }"></div>
        </div>
        <span class="progress-label">{{ usagePercentage }}% utilizado (límite: 1M tokens/mes)</span>
      </div>
      
      <!-- Services Usage -->
      <div class="usage-card services">
        <h3>🔧 Uso por Servicio</h3>
        <div class="services-list">
          <div v-for="(count, service) in usage.byService" :key="service" class="service-row">
            <span class="service-name">{{ service }}</span>
            <div class="service-bar">
              <div class="bar-fill" :style="{ width: (count / usage.maxServiceCalls * 100) + '%' }"></div>
            </div>
            <span class="service-count">{{ formatNumber(count) }}</span>
          </div>
        </div>
      </div>
      
      <!-- Daily Usage -->
      <div class="usage-card daily">
        <h3>📅 Uso Hoy</h3>
        <div class="daily-stats">
          <div class="stat-big">
            <span class="stat-value pos">{{ formatNumber(dailyUsage.calls) }}</span>
            <span class="stat-label">Llamadas</span>
          </div>
          <div class="stat-big">
            <span class="stat-value">{{ formatNumber(dailyUsage.tokens) }}</span>
            <span class="stat-label">Tokens</span>
          </div>
          <div class="stat-big">
            <span class="stat-value">{{ dailyUsage.cost }}€</span>
            <span class="stat-label">Coste</span>
          </div>
        </div>
      </div>
      
      <!-- Reset Info -->
      <div class="usage-card reset">
        <h3>🔄 Próximo Reinicio</h3>
        <div class="reset-info">
          <div class="countdown">
            <span class="days">{{ daysUntilReset }}</span>
            <span class="label">días</span>
          </div>
          <div class="date">{{ resetDate }}</div>
          <div class="config-reset">
            <label>Fecha renovación:</label>
            <input type="date" v-model="planResetDate" @change="saveSettings" />
          </div>
        </div>
      </div>
      
      <!-- Tips -->
      <div class="usage-card tips">
        <h3>💡 Optimizar Uso</h3>
        <ul>
          <li>Usa RTK para reducir tokens en comandos</li>
          <li>Agrupa operaciones similares</li>
          <li>Cachea respuestas cuando sea posible</li>
          <li>Usa contextos más pequeños si no necesitas 200K</li>
        </ul>
      </div>
    </div>
    
    <div class="actions">
      <button @click="refresh" class="btn-refresh">🔄 Actualizar</button>
      <button @click="resetDaily" class="btn-reset">🆕 Reset diario</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const usage = ref({
  apiCalls: 0,
  totalTokens: 0,
  costEstimate: 0,
  maxServiceCalls: 10000,
  byService: {
    'Backend API': 0,
    'Frontend': 0,
    'Cron Jobs': 0,
    'Alerts': 0
  }
})

const dailyUsage = ref({
  calls: 0,
  tokens: 0,
  cost: 0
})

// Calculate days until month reset
const now = new Date()
const nextMonth = new Date(now.getFullYear(), now.getMonth() + 1, 1)
const savedReset = localStorage.getItem('planResetDate')
const planResetDate = ref(savedReset || nextMonth.toISOString().split('T')[0])

const daysUntilReset = computed(() => {
  const reset = new Date(planResetDate.value || nextMonth)
  const current = new Date()
  const nextReset = new Date(current.getFullYear(), current.getMonth(), reset.getDate())
  if (nextReset < current) nextReset.setMonth(nextReset.getMonth() + 1)
  return Math.ceil((nextReset - current) / (1000 * 60 * 60 * 24))
})

const resetDate = computed(() => {
  const reset = new Date(planResetDate.value || nextMonth)
  const current = new Date()
  const nextReset = new Date(current.getFullYear(), current.getMonth(), reset.getDate())
  if (nextReset < current) nextReset.setMonth(nextReset.getMonth() + 1)
  return nextReset.toLocaleDateString('es', { day: 'numeric', month: 'long', year: 'numeric' })
})

const saveSettings = () => {
  localStorage.setItem('planResetDate', planResetDate.value)
}

const usagePercentage = computed(() => {
  // Assuming 1M tokens/month limit
  const maxTokens = 1000000
  return Math.min(Math.round((usage.value.totalTokens / maxTokens) * 100), 100)
})

const formatNumber = (n) => new Intl.NumberFormat('es-ES').format(n || 0)

const loadUsage = async () => {
  try {
    const res = await fetch('/api/metrics/usage')
    if (res.ok) {
      const data = await res.json()
      usage.value = { ...usage.value, ...data }
    }
  } catch (e) {
    console.log('Using default usage')
  }
  
  // Also get from localStorage
  const saved = localStorage.getItem('mibimax_usage')
  if (saved) {
    const data = JSON.parse(saved)
    dailyUsage.value = data
  }
}

const saveDaily = () => {
  localStorage.setItem('mibimax_usage', JSON.stringify(dailyUsage.value))
}

const resetDaily = () => {
  dailyUsage.value = { calls: 0, tokens: 0, cost: 0 }
  saveDaily()
}

const refresh = () => {
  loadUsage()
}

onMounted(() => {
  loadUsage()
})
</script>

<style scoped>
.plan-usage { padding: 20px; max-width: 1200px; margin: 0 auto; }
h1 { font-size: 28px; margin-bottom: 20px; }
h3 { font-size: 16px; margin-bottom: 15px; color: #4ecdc4; }

.usage-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 20px; }

.usage-card { background: #1a1a2e; padding: 20px; border-radius: 12px; }

.plan-details { display: flex; flex-direction: column; gap: 10px; }
.detail { display: flex; justify-content: space-between; padding: 8px; background: #0f0f23; border-radius: 6px; }
.detail .label { color: #888; }
.detail .value { font-weight: bold; color: #4ecdc4; }

.stats-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin-bottom: 15px; }
.stat { text-align: center; padding: 15px; background: #0f0f23; border-radius: 8px; }
.stat-value { display: block; font-size: 24px; font-weight: bold; color: #4ecdc4; }
.stat-label { font-size: 12px; color: #888; }

.progress-bar { height: 8px; background: #333; border-radius: 4px; overflow: hidden; margin-bottom: 8px; }
.progress { height: 100%; background: linear-gradient(90deg, #4ecdc4, #8b5cf6); transition: width 0.3s; }
.progress-label { font-size: 12px; color: #888; }

.services-list { display: flex; flex-direction: column; gap: 10px; }
.service-row { display: flex; align-items: center; gap: 10px; }
.service-name { width: 100px; font-size: 13px; }
.service-bar { flex: 1; height: 6px; background: #333; border-radius: 3px; overflow: hidden; }
.bar-fill { height: 100%; background: #4ecdc4; }
.service-count { width: 60px; text-align: right; font-size: 12px; color: #888; }

.daily-stats { display: flex; justify-content: space-around; text-align: center; }
.stat-big .stat-value { display: block; font-size: 28px; font-weight: bold; }
.stat-big .stat-label { font-size: 12px; color: #888; }
.stat-big .pos { color: #10b981; }

.reset-info { text-align: center; }
.countdown { margin-bottom: 10px; }
.countdown .days { font-size: 48px; font-weight: bold; color: #8b5cf6; }
.countdown .label { display: block; font-size: 14px; color: #888; }
.date { font-size: 14px; color: #666; }

.tips ul { margin: 0; padding-left: 20px; color: #aaa; font-size: 13px; line-height: 1.8; }

.actions { display: flex; gap: 15px; margin-top: 20px; justify-content: center; }
.btn-refresh, .btn-reset { background: #4ecdc4; border: none; padding: 12px 24px; border-radius: 8px; color: #0f0f23; font-weight: bold; cursor: pointer; }
.btn-reset { background: #8b5cf6; color: white; }
</style>
