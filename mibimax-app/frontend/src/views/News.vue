<template>
  <div class="view">
    <div class="header">
      <h1>📰 Noticias</h1>
      <button @click="scrape" :disabled="loading" class="btn-scrape">
        {{ loading ? '⏳ Extrayendo...' : '🔄 Extraer Noticias' }}
      </button>
    </div>

    <div class="tabs">
      <button :class="{ active: tab === 'general' }" @click="tab = 'general'">
        📰 General <span class="count">{{ generalNews.length }}</span>
      </button>
      <button :class="{ active: tab === 'tech' }" @click="tab = 'tech'">
        💻 Tecnología <span class="count">{{ techNews.length }}</span>
      </button>
    </div>

    <!-- Days filter -->
    <div class="days-filter">
      <button 
        v-for="d in days" 
        :key="d.date" 
        :class="{ active: selectedDay === d.date }"
        @click="selectedDay = d.date"
        class="day-btn"
      >
        {{ d.label }}
        <span class="day-count">{{ d.count }}</span>
      </button>
    </div>

    <!-- News Grid -->
    <div class="news-grid" v-if="filteredNews.length">
      <div v-for="n in filteredNews" :key="n.id" class="news-card">
        <div class="card-header">
          <span class="source">{{ n.source }}</span>
          <span class="time">{{ formatTime(n.scraped_at) }}</span>
        </div>
        <h3>{{ n.title }}</h3>
        <div class="actions">
          <a :href="n.url" target="_blank" class="btn-link">🔗 Ver original</a>
          <button @click="sendToTelegram(n)" class="btn-telegram" :disabled="n.sent_telegram">
            {{ n.sent_telegram ? '✅ Enviado' : '📤 Telegram' }}
          </button>
        </div>
      </div>
    </div>

    <div v-else class="empty">
      <p>No hay noticias para esta fecha</p>
      <button @click="scrape" class="btn-scrape">🔄 Extraer noticias ahora</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API = ''
const tab = ref('general')
const loading = ref(false)
const news = ref([])
const selectedDay = ref('')
const days = ref([])

const generalNews = computed(() => news.value.filter(n => n.category === 'general'))
const techNews = computed(() => news.value.filter(n => n.category === 'tech'))

const filteredNews = computed(() => {
  const source = tab.value === 'general' ? generalNews.value : techNews.value
  if (!selectedDay.value) return source
  return source.filter(n => n.scraped_at?.startsWith(selectedDay.value))
})

const loadNews = async () => {
  const res = await axios.get(API + '/api/news?limit=100')
  news.value = res.data
  
  // Extract unique days
  const daySet = new Set()
  news.value.forEach(n => {
    if (n.scraped_at) {
      const day = n.scraped_at.split('T')[0]
      daySet.add(day)
    }
  })
  
  days.value = Array.from(daySet).sort().reverse().slice(0, 14).map(d => ({
    date: d,
    label: formatDayLabel(d),
    count: news.value.filter(n => n.scraped_at?.startsWith(d)).length
  }))
  
  if (false) { // Disabled
    selectedDay.value = days.value[0].date
  }
}

const scrape = async () => {
  loading.value = true
  try {
    await axios.post(API + '/api/news/scrape')
    await loadNews()
    alert('✅ Noticias extraídas!')
  } catch (e) {
    alert('Error: ' + e.message)
  }
  loading.value = false
}

const sendToTelegram = async (n) => {
  try {
    await axios.post(API + '/api/news/' + n.id + '/telegram')
    n.sent_telegram = true
    alert('✅ Enviado a Telegram!')
  } catch (e) {
    alert('Error: ' + e.message)
  }
}

const formatTime = (d) => {
  if (!d) return ''
  return new Date(d).toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' })
}

const formatDayLabel = (d) => {
  const date = new Date(d)
  const today = new Date()
  const yesterday = new Date(today)
  yesterday.setDate(yesterday.getDate() - 1)
  
  if (d === today.toISOString().split('T')[0]) return 'Hoy'
  if (d === yesterday.toISOString().split('T')[0]) return 'Ayer'
  return date.toLocaleDateString('es-ES', { day: 'numeric', month: 'short' })
}

onMounted(loadNews)
</script>

<style scoped>
.view { padding: 20px; }
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.header h1 { font-size: 24px; margin: 0; }
.btn-scrape { background: #8b5cf6; color: white; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; }
.btn-scrape:disabled { opacity: 0.7; }

.tabs { display: flex; gap: 12px; margin-bottom: 16px; }
.tabs button { background: #1e293b; color: #94a3b8; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; display: flex; align-items: center; gap: 8px; }
.tabs button.active { background: #8b5cf6; color: white; }
.count { background: rgba(255,255,255,0.2); padding: 2px 8px; border-radius: 10px; font-size: 12px; }

.days-filter { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 20px; }
.day-btn { background: #1e293b; color: #94a3b8; border: none; padding: 8px 14px; border-radius: 8px; cursor: pointer; display: flex; align-items: center; gap: 6px; }
.day-btn.active { background: #3b82f6; color: white; }
.day-count { background: rgba(255,255,255,0.2); padding: 2px 6px; border-radius: 8px; font-size: 11px; }

.news-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; }
.news-card { background: #1e293b; border-radius: 12px; padding: 16px; }
.card-header { display: flex; justify-content: space-between; margin-bottom: 12px; }
.source { color: #8b5cf6; font-size: 12px; font-weight: bold; }
.time { color: #64748b; font-size: 11px; }
.news-card h3 { font-size: 15px; margin: 0 0 16px 0; line-height: 1.4; }
.actions { display: flex; gap: 8px; }
.btn-link { background: #334155; color: white; padding: 8px 12px; border-radius: 6px; text-decoration: none; font-size: 12px; }
.btn-link:hover { background: #475569; }
.btn-telegram { background: #0088cc; color: white; border: none; padding: 8px 12px; border-radius: 6px; cursor: pointer; font-size: 12px; }
.btn-telegram:disabled { opacity: 0.5; }

.empty { text-align: center; padding: 60px; color: #64748b; }
.empty .btn-scrape { margin-top: 20px; }
</style>
