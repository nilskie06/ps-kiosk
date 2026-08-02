<template>
  <div class="photocopy-container">
    <div class="header-section">
      <router-link to="/" class="kiosk-btn kiosk-btn-secondary back-btn">← Back</router-link>
      <h2>📋 Self-Service Document Photocopying</h2>
    </div>

    <div class="grid-layout">
      <!-- Left Panel: Copy Settings & Controls -->
      <div class="kiosk-card settings-panel">
        <h3>Photocopy Options</h3>

        <!-- Mode selector -->
        <div class="option-group">
          <label>Copy Mode</label>
          <div class="toggle-buttons">
            <button 
              class="kiosk-btn" 
              :class="copyMode === 'standard' ? 'kiosk-btn-primary' : 'kiosk-btn-secondary'"
              @click="setCopyMode('standard')">
              📄 Standard Copy
            </button>
            <button 
              class="kiosk-btn" 
              :class="copyMode === 'id_card' ? 'kiosk-btn-primary' : 'kiosk-btn-secondary'"
              @click="setCopyMode('id_card')">
              🪪 ID 2-in-1 Copy
            </button>
          </div>
        </div>

        <!-- Color Mode -->
        <div class="option-group">
          <label>Color Mode</label>
          <div class="toggle-buttons">
            <button 
              class="kiosk-btn" 
              :class="!isColor ? 'kiosk-btn-primary' : 'kiosk-btn-secondary'"
              @click="setColor(false)">
              Black & White
            </button>
            <button 
              class="kiosk-btn" 
              :class="isColor ? 'kiosk-btn-primary' : 'kiosk-btn-secondary'"
              @click="setColor(true)">
              Full Color
            </button>
          </div>
        </div>

        <!-- Print Sides -->
        <div class="option-group">
          <label>Print Sides</label>
          <div class="toggle-buttons">
            <button 
              class="kiosk-btn" 
              :class="!isDuplex ? 'kiosk-btn-primary' : 'kiosk-btn-secondary'"
              @click="setDuplex(false)">
              Single-Sided
            </button>
            <button 
              class="kiosk-btn" 
              :class="isDuplex ? 'kiosk-btn-primary' : 'kiosk-btn-secondary'"
              @click="setDuplex(true)">
              Back-to-Back (Duplex)
            </button>
          </div>
        </div>

        <!-- Copies -->
        <div class="option-group">
          <label>Number of Copies</label>
          <div class="counter-control">
            <button class="count-btn" @click="changeCopies(-1)">-</button>
            <span class="count-val">{{ copies }}</span>
            <button class="count-btn" @click="changeCopies(1)">+</button>
          </div>
        </div>

        <!-- Action Button -->
        <button 
          v-if="copyMode === 'standard'"
          class="kiosk-btn kiosk-btn-primary action-scan-btn"
          :disabled="isScanning"
          @click="startStandardCopy">
          {{ isScanning ? 'Scanning Original...' : '📷 Scan & Prepare Copy' }}
        </button>

        <div v-else class="id-scan-flow">
          <button 
            class="kiosk-btn kiosk-btn-secondary id-side-btn" 
            :disabled="isScanning"
            @click="scanIdSide('front')">
            {{ isScanning && currentSide === 'front' ? 'Scanning Front...' : '📷 Scan Front Side' }}
          </button>
          <button 
            class="kiosk-btn kiosk-btn-secondary id-side-btn" 
            :disabled="isScanning || !frontScanned"
            @click="scanIdSide('back')">
            {{ isScanning && currentSide === 'back' ? 'Scanning Back...' : '📷 Scan Back Side' }}
          </button>
          <button 
            class="kiosk-btn kiosk-btn-primary action-scan-btn" 
            :disabled="!frontScanned || !backScanned || isScanning"
            @click="mergeIdCopy">
            ✨ Merge & Prepare 2-in-1 Copy
          </button>
        </div>
      </div>

      <!-- Right Panel: Live Copy Preview & Summary -->
      <div class="kiosk-card preview-panel">
        <h3>Photocopy Live Preview</h3>

        <div v-if="previewUrl" class="preview-display">
          <img :src="previewUrl" alt="Photocopy Live Preview" class="preview-img" />
          <div class="cost-box">
            <div class="cost-row">
              <span>Total Copies Required:</span>
              <strong>{{ copies }}</strong>
            </div>
            <div class="cost-row highlight">
              <span>Total Photocopy Fee:</span>
              <span class="total-price">{{ kiosk.currencySymbol }}{{ calculatedCost.toFixed(2) }}</span>
            </div>
          </div>
          <button class="kiosk-btn kiosk-btn-success pay-btn" @click="proceedToPayment">
            Proceed to Payment & Physical Print →
          </button>
        </div>

        <div v-else class="empty-preview">
          <span class="preview-icon">📋</span>
          <p>Place original document face-down on scanner glass</p>
          <span class="hint">Tap "Scan & Prepare Copy" to generate live preview</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useKioskStore } from '../../stores/kiosk'
import { useRouter } from 'vue-router'
import api from '../../services/api'

const kiosk = useKioskStore()
const router = useRouter()

const copyMode = ref<'standard' | 'id_card'>('standard')
const isColor = ref(false)
const isDuplex = ref(false)
const copies = ref(1)

const isScanning = ref(false)
const previewUrl = ref('')
const currentSide = ref('')
const sessionId = ref('')
const frontScanned = ref(false)
const backScanned = ref(false)

