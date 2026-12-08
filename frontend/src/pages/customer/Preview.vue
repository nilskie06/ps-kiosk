<template>
  <div class="page">
    <div class="page-header with-back">
      <router-link to="/upload" class="kiosk-btn kiosk-btn-ghost back-btn"><Icon name="arrow-left" /> Back</router-link>
      <div>
        <h1>Print options</h1>
        <p>Review your document and set how it should print</p>
      </div>
    </div>

    <div class="split">
      <!-- Live Document Visual Viewer Panel -->
      <div class="kiosk-card viewer">
        <div class="card-head">
          <h3 class="card-title">Document preview</h3>
          <span class="badge badge-online">Ready to print</span>
        </div>

        <div class="render-box">
          <PdfViewer v-if="kiosk.file && isPdf" :file="kiosk.file" />
          <img v-else-if="previewUrl && isImage" :src="previewUrl" class="doc-img" alt="Document preview" />
          <div v-else class="placeholder">
            <span class="icon-tile"><Icon name="file" :size="28" /></span>
            <h4>{{ kiosk.fileName || 'No document selected' }}</h4>
            <p class="muted">{{ kiosk.pages }} page(s) · {{ kiosk.paperSize }}</p>
            <p class="muted">Preview is not available for this file type</p>
          </div>
        </div>

        <div class="viewer-foot" v-if="canExpand">
          <span class="muted">{{ kiosk.pages }} page(s) · {{ kiosk.paperSize }}</span>
          <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" @click="isFullScreen = true">
            <Icon name="expand" :size="18" /> Full screen
          </button>
        </div>
      </div>

      <!-- Full screen stays inside the app: a new window would strand a kiosk customer -->
      <Teleport to="body">
        <div v-if="isFullScreen" class="overlay" role="dialog" aria-modal="true" aria-label="Document preview">
          <div class="overlay-head">
            <strong>{{ kiosk.fileName }}</strong>
            <button class="kiosk-btn kiosk-btn-primary kiosk-btn-sm" @click="isFullScreen = false">
              <Icon name="x" :size="18" /> Close
            </button>
          </div>
          <PdfViewer v-if="kiosk.file && isPdf" :file="kiosk.file" fit="width" />
          <img v-else :src="previewUrl" class="overlay-doc contain" alt="Document preview" />
        </div>
      </Teleport>

      <!-- Options & Summary Columns -->
      <div class="side">
        <div class="kiosk-card">
          <h3 class="card-title">Document settings</h3>

          <div class="option-group">
            <label>Color mode</label>
            <div class="segmented">
              <button class="segment" :class="{ active: !kiosk.isColor }" @click="setColor(false)">Black &amp; White</button>
              <button class="segment" :class="{ active: kiosk.isColor }" @click="setColor(true)">Color</button>
            </div>
          </div>

          <div class="option-group">
            <label>Print sides</label>
            <div class="segmented">
              <button class="segment" :class="{ active: !kiosk.isDuplex }" @click="setDuplex(false)">
                Single-sided
                <small>{{ kiosk.currencySymbol }}{{ kiosk.isColor ? kiosk.colorRate.toFixed(2) : kiosk.bwRate.toFixed(2) }} / page</small>
              </button>
              <button class="segment" :class="{ active: kiosk.isDuplex }" @click="setDuplex(true)">
                Back-to-back
                <small>{{ kiosk.currencySymbol }}{{ kiosk.isColor ? kiosk.colorDuplexRate.toFixed(2) : kiosk.bwDuplexRate.toFixed(2) }} / sheet</small>
              </button>
            </div>
          </div>

          <div class="option-group">
            <label>Copies</label>
            <div class="stepper">
              <button aria-label="Fewer copies" @click="changeCopies(-1)" :disabled="kiosk.copies <= 1"><Icon name="minus" :size="22" /></button>
              <output>{{ kiosk.copies }}</output>
              <button aria-label="More copies" @click="changeCopies(1)"><Icon name="plus" :size="22" /></button>
            </div>
          </div>

          <div class="option-group">
            <label>Paper size</label>
            <select v-model="kiosk.paperSize">
              <option value="A4">A4 Standard</option>
              <option value="Letter">US Letter</option>
              <option value="Legal">Legal</option>
            </select>
          </div>
        </div>

        <div class="kiosk-card">
          <h3 class="card-title">Order summary</h3>
          <div class="detail-list">
            <div class="detail-row"><span>File</span><strong>{{ kiosk.fileName || 'Document.pdf' }}</strong></div>
            <div class="detail-row"><span>Pages</span><strong>{{ kiosk.pages }}</strong></div>
            <div class="detail-row"><span>Sides</span><strong>{{ kiosk.isDuplex ? 'Back-to-back' : 'Single-sided' }}</strong></div>
            <div class="detail-row"><span>Color</span><strong>{{ kiosk.isColor ? 'Color' : 'Black & White' }}</strong></div>
            <div class="detail-row"><span>Copies</span><strong>{{ kiosk.copies }}</strong></div>
          </div>

          <div class="total">
            <span>Total</span>
            <strong>{{ kiosk.currencySymbol }}{{ kiosk.calculatedCost.toFixed(2) }}</strong>
          </div>

          <button class="kiosk-btn kiosk-btn-primary kiosk-btn-lg btn-block" @click="proceedToPayment">
            Proceed to payment <Icon name="arrow-right" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useKioskStore } from '../../stores/kiosk'
