<template>
  <div class="page">
    <div class="page-header with-back">
      <router-link to="/" class="kiosk-btn kiosk-btn-ghost back-btn"><Icon name="arrow-left" /> Back</router-link>
      <div>
        <h1>Scan a document</h1>
        <p>Documents and ID cards, saved as PDF</p>
      </div>
    </div>

    <!-- Mode Selector Bar -->
    <div class="segmented fit">
      <button class="segment row" :class="{ active: scanMode === 'document' }" @click="setMode('document')">
        <Icon name="file" /> Standard document
      </button>
      <button class="segment row" :class="{ active: scanMode === 'id_card' }" @click="setMode('id_card')">
        <Icon name="idcard" /> ID card 2-in-1
      </button>
    </div>

    <div class="split">
      <!-- Left Panel: Scanner Controls -->
      <div class="kiosk-card">
        <!-- Standard Document Mode -->
        <template v-if="scanMode === 'document'">
          <h3 class="card-title">How to scan</h3>
          <ol class="steps">
            <li>Lift the scanner glass lid.</li>
            <li>Place your document face down, aligned to the top-left corner.</li>
            <li><span>Close the lid and tap <strong>Start scan</strong>.</span></li>
          </ol>

          <button
            class="kiosk-btn kiosk-btn-primary kiosk-btn-lg btn-block"
            :class="{ 'is-loading': isScanning }"
            :disabled="isScanning"
            @click="startStandardScan">
            <template v-if="!isScanning">
              <Icon name="scan" /> Start scan · {{ kiosk.currencySymbol }}{{ kiosk.scanRate.toFixed(2) }}
            </template>
          </button>
        </template>

        <!-- ID Card Mode -->
        <template v-else>
          <h3 class="card-title">ID card 2-in-1</h3>
          <p class="muted intro">Front and back are placed on a single page</p>

          <div class="id-steps">
            <div class="id-step" :class="{ active: idStep === 1, done: frontScanned }">
              <span class="num"><Icon v-if="frontScanned" name="check" :size="18" /><template v-else>1</template></span>
              <div class="body">
                <h4>Front side</h4>
                <p class="muted">Place face down on the glass</p>
              </div>
              <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" :disabled="isScanning" @click="scanIdSide('front')">
                {{ isScanning && currentSide === 'front' ? 'Scanning…' : 'Scan front' }}
              </button>
            </div>

            <div class="id-step" :class="{ active: idStep === 2, done: backScanned }">
              <span class="num"><Icon v-if="backScanned" name="check" :size="18" /><template v-else>2</template></span>
              <div class="body">
                <h4>Back side</h4>
                <p class="muted">Flip the card over</p>
              </div>
              <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" :disabled="isScanning || !frontScanned" @click="scanIdSide('back')">
                {{ isScanning && currentSide === 'back' ? 'Scanning…' : 'Scan back' }}
              </button>
            </div>
          </div>

          <button
            class="kiosk-btn kiosk-btn-primary kiosk-btn-lg btn-block"
            :class="{ 'is-loading': isScanning }"
            :disabled="!frontScanned || !backScanned || isScanning"
            @click="mergeIdCard">
            <template v-if="!isScanning">
              Merge &amp; generate · {{ kiosk.currencySymbol }}{{ kiosk.scanRate.toFixed(2) }}
            </template>
          </button>
        </template>
      </div>

      <!-- Right Panel: Live Visual Scan Preview -->
      <div class="kiosk-card">
        <h3 class="card-title">Scan preview</h3>

        <div v-if="previewUrl">
          <img :src="previewUrl" alt="Scanned Document Preview" class="preview-img" />
          <div class="detail-row fee">
            <span>Scan fee</span>
            <strong>{{ kiosk.currencySymbol }}{{ kiosk.calculatedCost.toFixed(2) }}</strong>
          </div>
          <div class="actions">
            <button class="kiosk-btn kiosk-btn-secondary" @click="printScannedDocument">
              <Icon name="printer" /> Print now
            </button>
            <button class="kiosk-btn kiosk-btn-primary" @click="proceedToPayment">
              Save &amp; complete <Icon name="arrow-right" />
            </button>
          </div>
        </div>

        <div v-else class="empty-state tall">
          <span class="icon-tile"><Icon name="scan" :size="28" /></span>
          <strong>Nothing scanned yet</strong>
          <p>Your preview will appear here</p>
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
import { showError } from '../../utils/swal'

const kiosk = useKioskStore()
const router = useRouter()

const scanMode = ref<'document' | 'id_card'>('document')
const isScanning = ref(false)
const previewUrl = ref('')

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
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 90000
    })

    if (!res.data.success) throw new Error(res.data.message)
    if (res.data.success) {
      previewUrl.value = res.data.preview_url
      kiosk.transactionCode = res.data.scan_id
      kiosk.pages = 1
      kiosk.calculateTotalCost()
    }
  } catch (err) {
    console.error('Failed to execute scan', err)
    showError('Scan failed', (err as Error).message)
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
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 90000
    })

    if (!res.data.success) throw new Error(res.data.message)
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
    showError('Scan failed', (err as Error).message)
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
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 90000
    })

    if (!res.data.success) throw new Error(res.data.message)
    if (res.data.success) {
      previewUrl.value = res.data.preview_url
      kiosk.transactionCode = res.data.scan_id
      kiosk.pages = 1
      kiosk.calculateTotalCost()
    }
  } catch (err) {
    console.error('Failed to merge ID card sides', err)
    showError('Could not combine the sides', (err as Error).message)
  } finally {
    isScanning.value = false
  }
}

const printScannedDocument = async () => {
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

const proceedToPayment = () => {
  router.push('/payment')
}
</script>

<style scoped>
.intro { margin: -0.9rem 0 1.25rem; }
.steps { list-style: none; counter-reset: step; margin-bottom: 1.75rem; }
.steps li {
  counter-increment: step;
  display: flex;
  gap: 0.9rem;
  align-items: center;
  padding: 0.8rem 0;
  border-bottom: 1px solid var(--border);
  color: var(--text-body);
}
.steps li::before {
  content: counter(step);
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  border-radius: 50%;
  background: var(--primary-soft);
  color: var(--primary-text);
  font-weight: 700;
  font-size: 0.9rem;
}

.id-steps { display: flex; flex-direction: column; gap: 0.75rem; margin-bottom: 1.5rem; }
.id-step {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
  padding: 1rem;
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  transition: border-color var(--transition), background var(--transition);
}
.id-step.active { border-color: var(--primary); background: var(--primary-soft); }
.id-step.done { border-color: var(--border); background: var(--success-soft); }
.num {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--primary);
  color: var(--on-primary);
  font-weight: 700;
}
.done .num { background: var(--success); }
.body { flex: 1; min-width: 150px; }

.preview-img {
  width: 100%;
  max-height: 400px;
  object-fit: contain;
  background: #eef1f6;
  border-radius: var(--radius-md);
}
.fee { margin: 0.5rem 0 1rem; }
.actions { display: flex; flex-wrap: wrap; gap: 0.75rem; }
.actions .kiosk-btn { flex: 1; }
.tall { min-height: 380px; }
@media (max-width: 700px) {
  .tall { min-height: 240px; }
}
</style>
