<template>
  <div class="view">
    <h1>📰 Newsletter</h1>
    <div class="actions">
      <button @click="createNew" class="btn">➕ Nuevo Newsletter</button>
    </div>
    <div class="newsletters">
      <div v-for="n in newsletters" :key="n.id" class="item">
        <div class="date">{{ n.date }}</div>
        <div class="title">{{ n.title }}</div>
        <button @click="preview(n)" class="btn-sm">Ver</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const newsletters = ref([
  { id: 1, date: '2026-03-08', title: 'Newsletter #1' },
  { id: 2, date: '2026-03-01', title: 'Newsletter #2' }
])

const createNew = () => alert('Crear newsletter')
const preview = (n) => alert('Preview: ' + n.title)
</script>

<style scoped>
.view { padding: 20px; }
.actions { margin: 20px 0; }
.btn { background: #8b5cf6; color: white; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; }
.newsletters { display: flex; flex-direction: column; gap: 12px; }
.item { background: #1e293b; padding: 16px; border-radius: 12px; display: flex; align-items: center; gap: 16px; }
.date { color: #64748b; }
.title { flex: 1; }
.btn-sm { background: #334155; color: white; border: none; padding: 6px 12px; border-radius: 6px; cursor: pointer; }
</style>