import { useRouter } from 'vue-router'
import PdfViewer from '../../components/PdfViewer.vue'

const kiosk = useKioskStore()
const router = useRouter()

const previewUrl = ref<string>('')
const isFullScreen = ref(false)

onMounted(() => {
  kiosk.fetchPricingAndSettings()
  if (kiosk.file && isImage.value) {
    previewUrl.value = URL.createObjectURL(kiosk.file)
  }
})

onUnmounted(() => {
  if (previewUrl.value) {
    URL.revokeObjectURL(previewUrl.value)
  }
})

const isPdf = computed(() => {
  return kiosk.fileName.toLowerCase().endsWith('.pdf') || (kiosk.file && kiosk.file.type === 'application/pdf')
})

const isImage = computed(() => {
  const name = kiosk.fileName.toLowerCase()
  return name.endsWith('.jpg') || name.endsWith('.jpeg') || name.endsWith('.png') || (kiosk.file && kiosk.file.type.startsWith('image/'))
})

const canExpand = computed(() => !!kiosk.file && !!(isPdf.value || isImage.value))

const setColor = (val: boolean) => {
  kiosk.isColor = val
  kiosk.calculateTotalCost()
}

const setDuplex = (val: boolean) => {
  kiosk.isDuplex = val
  kiosk.calculateTotalCost()
}

const changeCopies = (delta: number) => {
  if (kiosk.copies + delta >= 1) {
    kiosk.copies += delta
    kiosk.calculateTotalCost()
  }
}

const proceedToPayment = () => {
  router.push('/payment')
}
</script>

<style scoped>
.side { display: flex; flex-direction: column; gap: 1.5rem; }
.viewer { display: flex; flex-direction: column; }
.render-box {
  flex: 1;
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 420px;
  overflow: hidden;
  background: #eef1f6;
  border-radius: var(--radius-md);
}
.doc-img { max-width: 100%; max-height: 440px; object-fit: contain; box-shadow: var(--shadow-lg); }
.viewer-foot { display: flex; justify-content: space-between; align-items: center; gap: 1rem; margin-top: 1rem; }
.overlay {
  position: fixed;
  inset: 0;
  z-index: 100;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding: 0.75rem;
  padding-top: calc(0.75rem + env(safe-area-inset-top));
  background: var(--bg);
}
.overlay-head { display: flex; justify-content: space-between; align-items: center; gap: 1rem; }
.overlay-head strong { min-width: 0; overflow-wrap: anywhere; }
.overlay-doc { flex: 1; min-height: 0; width: 100%; border: 0; }
.overlay-doc.contain { object-fit: contain; }
.placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  padding: 1.5rem;
  text-align: center;
  word-break: break-word;
}
.total {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 1rem 0 1.25rem;
  padding: 1rem 1.25rem;
  background: var(--primary-soft);
  border-radius: var(--radius-md);
  font-weight: 600;
}
.total strong { font-size: 2rem; color: var(--primary-text); font-variant-numeric: tabular-nums; }
@media (max-width: 900px) {
  .render-box { min-height: 360px; }
  .placeholder { width: 100%; min-width: 0; padding: 1.25rem 0.75rem; }
  .placeholder h4 { max-width: 100%; overflow-wrap: anywhere; }
}
</style>
