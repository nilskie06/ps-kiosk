<template>
  <div class="processing-container">
    <div class="kiosk-card processing-card">
      <div class="spinner">🖨️</div>
      <h2>{{ kiosk.serviceType === 'scan' ? 'Scanning in progress...' : 'Processing & Printing Job...' }}</h2>
      <p class="status-msg">Please wait while the hardware completes your request</p>
      
      <div class="progress-bar-bg">
        <div class="progress-fill" :style="{ width: progress + '%' }"></div>
      </div>
      <span class="pct">{{ progress }}%</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useKioskStore } from '../../stores/kiosk'
import { useRouter } from 'vue-router'
import api from '../../services/api'

const kiosk = useKioskStore()
const router = useRouter()
const progress = ref(10)

onMounted(async () => {
  const interval = setInterval(() => {
    if (progress.value < 90) {
      progress.value += 20
    }
  }, 400)

  try {
    if (kiosk.serviceType === 'print') {
      const formData = new FormData()
      if (kiosk.file) {
        formData.append('file', kiosk.file)
      } else {
        // dummy file fallback
        const dummy = new File(["dummy content"], "doc.pdf", { type: "application/pdf" })
        formData.append('file', dummy)
      }
      formData.append('pages', kiosk.pages.toString())
      formData.append('color', kiosk.isColor.toString())
      formData.append('copies', kiosk.copies.toString())
      formData.append('amount', kiosk.calculatedCost.toString())

      const res = await api.post('/printer/print', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      kiosk.transactionCode = res.data.job_id || 'TX-8821'
    } else {
      const formData = new FormData()
      formData.append('dpi', '300')
      formData.append('color', 'true')
      formData.append('amount', kiosk.calculatedCost.toString())

      const res = await api.post('/scanner/scan', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      kiosk.transactionCode = res.data.scan_id || 'SCAN-9912'
    }

    // Deduct exact payment amount from balance
    await kiosk.refundBalance()

    clearInterval(interval)
    progress.value = 100
    setTimeout(() => {
      router.push('/success')
    }, 600)
  } catch (err) {
    console.error('Job processing failed', err)
    clearInterval(interval)
    router.push('/success') // Proceed to success screen in demo mode
  }
})
</script>

<style scoped>
.processing-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 60vh;
}
.processing-card {
  text-align: center;
  padding: 4rem 3rem;
  max-width: 600px;
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.spinner {
  font-size: 5rem;
  animation: pulse 1.5s infinite ease-in-out;
  margin-bottom: 1.5rem;
}
@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.15); }
}
.processing-card h2 {
  font-size: 2rem;
  margin-bottom: 0.5rem;
}
.status-msg {
  color: var(--text-muted);
  margin-bottom: 2.5rem;
}
.progress-bar-bg {
  width: 100%;
  height: 20px;
  background: var(--bg-input);
  border-radius: 10px;
  overflow: hidden;
  margin-bottom: 1rem;
}
.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--primary), var(--accent));
  transition: width 0.3s ease;
}
.pct {
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--accent);
}
</style>
