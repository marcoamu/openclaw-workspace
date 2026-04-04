<template>
  <div class="skeleton" :class="variant" :style="{ width, height }">
    <div class="skeleton-shimmer"></div>
  </div>
</template>

<script setup>
defineProps({
  width: { type: String, default: '100%' },
  height: { type: String, default: '20px' },
  variant: { type: String, default: 'text' }
})
</script>

<style scoped>
.skeleton {
  background: var(--bg-secondary, #2a2a3e);
  border-radius: 4px;
  overflow: hidden;
  position: relative;
}
.skeleton-shimmer {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
  animation: shimmer 1.5s infinite;
}
@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}
</style>