onMounted(async () => {
  await kiosk.fetchPricingAndSettings()
  kiosk.serviceType = 'photocopy'
})

const setCopyMode = (mode: 'standard' | 'id_card') => {
  copyMode.value = mode
  previewUrl.value = ''
  frontScanned.value = false
  backScanned.value = false
  sessionId.value = ''
}

const setColor = (val: boolean) => {
  isColor.value = val
}

const setDuplex = (val: boolean) => {
  isDuplex.value = val
}

const changeCopies = (delta: number) => {
  if (copies.value + delta >= 1) {
    copies.value += delta
  }
}

const calculatedCost = computed(() => {
  let rate = kiosk.photocopyBwRate
  if (isColor.value) {
    rate = isDuplex.value ? kiosk.photocopyColorDuplexRate : kiosk.photocopyColorRate
  } else {
    rate = isDuplex.value ? kiosk.photocopyBwDuplexRate : kiosk.photocopyBwRate
  }
  return parseFloat((copies.value * rate).toFixed(2))
})

const startStandardCopy = async () => {
  isScanning.value = true
  try {
    const formData = new FormData()
    formData.append('dpi', '300')
    formData.append('color', isColor.value ? 'true' : 'false')
    formData.append('amount', calculatedCost.value.toString())

    const res = await api.post('/scanner/scan', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    if (res.data.success) {
      previewUrl.value = res.data.preview_url
      kiosk.transactionCode = res.data.scan_id
    }
  } catch (err) {
    console.error('Failed to scan document for photocopy', err)
  } finally {
    isScanning.value = false
  }
}

const scanIdSide = async (side: 'front' | 'back') => {
  isScanning.value = true
  currentSide.value = side
  try {
    const formData = new FormData()
    formData.append('side', side)
    if (sessionId.value) {
      formData.append('session_id', sessionId.value)
    }

    const res = await api.post('/scanner/scan-id-side', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    if (res.data.success) {
      sessionId.value = res.data.session_id
      if (side === 'front') {
        frontScanned.value = true
      } else {
        backScanned.value = true
      }
      previewUrl.value = res.data.preview_url
    }
  } catch (err) {
    console.error(`Failed to scan ${side} side for ID photocopy`, err)
  } finally {
    isScanning.value = false
    currentSide.value = ''
  }
}

const mergeIdCopy = async () => {
  if (!sessionId.value) return
  isScanning.value = true
  try {
    const formData = new FormData()
    formData.append('session_id', sessionId.value)
    formData.append('amount', calculatedCost.value.toString())

    const res = await api.post('/scanner/merge-id', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    if (res.data.success) {
      previewUrl.value = res.data.preview_url
      kiosk.transactionCode = res.data.scan_id
    }
  } catch (err) {
    console.error('Failed to merge ID card sides for photocopy', err)
  } finally {
    isScanning.value = false
  }
}

const proceedToPayment = () => {
  kiosk.serviceType = 'print'
  kiosk.isColor = isColor.value
  kiosk.isDuplex = isDuplex.value
  kiosk.copies = copies.value
  kiosk.calculatedCost = calculatedCost.value
  router.push('/payment')
}
</script>

<style scoped>
.photocopy-container {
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
.grid-layout {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 2.5rem;
}
.settings-panel h3, .preview-panel h3 {
  font-size: 1.4rem;
  color: var(--accent);
  margin-bottom: 1.5rem;
}
.option-group {
  margin-bottom: 1.5rem;
}
.option-group label {
  display: block;
  font-size: 1.05rem;
  color: var(--text-muted);
  margin-bottom: 0.65rem;
}
.toggle-buttons {
  display: flex;
  gap: 1rem;
}
.toggle-buttons .kiosk-btn {
  flex: 1;
  padding: 0.85rem 1rem;
  font-size: 1rem;
}
.counter-control {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}
.count-btn {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-md);
  background: var(--bg-input);
  border: 1px solid var(--border);
  color: white;
  font-size: 1.4rem;
  cursor: pointer;
}
.count-val {
  font-size: 1.6rem;
  font-weight: 700;
}
.action-scan-btn {
  width: 100%;
  padding: 1.15rem;
  font-size: 1.15rem;
  margin-top: 1rem;
}
.id-scan-flow {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
  margin-top: 1rem;
}
.id-side-btn {
  padding: 0.85rem;
  font-size: 1rem;
}
.preview-display {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}
.preview-img {
  width: 100%;
  max-height: 400px;
  object-fit: contain;
  border-radius: var(--radius-md);
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.4);
  background: #fff;
}
.cost-box {
  background: var(--bg-input);
  padding: 1.25rem;
  border-radius: var(--radius-md);
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}
.cost-row {
  display: flex;
  justify-content: space-between;
  font-size: 1.05rem;
}
.total-price {
  font-size: 2rem;
  font-weight: 800;
  color: var(--success);
}
.pay-btn {
  width: 100%;
  padding: 1.15rem;
}
.empty-preview {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 380px;
  color: var(--text-muted);
  gap: 1rem;
  border: 2px dashed var(--border);
  border-radius: var(--radius-md);
  padding: 2rem;
  text-align: center;
}
.preview-icon {
  font-size: 4rem;
}

@media (max-width: 900px) {
  .grid-layout {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }
  .toggle-buttons {
    flex-direction: column;
  }
}
</style>
