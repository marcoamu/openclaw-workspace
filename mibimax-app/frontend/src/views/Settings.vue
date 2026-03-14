<template>
  <div class="view">
    <h1>⚙️ Configuración</h1>
    <div class="section">
      <h2>API Keys</h2>
      <div class="field">
        <label>MiniMax API Key</label>
        <input v-model="keys.minimax" type="password" class="input">
      </div>
      <div class="field">
        <label>GitHub Token</label>
        <input v-model="keys.github" type="password" class="input">
      </div>
      <div class="field">
        <label>Anthropic API Key</label>
        <input v-model="keys.anthropic" type="password" class="input">
      </div>
    </div>
    <button @click="save" class="btn">💾 Guardar</button>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const keys = ref({
  minimax: '',
  github: '',
  anthropic: ''
})

const save = () => alert('Configuración guardada')
</script>

<style scoped>
.view { padding: 20px; }
.section { background: #1e293b; padding: 24px; border-radius: 16px; margin: 20px 0; }
.section h2 { color: #64748b; font-size: 14px; margin-bottom: 16px; }
.field { margin-bottom: 16px; }
.field label { display: block; color: #94a3b8; margin-bottom: 8px; }
.input { width: 100%; background: #0f172a; border: 1px solid #334155; border-radius: 8px; padding: 12px; color: white; }
.btn { background: #8b5cf6; color: white; border: none; padding: 12px 24px; border-radius: 8px; cursor: pointer; }
</style>
