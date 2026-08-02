<template>
  <div class="scan-container">
    <div class="header-section">
      <router-link to="/" class="kiosk-btn kiosk-btn-secondary back-btn">← Back</router-link>
      <h2>Document & ID Card Scanner</h2>
    </div>

    <!-- Mode Selector Bar -->
    <div class="mode-tabs">
      <button 
        class="mode-btn" 
        :class="{ active: scanMode === 'document' }"
        @click="setMode('document')">
        📄 Standard Document Scan
      </button>
      <button 
        class="mode-btn" 
        :class="{ active: scanMode === 'id_card' }"
        @click="setMode('id_card')">
        🪪 ID Card Copy (Front & Back 2-in-1)
      </button>
    </div>

    <div class="grid-layout">
      <!-- Left Panel: Scanner Controls -->
      <div class="kiosk-card scan-instructions">
        <!-- Standard Document Mode Instructions -->
        <template v-if="scanMode === 'document'">
          <h3>Standard Document Scan</h3>
          <ol class="steps-list">
            <li>Lift the scanner glass lid.</li>
            <li>Place your document face down aligned to top-left corner.</li>
            <li>Close lid and tap <strong>Start Scan</strong> below.</li>
          </ol>

          <button 
            class="kiosk-btn kiosk-btn-primary scan-btn" 
            :disabled="isScanning" 
            @click="startStandardScan">
            {{ isScanning ? 'Scanning Page...' : `📷 Start Scan (${kiosk.currencySymbol}${kiosk.scanRate.toFixed(2)})` }}
          </button>
        </template>

        <!-- ID Card Mode Instructions -->
        <template v-else>
          <h3>ID Card 2-in-1 Copy</h3>
          <p class="id-subtitle">Scans Front and Back sides onto 1 single page</p>

          <div class="id-steps">
            <div class="id-step-box" :class="{ active: idStep === 1, done: frontScanned }">
              <span class="step-num">1</span>
              <div>
                <h4>Place Front Side of ID</h4>
                <p>Align face down on scanner glass</p>
                <button 
                  class="kiosk-btn kiosk-btn-secondary mini-btn" 
                  :disabled="isScanning"
                  @click="scanIdSide('front')">
                  {{ isScanning && currentSide === 'front' ? 'Scanning Front...' : '📷 Scan Front Side' }}
                </button>
              </div>
            </div>

            <div class="id-step-box" :class="{ active: idStep === 2, done: backScanned }">
              <span class="step-num">2</span>
              <div>
                <h4>Flip & Place Back Side of ID</h4>
                <p>Flip ID card over on glass</p>
                <button 
                  class="kiosk-btn kiosk-btn-secondary mini-btn" 
                  :disabled="isScanning || !frontScanned"
                  @click="scanIdSide('back')">
                  {{ isScanning && currentSide === 'back' ? 'Scanning Back...' : '📷 Scan Back Side' }}
                </button>
              </div>
            </div>
          </div>

          <button 
            class="kiosk-btn kiosk-btn-primary scan-btn" 
            :disabled="!frontScanned || !backScanned || isScanning"
            @click="mergeIdCard">
            {{ isScanning ? 'Merging Both Sides...' : `✨ Merge & Generate Single Page (${kiosk.currencySymbol}${kiosk.scanRate.toFixed(2)})` }}
          </button>
        </template>
      </div>

      <!-- Right Panel: Live Visual Scan Preview -->
      <div class="kiosk-card scan-preview-box">
        <h3>Live Scanned Document Preview</h3>

        <div v-if="previewUrl" class="preview-display">
          <img :src="previewUrl" alt="Scanned Document Preview" class="preview-img" />
          <div class="preview-footer">
            <span class="cost-tag">Scan Fee: {{ kiosk.currencySymbol }}{{ kiosk.calculatedCost.toFixed(2) }}</span>
            <div class="action-btn-group">
              <button class="kiosk-btn kiosk-btn-secondary print-direct-btn" @click="printScannedDocument">
                🖨️ Print Scanned Document Now
              </button>
              <button class="kiosk-btn kiosk-btn-success pay-btn" @click="proceedToPayment">
                Save & Complete Scan →
              </button>
            </div>
          </div>
        </div>

        <div v-else class="empty-preview">
          <span class="preview-placeholder-icon">🖨️</span>
          <p>No document scanned yet</p>
          <span class="hint">Scanned image preview will appear here before printing</span>
        </div>
      </div>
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

const scanMode = ref<'document' | 'id_card'>('document')
const isScanning = ref(false)
const previewUrl = ref('')

// ID Card Mode State
const idStep = ref(1)
const currentSide = ref('')
const sessionId = ref('')
const frontScanned = ref(false)
const backScanned = ref(false)

onMounted(() => {
  kiosk.fetchPricingAndSettings()
})

