<template>
  <div class="center-stage">
    <div class="kiosk-card page qr-card">
      <div>
        <h2>Download your scan</h2>
        <p class="muted">Point your phone camera at the QR code</p>
      </div>

      <div class="qr-box">
        <img :src="qrImageUrl" alt="Scan Download QR Code" class="qr-img" />
      </div>
      <p class="muted">Scan ID <strong>{{ kiosk.transactionCode || 'SCAN-88192' }}</strong></p>

      <p class="notice">This link is active for 24 hours. Keep your paper receipt for your records.</p>

      <button class="kiosk-btn kiosk-btn-primary kiosk-btn-lg btn-block" @click="finish">Done — return home</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useKioskStore } from '../../stores/kiosk'
import { useRouter } from 'vue-router'

const kiosk = useKioskStore()
const router = useRouter()

const qrImageUrl = computed(() => {
  const id = kiosk.transactionCode || 'SCAN-88192'
  return `/api/scanner/qr/${id}`
})

const finish = () => {
  kiosk.resetWorkflow()
  router.push('/')
}
</script>

<style scoped>
.qr-card { align-items: center; width: 100%; max-width: 480px; padding: 2.5rem; text-align: center; gap: 1.25rem; }
h2 { font-size: 1.6rem; margin-bottom: 0.25rem; }
.qr-box { padding: 1.25rem; border: 1px solid var(--border); border-radius: var(--radius-lg); box-shadow: var(--shadow-md); }
.qr-img { display: block; width: 220px; height: 220px; }
.notice {
  width: 100%;
  padding: 0.85rem 1rem;
  background: var(--primary-soft);
  border-radius: var(--radius-md);
  color: var(--text-body);
  font-size: 0.9rem;
}
</style>
