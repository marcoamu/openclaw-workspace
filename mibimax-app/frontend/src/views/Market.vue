<template>
  <div class="market">
    <div class="header">
      <h1>📈 Mercado</h1>
      <button @click="refresh" :disabled="loading">
        {{ loading ? '⏳' : '🔄' }}
      </button>
    </div>

    <!-- Crypto -->
    <div class="section">
      <h2>💎 Criptomonedas</h2>
      <div class="cards">
        <div v-for="(price, coin) in market.crypto" :key="coin" class="card">
          <div class="coin-icon">{{ getCoinIcon(coin) }}</div>
          <div class="coin-name">{{ coin }}</div>
          <div class="price">€{{ formatPrice(price) }}</div>
        </div>
      </div>
    </div>

    <!-- Stocks -->
    <div class="section">
      <h2>📊 Acciones</h2>
      <div class="cards">
        <div v-for="stock in market.stocks" :key="stock.symbol" class="card stock">
          <div class="symbol">{{ stock.symbol }}</div>
          <div class="name">{{ stock.name }}</div>
          <div class="price">${{ stock.price }}</div>
        </div>
      </div>
    </div>

    <div class="updated">
      Actualizado: {{ lastUpdate }}
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API = ''
const market = ref({ crypto: {}, stocks: {} })
const loading = ref(false)
const lastUpdate = ref('')

const getCoinIcon = (coin) => {
  const icons = { BTC: '₿', ETH: 'Ξ', SOL: '◎', ADA: '₳' }
  return icons[coin] || '●'
}

const formatPrice = (price) => {
  if (!price) return '0'
  return price.toLocaleString('es-ES', { minimumFractionDigits: 2 })
}

const refresh = async () => {
  loading.value = true
  try {
    const res = await axios.get(API + '/api/market/summary')
    market.value = res.data
    lastUpdate.value = new Date().toLocaleTimeString('es-ES')
  } catch (e) {
    console.error(e)
  }
  loading.value = false
}

onMounted(refresh)
</script>

<style scoped>
.market { padding: 20px; }
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.header h1 { font-size: 24px; background: linear-gradient(90deg, #f39c12, #e74c3c); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.header button { background: #1a1a2e; border: none; font-size: 20px; padding: 10px 20px; border-radius: 10px; cursor: pointer; }

.section { margin-bottom: 30px; }
.section h2 { font-size: 18px; color: #888; margin-bottom: 15px; }

.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 15px; }

.card { background: #1a1a2e; padding: 20px; border-radius: 12px; text-align: center; border: 2px solid #333; }
.card.stock { border-color: #27ae60; }
.card.crypto { border-color: #f39c12; }

.coin-icon { font-size: 28px; margin-bottom: 10px; }
.coin-name { font-size: 14px; color: #888; margin-bottom: 5px; }
.price { font-size: 20px; font-weight: bold; color: #fff; }

.symbol { font-size: 18px; font-weight: bold; color: #27ae60; }
.name { font-size: 12px; color: #888; margin: 5px 0; }

.updated { text-align: center; color: #666; font-size: 12px; margin-top: 20px; }
</style>
