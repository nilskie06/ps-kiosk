<template>
  <div class="payment-container">
    <div class="header-section">
      <button class="kiosk-btn kiosk-btn-secondary back-btn" @click="cancelPayment">← Cancel & Refund</button>
      <h2>Coin Payment Station</h2>
    </div>

    <div class="payment-grid">
      <!-- Balance & Payment Status -->
      <div class="kiosk-card balance-card">
        <h3>Insert Coins</h3>
        <p class="subtitle">Accepted Coins: {{ kiosk.currencySymbol }}1.00, {{ kiosk.currencySymbol }}5.00, {{ kiosk.currencySymbol }}10.00, {{ kiosk.currencySymbol }}20.00</p>

        <div class="display-box">
          <div class="display-row">
            <span>Required Amount:</span>
            <span class="val required">{{ kiosk.currencySymbol }}{{ kiosk.calculatedCost.toFixed(2) }}</span>
          </div>
          <div class="display-row">
            <span>Current Inserted Balance:</span>
            <span class="val balance">{{ kiosk.currencySymbol }}{{ kiosk.currentBalance.toFixed(2) }}</span>
          </div>
          <div class="display-row">
            <span>Remaining Due:</span>
            <span class="val remaining">{{ kiosk.currencySymbol }}{{ Math.max(0, kiosk.calculatedCost - kiosk.currentBalance).toFixed(2) }}</span>
          </div>
        </div>

        <button 
          class="kiosk-btn kiosk-btn-success pay-now-btn"
          :disabled="kiosk.currentBalance < kiosk.calculatedCost"
          @click="startProcessing">
          {{ kiosk.currentBalance >= kiosk.calculatedCost ? 'Confirm & Process Job →' : 'Insert Coins Below to Continue' }}
        </button>
      </div>

      <!-- Simulated Coin Slot for Testing Kiosk -->
      <div class="kiosk-card simulator-card">
        <h3>🪙 Coin Slot (Hardware Simulator)</h3>
        <p class="hint">Tap a coin button below to simulate inserting coins into the kiosk acceptor:</p>
        
        <div class="coin-buttons">
          <button class="coin-btn" @click="insertCoin(1.00)">+{{ kiosk.currencySymbol }}1.00</button>
          <button class="coin-btn" @click="insertCoin(5.00)">+{{ kiosk.currencySymbol }}5.00</button>
          <button class="coin-btn coin-large" @click="insertCoin(10.00)">+{{ kiosk.currencySymbol }}10.00</button>
          <button class="coin-btn coin-large" @click="insertCoin(20.00)">+{{ kiosk.currencySymbol }}20.00</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useKioskStore } from '../../stores/kiosk'
import { useRouter } from 'vue-router'

const kiosk = useKioskStore()
const router = useRouter()

onMounted(async () => {
  await kiosk.fetchPricingAndSettings()
  await kiosk.fetchPaymentStatus()
})

const insertCoin = (val: number) => {
  kiosk.insertMockCoin(val)
}

const cancelPayment = async () => {
  await kiosk.refundBalance()
  router.push('/')
}

const startProcessing = () => {
  router.push('/printing')
}
</script>

<style scoped>
.payment-container {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}
.header-section {
  display: flex;
  align-items: center;
  gap: 2rem;
}
.back-btn {
  padding: 0.75rem 1.5rem;
  font-size: 1rem;
}
.payment-grid {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 2.5rem;
}
.balance-card h3, .simulator-card h3 {
  font-size: 1.6rem;
  color: var(--accent);
}
.subtitle, .hint {
  color: var(--text-muted);
  margin: 0.5rem 0 1.5rem;
}
.display-box {
  background: var(--bg-input);
  border-radius: var(--radius-md);
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  margin-bottom: 2rem;
}
.display-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 1.2rem;
}
.val {
  font-weight: 800;
  font-size: 1.8rem;
}
.val.required { color: var(--warning); }
.val.balance { color: var(--accent); }
.val.remaining { color: var(--danger); }
.pay-now-btn {
  width: 100%;
}
.coin-buttons {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1.25rem;
}
.coin-btn {
  padding: 1.5rem;
  font-size: 1.4rem;
  font-weight: 800;
  border-radius: 50%;
  aspect-ratio: 1;
  border: 3px solid var(--accent);
  background: radial-gradient(circle, #334155 0%, #1e293b 100%);
  color: #fff;
  cursor: pointer;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.5);
  transition: transform 0.15s;
}
.coin-btn:active {
  transform: scale(0.92);
}
.coin-large {
  border-color: var(--warning);
  color: var(--warning);
}
</style>
