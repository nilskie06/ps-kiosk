<template>
  <div class="download-qr-container">
    <div class="kiosk-card qr-card">
      <div class="header">
        <h2>📱 Download Scanned Document</h2>
        <p>Scan the QR Code below with your mobile phone camera to download your document directly</p>
      </div>

      <div class="qr-box">
        <img :src="qrImageUrl" alt="Scan Download QR Code" class="qr-img" />
        <p class="scan-id-text">Scan ID: <strong>{{ kiosk.transactionCode || 'SCAN-88192' }}</strong></p>
      </div>

      <div class="info-notice">
        <p>💡 Tip: Link will remain active for 24 hours. Keep your paper receipt for records.</p>
      </div>

      <button class="kiosk-btn kiosk-btn-primary finish-btn" @click="finish">
        Done / Return to Home →
      </button>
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
.download-qr-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 65vh;
}
.qr-card {
  text-align: center;
  padding: 3rem 2.5rem;
  max-width: 550px;
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1.5rem;
}
.header h2 {
  font-size: 2rem;
  color: var(--accent);
  margin-bottom: 0.5rem;
}
.header p {
  color: var(--text-muted);
  font-size: 1.05rem;
}
.qr-box {
  background: #ffffff;
  padding: 1.5rem;
  border-radius: var(--radius-md);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.75rem;
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.3);
}
.qr-img {
  width: 220px;
  height: 220px;
}
.scan-id-text {
  color: #1e293b;
  font-size: 0.95rem;
}
.info-notice {
  background: var(--bg-input);
  padding: 1rem 1.25rem;
  border-radius: var(--radius-md);
  color: var(--text-muted);
  font-size: 0.95rem;
}
.finish-btn {
  width: 100%;
}
</style>
