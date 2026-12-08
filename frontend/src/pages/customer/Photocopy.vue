<template>
  <div class="page">
    <div class="page-header with-back">
      <router-link to="/" class="kiosk-btn kiosk-btn-ghost back-btn"><Icon name="arrow-left" /> Back</router-link>
      <div>
        <h1>Photocopy</h1>
        <p>Set your options, then scan the original</p>
      </div>
    </div>

    <div class="split">
      <!-- Left Panel: Copy Settings & Controls -->
      <div class="kiosk-card">
        <h3 class="card-title">Copy options</h3>

        <div class="option-group">
          <label>Copy mode</label>
          <div class="segmented">
            <button class="segment" :class="{ active: copyMode === 'standard' }" @click="setCopyMode('standard')">Standard copy</button>
            <button class="segment" :class="{ active: copyMode === 'id_card' }" @click="setCopyMode('id_card')">ID 2-in-1</button>
          </div>
        </div>

        <div class="option-group">
          <label>Color mode</label>
          <div class="segmented">
            <button class="segment" :class="{ active: !isColor }" @click="setColor(false)">Black &amp; White</button>
            <button class="segment" :class="{ active: isColor }" @click="setColor(true)">Full color</button>
          </div>
        </div>

        <div class="option-group">
          <label>Print sides</label>
          <div class="segmented">
            <button class="segment" :class="{ active: !isDuplex }" @click="setDuplex(false)">Single-sided</button>
            <button class="segment" :class="{ active: isDuplex }" @click="setDuplex(true)">Back-to-back</button>
          </div>
        </div>

        <div class="option-group">
          <label>Copies</label>
          <div class="stepper">
            <button aria-label="Fewer copies" @click="changeCopies(-1)" :disabled="copies <= 1"><Icon name="minus" :size="22" /></button>
            <output>{{ copies }}</output>
            <button aria-label="More copies" @click="changeCopies(1)"><Icon name="plus" :size="22" /></button>
          </div>
        </div>

        <!-- Action Button (Standard) -->
        <button
          v-if="copyMode === 'standard'"
          class="kiosk-btn kiosk-btn-primary kiosk-btn-lg btn-block"
          :class="{ 'is-loading': isScanning }"
          :disabled="isScanning"
          @click="startStandardCopy">
          <template v-if="!isScanning"><Icon name="scan" /> Scan &amp; prepare copy</template>
        </button>

        <!-- ID Card Scan Flow -->
        <div v-else class="id-flow">
          <div class="id-sides">
            <button class="kiosk-btn kiosk-btn-secondary" :disabled="isScanning" @click="scanIdSide('front')">
              <Icon :name="frontScanned ? 'check' : 'scan'" />
              {{ isScanning && currentSide === 'front' ? 'Scanning front…' : 'Scan front' }}
            </button>
            <button class="kiosk-btn kiosk-btn-secondary" :disabled="isScanning || !frontScanned" @click="scanIdSide('back')">
              <Icon :name="backScanned ? 'check' : 'scan'" />
              {{ isScanning && currentSide === 'back' ? 'Scanning back…' : 'Scan back' }}
            </button>
          </div>
          <button
            class="kiosk-btn kiosk-btn-primary kiosk-btn-lg btn-block"
            :class="{ 'is-loading': isScanning }"
            :disabled="!frontScanned || !backScanned || isScanning"
            @click="mergeIdCopy">
            <template v-if="!isScanning">Merge &amp; prepare 2-in-1 copy</template>
          </button>
        </div>
      </div>

      <!-- Right Panel: Live Copy Preview & Summary -->
      <div class="kiosk-card">
        <h3 class="card-title">Copy preview</h3>

        <div v-if="previewUrl">
          <img :src="previewUrl" alt="Photocopy Live Preview" class="preview-img" />
          <div class="detail-row">
            <span>Total copies</span>
            <strong>{{ copies }}</strong>
          </div>
          <div class="detail-row total">
            <span>Total fee</span>
            <strong>{{ kiosk.currencySymbol }}{{ calculatedCost.toFixed(2) }}</strong>
          </div>
          <button class="kiosk-btn kiosk-btn-primary kiosk-btn-lg btn-block" :disabled="!scanId" @click="proceedToPayment">
            <template v-if="scanId">Proceed to payment <Icon name="arrow-right" /></template>
            <template v-else>Scan both sides and merge first</template>
          </button>
        </div>

        <div v-else class="empty-state tall">
          <span class="icon-tile"><Icon name="copy" :size="28" /></span>
          <strong>Place your original face down on the glass</strong>
          <p>Then tap “Scan &amp; prepare copy”</p>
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
import { showError } from '../../utils/swal'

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
const scanId = ref('') // set once there is a complete page to copy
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
  scanId.value = ''
}

const setColor = (val: boolean) => { isColor.value = val }
const setDuplex = (val: boolean) => { isDuplex.value = val }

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
  scanId.value = ''
  try {
    const formData = new FormData()
    formData.append('dpi', '300')
    formData.append('color', isColor.value ? 'true' : 'false')
    formData.append('amount', calculatedCost.value.toString())

    const res = await api.post('/scanner/scan', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 90000
    })

    if (!res.data.success) throw new Error(res.data.message)
    if (res.data.success) {
      previewUrl.value = res.data.preview_url
      scanId.value = res.data.scan_id
    }
  } catch (err) {
    console.error('Failed to scan document for photocopy', err)
    showError('Scan failed', (err as Error).message)
  } finally {
    isScanning.value = false
  }
}

const scanIdSide = async (side: 'front' | 'back') => {
  isScanning.value = true
  currentSide.value = side
  scanId.value = ''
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
      } else {
        backScanned.value = true
      }
      previewUrl.value = res.data.preview_url
    }
  } catch (err) {
    console.error(`Failed to scan ${side} side for ID photocopy`, err)
    showError('Scan failed', (err as Error).message)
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
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 90000
    })

    if (!res.data.success) throw new Error(res.data.message)
    if (res.data.success) {
      previewUrl.value = res.data.preview_url
      scanId.value = res.data.scan_id
    }
  } catch (err) {
    console.error('Failed to merge ID card sides for photocopy', err)
    showError('Could not combine the sides', (err as Error).message)
  } finally {
    isScanning.value = false
  }
}

const proceedToPayment = async () => {
  // Stays a photocopy job so that Payment keeps charging photocopy rates
  kiosk.serviceType = 'photocopy'
  kiosk.isColor = isColor.value
  kiosk.isDuplex = isDuplex.value
  kiosk.copies = copies.value
  try {
    await kiosk.useScannedPage(scanId.value)
  } catch (err) {
    console.error('Failed to load the scanned page', err)
    showError('Scan not available', 'Please scan your original again.')
    return
  }
  router.push('/payment')
}
</script>

<style scoped>
.id-flow { display: flex; flex-direction: column; gap: 0.75rem; }
.id-sides { display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; }
.preview-img {
  width: 100%;
  max-height: 400px;
  margin-bottom: 0.75rem;
  object-fit: contain;
  background: #eef1f6;
  border-radius: var(--radius-md);
}
.total { margin-bottom: 1rem; }
.total strong { font-size: 1.85rem; color: var(--primary-text); }
.tall { min-height: 420px; }
@media (max-width: 700px) {
  .tall { min-height: 240px; }
}
</style>
