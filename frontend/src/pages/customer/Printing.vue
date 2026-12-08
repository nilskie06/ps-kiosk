<template>
  <div class="center-stage">
    <div v-if="errorMsg" class="kiosk-card status-card" role="alert">
      <div class="fail-mark"><Icon name="alert" :size="40" /></div>
      <h2>{{ kiosk.serviceType === 'scan' ? 'Scan failed' : 'Printing failed' }}</h2>
      <p class="muted">{{ errorMsg }}</p>
      <p class="balance">
        Your {{ kiosk.currencySymbol }}{{ kiosk.currentBalance.toFixed(2) }} is still in the machine.
      </p>
      <div class="actions">
        <button class="kiosk-btn kiosk-btn-primary kiosk-btn-lg" @click="runJob">
          <Icon name="refresh" /> Try again
        </button>
        <button class="kiosk-btn kiosk-btn-secondary" @click="cancelAndRefund">Cancel &amp; refund</button>
      </div>
    </div>

    <div v-else class="kiosk-card status-card">
      <div class="ring">
        <Icon :name="kiosk.serviceType === 'scan' ? 'scan' : 'printer'" :size="40" />
      </div>
      <h2>{{ kiosk.serviceType === 'scan' ? 'Scanning your document' : 'Printing your job' }}</h2>
      <p class="muted">Please wait while the machine completes your request</p>

      <div class="meter">
        <span :style="{ width: progress + '%' }"></span>
      </div>
      <strong class="pct">{{ progress }}%</strong>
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
const errorMsg = ref('')

const runJob = async () => {
  errorMsg.value = ''
  progress.value = 10
  const interval = setInterval(() => {
    if (progress.value < 90) {
      progress.value += 20
    }
  }, 400)

  try {
    if (kiosk.serviceType === 'print' || kiosk.serviceType === 'photocopy') {
      const formData = new FormData()
      // Never print a stand-in: the customer is paying for their own document
      if (!kiosk.file) throw new Error('No document to print')
      formData.append('file', kiosk.file)
      formData.append('pages', kiosk.pages.toString())
      formData.append('color', kiosk.isColor.toString())
      formData.append('copies', kiosk.copies.toString())
      formData.append('amount', kiosk.calculatedCost.toString())

      const res = await api.post('/printer/print', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 150000 + 10000 * kiosk.pages * kiosk.copies // longer than the server's own print timeout
      })
      if (!res.data.success) throw new Error(res.data.message)
      kiosk.transactionCode = res.data.job_id
    } else {
      const formData = new FormData()
      formData.append('dpi', '300')
      formData.append('color', 'true')
      formData.append('amount', kiosk.calculatedCost.toString())

      const res = await api.post('/scanner/scan', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 90000
      })
      if (!res.data.success) throw new Error(res.data.message)
      kiosk.transactionCode = res.data.scan_id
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
    // The balance is deliberately kept so the customer can retry or be refunded
    errorMsg.value = 'We could not complete your job. Try again, or cancel and ask staff for help.'
  }
}

const cancelAndRefund = async () => {
  await kiosk.refundBalance()
  kiosk.resetWorkflow()
  router.push('/')
}

onMounted(runJob)
</script>

<style scoped>
.status-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  width: 100%;
  max-width: 520px;
  padding: 3rem 2.5rem;
  text-align: center;
}
.ring {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 96px;
  height: 96px;
  margin-bottom: 1rem;
  border-radius: 50%;
  background: var(--primary-soft);
  color: var(--primary-text);
  animation: halo 1.6s ease-out infinite;
}
@keyframes halo {
  from { box-shadow: 0 0 0 0 rgba(255, 122, 26, 0.35); }
  to { box-shadow: 0 0 0 22px rgba(255, 122, 26, 0); }
}
.meter { margin-top: 2rem; }
.pct { color: var(--primary-text); font-variant-numeric: tabular-nums; }
.fail-mark {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 96px;
  height: 96px;
  margin-bottom: 1rem;
  border-radius: 50%;
  background: var(--danger-soft);
  color: var(--danger);
}
.balance { margin-top: 0.75rem; font-weight: 600; }
.actions { display: flex; flex-direction: column; gap: 0.75rem; width: 100%; margin-top: 1.5rem; }
</style>
