<template>
  <div class="kiosk-shell">
    <ContourBackground />

    <!-- Main Dynamic Content -->
    <main class="kiosk-body">
      <router-view />
    </main>

    <!-- Footer Status / Help bar -->
    <footer class="kiosk-footer">
      <span class="dot"></span>
      <p>Touchscreen Self-Service Terminal · Insert exact coins or use supported payment</p>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { onMounted, onBeforeUnmount } from 'vue'
import ContourBackground from '../components/ContourBackground.vue'

// On <html> so that pop-ups and full-screen overlays get the same colours
onMounted(() => document.documentElement.classList.add('theme-kiosk'))
onBeforeUnmount(() => document.documentElement.classList.remove('theme-kiosk'))
</script>

<style scoped>
.kiosk-shell {
  isolation: isolate; /* keeps the animation above this background, behind the content */
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  min-height: 100dvh;
  background: #f4f4ed;
}
.kiosk-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 2.5rem 2rem;
  max-width: 1160px;
  margin: 0 auto;
  width: 100%;
}
.kiosk-footer {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 0.6rem;
  text-align: center;
  padding: 1rem;
  color: var(--text-muted);
  font-size: 0.85rem;
  border-top: 1px solid var(--border);
}
.dot {
  width: 8px;
  height: 8px;
  flex-shrink: 0;
  border-radius: 50%;
  background: var(--success);
  box-shadow: 0 0 0 4px var(--success-soft);
}
@media (max-width: 900px) {
  .kiosk-body { padding: 1.5rem 1.25rem; }
}
@media (max-width: 640px) {
  .kiosk-body { padding: 1rem; }
  .kiosk-footer { font-size: 0.75rem; padding: 0.75rem 1rem; }
  .dot { display: none; }
}
/* Notches and home indicators */
.kiosk-shell { padding-top: env(safe-area-inset-top); padding-inline: env(safe-area-inset-left) env(safe-area-inset-right); }
.kiosk-footer { padding-bottom: calc(0.75rem + env(safe-area-inset-bottom)); }
</style>
