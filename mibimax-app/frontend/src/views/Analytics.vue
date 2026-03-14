<template>
  <div class="view">
    <h1>📊 Analytics</h1>
    <div class="grid">
      <div class="stat-card">
        <div class="label">Total Visitas</div>
        <div class="value">12,345</div>
      </div>
      <div class="stat-card">
        <div class="label">Usuarios</div>
        <div class="value">2,567</div>
      </div>
      <div class="stat-card">
        <div class="label">Sesiones</div>
        <div class="value">5,432</div>
      </div>
      <div class="stat-card">
        <div class="label">Tiempo promedio</div>
        <div class="value">4:32</div>
      </div>
    </div>
  </div>
</template>

<script setup>
</script>

<style scoped>
.view { padding: 20px; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-top: 24px; }
.stat-card { background: #1e293b; padding: 24px; border-radius: 16px; }
.label { color: #64748b; font-size: 14px; }
.value { font-size: 32px; font-weight: bold; margin-top: 8px; color: #8b5cf6; }
</style>
