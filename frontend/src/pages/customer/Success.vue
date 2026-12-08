<template>
  <div class="center-stage">
    <div class="kiosk-card page success-card">
      <div class="check"><Icon name="check" :size="44" :stroke="2.5" /></div>
      <div>
        <h2>Transaction complete</h2>
        <p class="muted">Please collect your documents and any change from the tray below</p>
      </div>

      <div class="receipt detail-list">
        <div class="detail-row">
          <span>Transaction ID</span>
          <strong>{{ kiosk.transactionCode || 'TX-9481A' }}</strong>
        </div>
        <div class="detail-row">
          <span>Service</span>
          <strong>{{ kiosk.serviceType === 'scan' ? 'Document scan' : kiosk.serviceType === 'photocopy' ? 'Photocopy' : 'Print job' }}</strong>
        </div>
        <div class="detail-row">
          <span>Amount paid</span>
          <strong>{{ kiosk.currencySymbol }}{{ kiosk.calculatedCost.toFixed(2) }}</strong>
        </div>
      </div>

      <div class="actions">
        <template v-if="kiosk.serviceType === 'scan'">
          <button class="kiosk-btn kiosk-btn-secondary" @click="printScannedDoc">
            <Icon name="printer" /> Print scanned document
          </button>
          <button class="kiosk-btn kiosk-btn-secondary" @click="goToQr">
            <Icon name="phone" /> Download via QR code
          </button>
        </template>
        <button class="kiosk-btn kiosk-btn-primary kiosk-btn-lg" @click="finish">Done — return home</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useKioskStore } from '../../stores/kiosk'
import { useRouter } from 'vue-router'
import { showError } from '../../utils/swal'

const kiosk = useKioskStore()
const router = useRouter()

const printScannedDoc = async () => {
  kiosk.serviceType = 'print'
  try {
    await kiosk.useScannedPage(kiosk.transactionCode)
  } catch (err) {
    console.error('Failed to load the scanned page', err)
    showError('Scan not available', 'Please scan your document again.')
    return
  }
  router.push('/preview')
}

const goToQr = () => {
  router.push('/download-qr')
}

const finish = () => {
  kiosk.resetWorkflow()
  router.push('/')
}
</script>

<style scoped>
.success-card { align-items: center; width: 100%; max-width: 520px; padding: 2.5rem; text-align: center; }
.check {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 88px;
  height: 88px;
  border-radius: 50%;
  background: var(--success-soft);
  color: var(--success);
}
h2 { font-size: 1.75rem; margin-bottom: 0.25rem; }
.receipt {
  width: 100%;
  padding: 0.25rem 1.25rem;
  text-align: left;
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
}
.actions { display: flex; flex-direction: column; gap: 0.75rem; width: 100%; }
</style>