const setMode = (mode: 'document' | 'id_card') => {
  scanMode.value = mode
  previewUrl.value = ''
  frontScanned.value = false
  backScanned.value = false
  idStep.value = 1
  sessionId.value = ''
}

const startStandardScan = async () => {
  isScanning.value = true
  await kiosk.setService('scan')

  try {
    const formData = new FormData()
    formData.append('dpi', '300')
    formData.append('color', 'true')
    formData.append('amount', kiosk.scanRate.toString())

    const res = await api.post('/scanner/scan', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    if (res.data.success) {
      previewUrl.value = res.data.preview_url
      kiosk.transactionCode = res.data.scan_id
      kiosk.pages = 1
      kiosk.calculateTotalCost()
    }
  } catch (err) {
    console.error('Failed to execute scan', err)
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
        idStep.value = 2
      } else {
        backScanned.value = true
      }
      previewUrl.value = res.data.preview_url
    }
  } catch (err) {
    console.error(`Failed to scan ${side} side of ID`, err)
  } finally {
    isScanning.value = false
    currentSide.value = ''
  }
}

const mergeIdCard = async () => {
  if (!sessionId.value) return
  isScanning.value = true
  await kiosk.setService('scan')

  try {
    const formData = new FormData()
    formData.append('session_id', sessionId.value)
    formData.append('amount', kiosk.scanRate.toString())

    const res = await api.post('/scanner/merge-id', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    if (res.data.success) {
      previewUrl.value = res.data.preview_url
      kiosk.transactionCode = res.data.scan_id
      kiosk.pages = 1
      kiosk.calculateTotalCost()
    }
  } catch (err) {
    console.error('Failed to merge ID card sides', err)
  } finally {
    isScanning.value = false
  }
}

const printScannedDocument = () => {
  // Transfer scanned document into print workflow
  kiosk.serviceType = 'print'
  kiosk.fileName = `Scanned_Doc_${kiosk.transactionCode || 'SCAN-01'}.pdf`
  kiosk.pages = 1
  kiosk.calculateTotalCost()
  router.push('/preview')
}

const proceedToPayment = () => {
  router.push('/payment')
}
</script>

<style scoped>
.scan-container {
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
.mode-tabs {
  display: flex;
  gap: 1rem;
  background: var(--bg-card);
  padding: 0.5rem;
  border-radius: var(--radius-md);
  border: 1px solid var(--border);
  width: fit-content;
}
.mode-btn {
  padding: 1rem 1.75rem;
  font-size: 1.1rem;
  font-weight: 700;
  border: none;
  background: transparent;
  color: var(--text-muted);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.2s;
}
.mode-btn.active {
  background: var(--primary);
  color: #fff;
}
.grid-layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2.5rem;
}
.steps-list {
  padding-left: 1.5rem;
  font-size: 1.2rem;
  line-height: 2;
  margin: 1.5rem 0 2.5rem;
}
.scan-btn {
  width: 100%;
  padding: 1.25rem;
  font-size: 1.2rem;
}
.id-subtitle {
  color: var(--text-muted);
  margin-bottom: 1.5rem;
}
.id-steps {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  margin-bottom: 2rem;
}
.id-step-box {
  display: flex;
  gap: 1.25rem;
  padding: 1.25rem;
  background: var(--bg-input);
  border: 2px solid var(--border);
  border-radius: var(--radius-md);
}
.id-step-box.active {
  border-color: var(--accent);
}
.id-step-box.done {
  border-color: var(--success);
  background: rgba(16, 185, 129, 0.1);
}
.step-num {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--primary);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  font-size: 1.1rem;
}
.mini-btn {
  margin-top: 0.75rem;
  padding: 0.6rem 1rem;
  font-size: 0.95rem;
}
.scan-preview-box {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  min-height: 500px;
}
.preview-display {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1.5rem;
}
.preview-img {
  width: 100%;
  max-height: 480px;
  object-fit: contain;
  border-radius: var(--radius-md);
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.4);
  border: 1px solid var(--border);
  background: #fff;
}
.preview-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  gap: 1rem;
  flex-wrap: wrap;
}
.cost-tag {
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--accent);
}
.action-btn-group {
  display: flex;
  gap: 1rem;
  align-items: center;
  flex-wrap: wrap;
  flex: 1;
  justify-content: flex-end;
}
.action-btn-group .kiosk-btn {
  flex: 1;
  min-width: 200px;
}

@media (max-width: 900px) {
  .grid-layout {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }
  .mode-tabs {
    width: 100%;
    flex-direction: column;
  }
  .mode-btn {
    width: 100%;
  }
  .preview-footer {
    flex-direction: column;
    align-items: stretch;
    gap: 1rem;
  }
  .action-btn-group {
    flex-direction: column;
    width: 100%;
  }
  .action-btn-group .kiosk-btn {
    width: 100%;
    text-align: center;
    justify-content: center;
  }
}
</style>
