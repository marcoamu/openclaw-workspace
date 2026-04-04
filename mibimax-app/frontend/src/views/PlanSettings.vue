<template>
  <div class="plan-settings">
    <h1>⚙️ Configuración del Plan</h1>
    
    <div class="settings-grid">
      <!-- MiniMax Plan Config -->
      <div class="settings-card">
        <h3>🔑 MiniMax Developer Code</h3>
        
        <div class="form-group">
          <label>Fecha de renovación del plan</label>
          <input type="date" v-model="settings.planResetDate" @change="saveSettings" />
          <span class="hint">Día del mes que se renueva tu plan</span>
        </div>
        
        <div class="form-group">
          <label>Límite de tokens mensual</label>
          <select v-model="settings.tokenLimit" @change="saveSettings">
            <option value="100000">100K tokens</option>
            <option value="500000">500K tokens</option>
            <option value="1000000">1M tokens</option>
            <option value="2000000">2M tokens</option>
            <option value="5000000">5M tokens</option>
            <option value="10000000">10M tokens</option>
          </select>
        </div>
        
        <div class="form-group">
          <label>Coste mensual (€)</label>
          <input type="number" v-model="settings.monthlyCost" @change="saveSettings" step="0.01" />
        </div>
        
        <div class="form-group">
          <label>Tu API Key (solo lectura)</label>
          <input type="password" v-model="settings.apiKey" @change="saveSettings" placeholder="sk-..." />
          <span class="hint">Para obtener datos reales de uso</span>
        </div>
        
        <button @click="fetchRealUsage" :disabled="loading" class="btn-fetch">
          {{ loading ? '⏳ Cargando...' : '🔄 Obtener uso real' }}
        </button>
        
        <div v-if="realUsage" class="real-usage">
          <h4>📊 Uso según MiniMax:</h4>
          <pre>{{ JSON.stringify(realUsage, null, 2) }}</pre>
        </div>
      </div>
      
      <!-- Plan Info -->
      <div class="settings-card">
        <h3>📋 Información del Plan</h3>
        
        <div class="info-row">
          <span class="label">Plan actual</span>
          <span class="value">Developer Code</span>
        </div>
        
        <div class="info-row">
          <span class="label">Modelo incluido</span>
          <span class="value">MiniMax-M2.7</span>
        </div>
        
        <div class="info-row">
          <span class="label">Contexto máximo</span>
          <span class="value">200K tokens</span>
        </div>
        
        <div class="info-row">
          <span class="label">Coste por 1M tokens input</span>
          <span class="value">$0.40</span>
        </div>
        
        <div class="info-row">
          <span class="label">Coste por 1M tokens output</span>
          <span class="value">$1.50</span>
        </div>
      </div>
      
      <!-- Countdown -->
      <div class="settings-card countdown-card">
        <h3>⏱️ Cuenta atrás</h3>
        <div class="countdown">
          <span class="days">{{ daysUntilReset }}</span>
          <span class="label">días hasta renovación</span>
        </div>
        <div class="reset-date">{{ resetDateFormatted }}</div>
      </div>
    </div>
    
    <div class="actions">
      <button @click="openMiniMax" class="btn-open">🌐 Abrir MiniMax Dashboard</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const SETTINGS_KEY = 'mibimax_plan_settings'

const settings = ref({
  planResetDate: '',
  tokenLimit: '1000000',
  monthlyCost: 0,
  apiKey: ''
})

const loading = ref(false)
const realUsage = ref(null)

const now = new Date()
const nextMonth = new Date(now.getFullYear(), now.getMonth() + 1, 1)

const daysUntilReset = computed(() => {
  const reset = new Date(settings.value.planResetDate || nextMonth)
  const currentDay = reset.getDate()
  const nextReset = new Date(now.getFullYear(), now.getMonth(), currentDay)
  if (nextReset < now) nextReset.setMonth(nextReset.getMonth() + 1)
  return Math.ceil((nextReset - now) / (1000 * 60 * 60 * 24))
})

