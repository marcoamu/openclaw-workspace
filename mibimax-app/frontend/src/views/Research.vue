<template>
  <div class="research">
    <h1>🔍 Research & Trends</h1>
    
    <div class="search-box">
      <input v-model="query" placeholder="Buscar tema..." @keyup.enter="search" />
      <button @click="search" :disabled="loading">🔍 Buscar</button>
      <select v-model="platform">
        <option value="all">Todas</option>
        <option value="github">GitHub</option>
        <option value="reddit">Reddit</option>
      </select>
    </div>
    
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      <p>Buscando...</p>
    </div>
    
    <div v-else class="results">
      <!-- GitHub -->
      <div v-if="platform === 'all' || platform === 'github'" class="section">
        <h2>🐙 GitHub Trending</h2>
        <div class="repo-grid">
          <div v-for="repo in results.github" :key="repo.full_name" class="repo-card">
            <a :href="repo.url" target="_blank" class="repo-name">{{ repo.name }}</a>
            <p class="repo-desc">{{ repo.description }}</p>
            <div class="repo-stats">
              <span>⭐ {{ repo.stars }}</span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Reddit -->
      <div v-if="platform === 'all' || platform === 'reddit'" class="section">
        <h2>🤖 Reddit</h2>
        <div class="post-list">
          <div v-for="post in results.reddit" :key="post.url" class="post-card">
            <a :href="post.url" target="_blank" class="post-title">{{ post.title }}</a>
            <div class="post-meta">
              <span>📊 {{ post.score }}</span>
              <span>💬 {{ post.comments }}</span>
              <span>📁 {{ post.subreddit }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const query = ref('')
const platform = ref('all')
const loading = ref(false)
const results = ref({ github: [], reddit: [] })

const search = async () => {
  loading.value = true
  try {
    const res = await fetch(`/api/research/github/trending`)
    const data = await res.json()
    results.value.github = data.repos || []
    
    if (query.value) {
      const redditRes = await fetch(`/api/research/reddit?q=${encodeURIComponent(query.value)}`)
      const redditData = await redditRes.json()
      results.value.reddit = redditData.posts || []
    }
  } catch (e) {
    console.error(e)
  }
  loading.value = false
}

onMounted(() => search())
</script>

<style scoped>
.research { padding: 20px; max-width: 1200px; margin: 0 auto; }
h1 { font-size: 28px; margin-bottom: 20px; }
.search-box { display: flex; gap: 10px; margin-bottom: 20px; }
.search-box input { flex: 1; padding: 12px; background: #1a1a2e; border: 1px solid #333; border-radius: 8px; color: white; }
.search-box button { padding: 12px 24px; background: #4ecdc4; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; }
.search-box select { padding: 12px; background: #1a1a2e; border: 1px solid #333; border-radius: 8px; color: white; }

.loading { text-align: center; padding: 40px; }
.spinner { width: 40px; height: 40px; border: 3px solid #333; border-top-color: #4ecdc4; border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto 15px; }
@keyframes spin { to { transform: rotate(360deg); } }

.section { margin-bottom: 30px; }
.section h2 { font-size: 20px; margin-bottom: 15px; color: #4ecdc4; }

.repo-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 15px; }
.repo-card { background: #1a1a2e; padding: 15px; border-radius: 12px; }
.repo-name { font-size: 16px; font-weight: bold; color: #4ecdc4; text-decoration: none; }
.repo-name:hover { text-decoration: underline; }
.repo-desc { font-size: 13px; color: #888; margin: 8px 0; }
.repo-stats { font-size: 12px; color: #666; }

.post-list { display: flex; flex-direction: column; gap: 10px; }
.post-card { background: #1a1a2e; padding: 15px; border-radius: 12px; }
.post-title { color: #4ecdc4; text-decoration: none; font-weight: bold; }
.post-title:hover { text-decoration: underline; }
.post-meta { display: flex; gap: 15px; margin-top: 8px; font-size: 12px; color: #666; }
</style>
