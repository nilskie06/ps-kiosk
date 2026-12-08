<template>
  <div class="page">
    <div class="page-header with-back">
      <button class="kiosk-btn kiosk-btn-ghost back-btn" @click="cancelPayment"><Icon name="arrow-left" /> Cancel &amp; refund</button>
      <div>
        <h1>Payment</h1>
        <p>Accepted coins: {{ kiosk.currencySymbol }}1, {{ kiosk.currencySymbol }}5, {{ kiosk.currencySymbol }}10, {{ kiosk.currencySymbol }}20</p>
      </div>
    </div>

    <div class="split">
      <!-- Balance & Payment Status -->
      <div class="kiosk-card">
        <div class="due">
          <span>Amount due</span>
          <strong>{{ kiosk.currencySymbol }}{{ kiosk.calculatedCost.toFixed(2) }}</strong>
        </div>

        <div class="meter success">
          <span :style="{ width: paymentPercent + '%' }"></span>
        </div>
        <p class="muted progress-label">{{ paymentPercent >= 100 ? 'Fully paid' : paymentPercent.toFixed(0) + '% inserted' }}</p>

        <div class="detail-list">
          <div class="detail-row">
            <span>Inserted</span>
            <strong>{{ kiosk.currencySymbol }}{{ kiosk.currentBalance.toFixed(2) }}</strong>
          </div>
          <div class="detail-row">
            <span>Remaining</span>
            <strong>{{ kiosk.currencySymbol }}{{ Math.max(0, kiosk.calculatedCost - kiosk.currentBalance).toFixed(2) }}</strong>
          </div>
        </div>

        <button
          class="kiosk-btn kiosk-btn-success kiosk-btn-lg btn-block pay-now"
          :class="{ 'is-loading': isProcessing }"
          :disabled="kiosk.currentBalance < kiosk.calculatedCost || isProcessing"
          @click="startProcessing">
          {{ isProcessing ? '' : (kiosk.currentBalance >= kiosk.calculatedCost ? 'Confirm & process job' : 'Insert coins to continue') }}
        </button>
      </div>

      <!-- Coin Slot Simulator -->
      <div class="kiosk-card">
        <div class="card-head">
          <h3 class="card-title">Coin slot</h3>
          <span class="badge badge-warning">Simulator</span>
        </div>
        <p class="muted">Tap a coin to simulate inserting it</p>

        <div class="coins">
          <button class="coin" @click="insertCoin(1.00)" :class="{ drop: animatingCoin === 1 }">{{ kiosk.currencySymbol }}1</button>
          <button class="coin" @click="insertCoin(5.00)" :class="{ drop: animatingCoin === 5 }">{{ kiosk.currencySymbol }}5</button>
          <button class="coin gold" @click="insertCoin(10.00)" :class="{ drop: animatingCoin === 10 }">{{ kiosk.currencySymbol }}10</button>
          <button class="coin gold" @click="insertCoin(20.00)" :class="{ drop: animatingCoin === 20 }">{{ kiosk.currencySymbol }}20</button>
        </div>

        <button class="kiosk-btn kiosk-btn-secondary btn-block" @click="insertExact">
          <Icon name="coins" /> Insert exact amount
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useKioskStore } from '../../stores/kiosk'
import { useRouter } from 'vue-router'

const kiosk = useKioskStore()
const router = useRouter()
const isProcessing = ref(false)
const animatingCoin = ref<number | null>(null)

onMounted(async () => {
  await kiosk.fetchPricingAndSettings()
  await kiosk.fetchPaymentStatus()
})

const paymentPercent = computed(() => {
  if (kiosk.calculatedCost <= 0) return 0
  return Math.min(100, (kiosk.currentBalance / kiosk.calculatedCost) * 100)
})

const insertCoin = (val: number) => {
  animatingCoin.value = val
  kiosk.insertMockCoin(val)
  setTimeout(() => { animatingCoin.value = null }, 400)
}

const insertExact = () => {
  const remaining = Math.max(0, kiosk.calculatedCost - kiosk.currentBalance)
  if (remaining > 0) {
    kiosk.insertMockCoin(remaining)
  }
}

const cancelPayment = async () => {
  await kiosk.refundBalance()
  router.push('/')
}

const startProcessing = async () => {
  isProcessing.value = true
  router.push('/printing')
}
</script>

<style scoped>
.due { text-align: center; padding: 0.5rem 0 1.5rem; }
.due span { display: block; color: var(--text-muted); font-weight: 600; }
.due strong { font-size: 3.5rem; font-weight: 800; font-variant-numeric: tabular-nums; }
.progress-label { margin: 0.5rem 0 0.75rem; text-align: right; }
.pay-now { margin-top: 1.25rem; }

.coins {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 130px));
  justify-content: center;
  gap: 1.25rem;
  margin: 1.5rem 0;
}
.coin {
  aspect-ratio: 1;
  border-radius: 50%;
  border: 1px solid var(--border-strong);
  background: linear-gradient(145deg, #fff, #e6eaf1);
  box-shadow: var(--shadow-md), inset 0 0 0 7px #fff, inset 0 0 0 8px var(--border);
  color: var(--text-main);
  font: 800 1.4rem var(--font-family);
  cursor: pointer;
  transition: transform var(--transition), box-shadow var(--transition);
}
.coin.gold {
  background: linear-gradient(145deg, #fff8e6, #f6e2ae);
  border-color: #e6cc8a;
  color: #7a5200;
}
.coin:hover { transform: translateY(-2px); }
.coin:active { transform: scale(0.94); }
.drop { animation: drop 0.4s ease-out; }
@keyframes drop {
  40% { transform: scale(0.9); }
  70% { transform: scale(1.05); }
}
</style>
