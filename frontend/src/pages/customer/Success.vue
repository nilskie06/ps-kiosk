<template>
  <div class="success-container">
    <div class="kiosk-card success-card">
      <div class="check-icon">✅</div>
      <h2>Transaction Completed!</h2>
      <p class="desc">Please collect your documents and any change from the tray below.</p>

      <div class="receipt-box">
        <div class="receipt-row">
          <span>Transaction ID:</span>
          <strong>{{ kiosk.transactionCode || 'TX-9481A' }}</strong>
        </div>
        <div class="receipt-row">
          <span>Service:</span>
          <strong>{{ kiosk.serviceType === 'scan' ? 'Document Scan' : 'Print Job' }}</strong>
        </div>
        <div class="receipt-row">
          <span>Amount Paid:</span>
          <strong>{{ kiosk.currencySymbol }}{{ kiosk.calculatedCost.toFixed(2) }}</strong>
        </div>
      </div>

      <div class="action-buttons">
        <template v-if="kiosk.serviceType === 'scan'">
          <button class="kiosk-btn kiosk-btn-secondary print-btn" @click="printScannedDoc">
            🖨️ Print Scanned Document Now
          </button>
          <button class="kiosk-btn kiosk-btn-secondary qr-btn" @click="goToQr">
            📱 Download via Mobile QR Code
          </button>
        </template>
        <button class="kiosk-btn kiosk-btn-primary finish-btn" @click="finish">
          Done / Return to Home
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useKioskStore } from '../../stores/kiosk'
import { useRouter } from 'vue-router'

const kiosk = useKioskStore()
const router = useRouter()

const printScannedDoc = () => {
  kiosk.serviceType = 'print'
  kiosk.fileName = `Scanned_Doc_${kiosk.transactionCode || 'SCAN-01'}.pdf`
  kiosk.pages = 1
  kiosk.calculateTotalCost()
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
.success-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 60vh;
}
.success-card {
  text-align: center;
  padding: 4rem 3rem;
  max-width: 600px;
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.check-icon {
  font-size: 5rem;
  margin-bottom: 1.5rem;
}
.success-card h2 {
  font-size: 2.2rem;
  color: var(--success);
  margin-bottom: 0.5rem;
}
.desc {
  color: var(--text-muted);
  font-size: 1.1rem;
  margin-bottom: 2rem;
}
.receipt-box {
  background: var(--bg-input);
  border-radius: var(--radius-md);
  padding: 1.5rem;
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-bottom: 2.5rem;
  text-align: left;
}
.receipt-row {
  display: flex;
  justify-content: space-between;
  font-size: 1.1rem;
}
.action-buttons {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  width: 100%;
}
.action-buttons .kiosk-btn {
  width: 100%;
  padding: 1.1rem 1.25rem;
  font-size: 1.05rem;
  text-align: center;
  justify-content: center;
}

@media (max-width: 640px) {
  .success-card {
    padding: 2rem 1.25rem;
  }
  .check-icon {
    font-size: 3.5rem;
    margin-bottom: 1rem;
  }
  .success-card h2 {
    font-size: 1.75rem;
  }
  .desc {
    font-size: 0.95rem;
    margin-bottom: 1.5rem;
  }
  .receipt-box {
    padding: 1.1rem;
    gap: 0.75rem;
    margin-bottom: 1.75rem;
  }
  .receipt-row {
    font-size: 0.95rem;
  }
  .action-buttons .kiosk-btn {
    padding: 1rem 1rem;
    font-size: 0.95rem;
  }
}
</style>
