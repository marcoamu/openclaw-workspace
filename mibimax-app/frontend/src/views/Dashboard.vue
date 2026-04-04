<template>
  <div class="dashboard">
    <h1>📊 Dashboard de Métricas</h1>
    
    <div class="metrics-grid">
      <!-- Services Status -->
      <div class="metric-card services">
        <h3>🔧 Servicios</h3>
        <div class="service-list">
          <div v-for="(status, name) in metrics.services" :key="name" class="service-item">
            <span class="service-name">{{ name }}</span>
            <span :class="['status', status.toLowerCase()]">{{ status }}</span>
          </div>
        </div>
      </div>
      
      <!-- Financial -->
      <div class="metric-card finance">
        <h3>💰 Finanzas (Este Mes)</h3>
        <div class="finance-stats">
          <div class="stat">
            <span class="label">Ingresos</span>
            <span class="value pos">€{{ formatNum(metrics.database?.income_this_month) }}</span>
          </div>
          <div class="stat">
            <span class="label">Gastos</span>
            <span class="value neg">€{{ formatNum(metrics.database?.expense_this_month) }}</span>
          </div>
          <div class="stat">
            <span class="label">Balance</span>
            <span :class="['value', metrics.database?.balance_this_month >= 0 ? 'pos' : 'neg']">
              €{{ formatNum(metrics.database?.balance_this_month) }}
            </span>
          </div>
        </div>
      </div>
      
      <!-- Database -->
      <div class="metric-card database">
        <h3>🗄️ Base de Datos</h3>
        <div class="db-stats">
          <div class="stat-row">
            <span>Transacciones totales</span>
            <span class="num">{{ metrics.database?.total_transactions || 0 }}</span>
          </div>
          <div class="stat-row">
            <span>Este mes</span>
            <span class="num">{{ metrics.database?.transactions_this_month || 0 }}</span>
          </div>
          <div class="stat-row warning">
            <span>Sin categorizar</span>
            <span class="num">{{ metrics.database?.uncategorized || 0 }}</span>
          </div>
        </div>
      </div>
      
      <!-- Crypto -->
      <div class="metric-card crypto">
        <h3>₿ Crypto</h3>
        <div class="crypto-price">
          <span class="label">Bitcoin</span>
          <span class="price">${{ formatNum(metrics.crypto?.btc_price) }}</span>
        </div>
      </div>
      
      <!-- System -->
      <div class="metric-card system">
        <h3>🖥️ Sistema</h3>
        <div class="sys-stats">
          <div class="stat-row">
            <span>Memoria</span>
            <span class="num">{{ metrics.system?.memory || 'N/A' }}</span>
          </div>
          <div class="stat-row">
            <span>Ideas esta semana</span>
            <span class="num">{{ metrics.content?.ideas_this_week || 0 }}</span>
          </div>
        </div>
      </div>
    </div>
    
    <div class="actions">
      <button @click="refresh" class="btn-refresh">🔄 Actualizar</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const metrics = ref({})

const loadMetrics = async () => {
  try {
    const res = await fetch('/api/metrics/dashboard')
    metrics.value = await res.json()
  } catch (e) {
    console.error(e)
  }
}

const formatNum = (n) => {
  if (!n && n !== 0) return '0'
  return new Intl.NumberFormat('es-ES', { maximumFractionDigits: 0 }).format(n)
}

const refresh = () => loadMetrics()

onMounted(() => loadMetrics())
</script>

<style scoped>
.dashboard { padding: 20px; max-width: 1200px; margin: 0 auto; }
h1 { font-size: 28px; margin-bottom: 20px; }
h3 { font-size: 16px; margin-bottom: 15px; color: #4ecdc4; }

.metrics-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }

.metric-card { background: #1a1a2e; padding: 20px; border-radius: 12px; }

.service-list { display: flex; flex-direction: column; gap: 10px; }
.service-item { display: flex; justify-content: space-between; padding: 8px; background: #0f0f23; border-radius: 6px; }
.service-name { text-transform: capitalize; }
.status { padding: 2px 10px; border-radius: 4px; font-size: 12px; font-weight: bold; }
.status.ok { background: #10b981; color: white; }
.status.down { background: #ef4444; color: white; }

.finance-stats, .db-stats, .sys-stats { display: flex; flex-direction: column; gap: 10px; }
.stat { display: flex; justify-content: space-between; padding: 8px; background: #0f0f23; border-radius: 6px; }
.stat .label { color: #888; }
.stat .value { font-weight: bold; }
.stat .value.pos { color: #10b981; }
.stat .value.neg { color: #ef4444; }

.stat-row { display: flex; justify-content: space-between; padding: 8px; background: #0f0f23; border-radius: 6px; }
.stat-row.warning { border-left: 3px solid #f59e0b; }
.num { font-weight: bold; color: #4ecdc4; }

.crypto-price { text-align: center; padding: 20px; background: #0f0f23; border-radius: 8px; }
.crypto-price .label { display: block; color: #888; margin-bottom: 10px; }
.crypto-price .price { font-size: 28px; font-weight: bold; color: #f7931a; }

.quick-links { margin-top: 20px; }
.links-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(100px, 1fr)); gap: 12px; }
.quick-link { display: flex; flex-direction: column; align-items: center; padding: 15px 10px; background: #0f0f23; border-radius: 10px; text-decoration: none; color: #fff; transition: all 0.2s; }
.quick-link:hover { background: #16213e; transform: translateY(-2px); }
.quick-link .icon { font-size: 24px; margin-bottom: 8px; }
.quick-link .label { font-size: 12px; color: #888; }

.actions { margin-top: 20px; text-align: center; }
.btn-refresh { background: #4ecdc4; border: none; padding: 12px 30px; border-radius: 8px; color: #0f0f23; font-weight: bold; cursor: pointer; }
</style>