const resetDateFormatted = computed(() => {
  const reset = new Date(settings.value.planResetDate || nextMonth)
  const nextReset = new Date(now.getFullYear(), now.getMonth(), reset.getDate())
  if (nextReset < now) nextReset.setMonth(nextReset.getMonth() + 1)
  return nextReset.toLocaleDateString('es', { day: 'numeric', month: 'long' })
})

const saveSettings = () => {
  localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings.value))
}

const loadSettings = () => {
  const saved = localStorage.getItem(SETTINGS_KEY)
  if (saved) {
    settings.value = JSON.parse(saved)
  } else {
    // Default: reset on 1st of next month
    settings.value.planResetDate = nextMonth.toISOString().split('T')[0]
  }
}

const fetchRealUsage = async () => {
  if (!settings.value.apiKey) {
    alert('Necesitas añadir tu API Key para ver el uso real')
    return
  }
  
  loading.value = true
  try {
    // MiniMax doesn't have a public billing API, but we can try
    const response = await fetch('https://api.minimax.io/anthropic/v1/billing', {
      headers: {
        'Authorization': `Bearer ${settings.value.apiKey}`
      }
    })
    
    if (response.ok) {
      realUsage.value = await response.json()
    } else {
      // Try alternative endpoint
      const altResponse = await fetch('https://api.minimax.io/v1/billing/credits', {
        headers: {
          'Authorization': `Bearer ${settings.value.apiKey}`
        }
      })
      
      if (altResponse.ok) {
        realUsage.value = await altResponse.json()
      } else {
        alert('No se pudo obtener el uso. Revisa tu API Key.')
      }
    }
  } catch (e) {
    alert('Error: ' + e.message)
  }
  loading.value = false
}

const openMiniMax = () => {
  window.open('https://platform.minimax.io/subscribe/coding-plan', '_blank')
}

onMounted(() => {
  loadSettings()
})
</script>

<style scoped>
.plan-settings { padding: 20px; max-width: 1200px; margin: 0 auto; }
h1 { font-size: 28px; margin-bottom: 20px; }
h3 { font-size: 16px; margin-bottom: 15px; color: #4ecdc4; }
h4 { font-size: 14px; margin: 10px 0; color: #888; }

.settings-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 20px; }
.settings-card { background: #1a1a2e; padding: 20px; border-radius: 12px; }

.form-group { margin-bottom: 15px; }
.form-group label { display: block; font-size: 12px; color: #888; margin-bottom: 5px; text-transform: uppercase; }
.form-group input, .form-group select { width: 100%; padding: 10px; background: #0f0f23; border: 1px solid #333; border-radius: 8px; color: white; }
.form-group input:focus, .form-group select:focus { outline: none; border-color: #4ecdc4; }
.hint { font-size: 11px; color: #666; margin-top: 3px; display: block; }

.btn-fetch { background: #8b5cf6; border: none; padding: 12px 20px; border-radius: 8px; color: white; cursor: pointer; width: 100%; margin-top: 10px; }
.btn-fetch:disabled { opacity: 0.5; }

.real-usage { margin-top: 15px; padding: 10px; background: #0f0f23; border-radius: 8px; }
.real-usage pre { font-size: 11px; color: #4ecdc4; overflow-x: auto; }

.info-row { display: flex; justify-content: space-between; padding: 10px; background: #0f0f23; border-radius: 6px; margin-bottom: 8px; }
.info-row .label { color: #888; }
.info-row .value { font-weight: bold; color: #4ecdc4; }

.countdown-card { text-align: center; }
.countdown { margin: 20px 0; }
.countdown .days { display: block; font-size: 64px; font-weight: bold; color: #8b5cf6; }
.countdown .label { font-size: 14px; color: #888; }
.reset-date { font-size: 16px; color: #4ecdc4; }

.actions { margin-top: 20px; text-align: center; }
.btn-open { background: #4ecdc4; border: none; padding: 12px 30px; border-radius: 8px; color: #0f0f23; font-weight: bold; cursor: pointer; }
</style>
