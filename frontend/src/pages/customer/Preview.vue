<template>
  <div class="preview-container">
    <div class="header-section">
      <router-link to="/upload" class="kiosk-btn kiosk-btn-secondary back-btn">← Back</router-link>
      <h2>Print Options & Cost Preview</h2>
    </div>

    <div class="grid-layout">
      <!-- Live Document Visual Viewer Panel -->
      <div class="kiosk-card document-viewer-panel">
        <div class="viewer-header">
          <h3>👁️ Live Document Preview</h3>
          <span class="badge badge-online">Ready to Print</span>
        </div>

        <div class="document-render-box">
          <iframe 
            v-if="previewUrl && isPdf" 
            :src="previewUrl" 
            class="doc-frame" 
            title="Document Visual Preview">
          </iframe>
          <img 
            v-else-if="previewUrl && isImage" 
            :src="previewUrl" 
            class="doc-img" 
            alt="Document Visual Preview" />
          <div v-else class="doc-placeholder">
            <span class="doc-icon">📑</span>
            <h4>{{ kiosk.fileName || 'Selected Document' }}</h4>
            <p>{{ kiosk.pages }} Page(s) • {{ kiosk.paperSize }} Format</p>
            <span class="preview-note">Visual Page Layout Preview</span>
          </div>
        </div>

        <div class="preview-actions">
          <button class="kiosk-btn kiosk-btn-secondary" @click="openFullPreview">
            🔍 Full Screen View
          </button>
        </div>
      </div>

      <!-- Options & Summary Columns -->
      <div class="right-column">
        <!-- Options panel -->
        <div class="kiosk-card options-panel">
          <h3>Document Settings</h3>
          
          <!-- Color Mode -->
          <div class="option-group">
            <label>Color Mode</label>
            <div class="toggle-buttons">
              <button 
                class="kiosk-btn" 
                :class="!kiosk.isColor ? 'kiosk-btn-primary' : 'kiosk-btn-secondary'"
                @click="setColor(false)">
                Black & White
              </button>
              <button 
                class="kiosk-btn" 
                :class="kiosk.isColor ? 'kiosk-btn-primary' : 'kiosk-btn-secondary'"
                @click="setColor(true)">
                Color
              </button>
            </div>
          </div>

          <!-- Print Sides (Duplex / Back-to-Back) -->
          <div class="option-group">
            <label>Print Sides (Single-Sided vs Back-to-Back)</label>
            <div class="toggle-buttons">
              <button 
                class="kiosk-btn" 
                :class="!kiosk.isDuplex ? 'kiosk-btn-primary' : 'kiosk-btn-secondary'"
                @click="setDuplex(false)">
                Single-Sided (Simplex)
                <span class="sub-rate">({{ kiosk.currencySymbol }}{{ kiosk.isColor ? kiosk.colorRate.toFixed(2) : kiosk.bwRate.toFixed(2) }}/pg)</span>
              </button>
              <button 
                class="kiosk-btn" 
                :class="kiosk.isDuplex ? 'kiosk-btn-primary' : 'kiosk-btn-secondary'"
                @click="setDuplex(true)">
                Back-to-Back (Duplex)
                <span class="sub-rate">({{ kiosk.currencySymbol }}{{ kiosk.isColor ? kiosk.colorDuplexRate.toFixed(2) : kiosk.bwDuplexRate.toFixed(2) }}/sheet)</span>
              </button>
            </div>
          </div>

          <!-- Copies -->
          <div class="option-group">
            <label>Number of Copies</label>
            <div class="counter-control">
              <button class="count-btn" @click="changeCopies(-1)">-</button>
              <span class="count-val">{{ kiosk.copies }}</span>
              <button class="count-btn" @click="changeCopies(1)">+</button>
            </div>
          </div>

          <!-- Paper Size -->
          <div class="option-group">
            <label>Paper Size</label>
            <select v-model="kiosk.paperSize">
              <option value="A4">A4 Standard</option>
              <option value="Letter">US Letter</option>
              <option value="Legal">Legal</option>
            </select>
          </div>
        </div>

        <!-- Cost summary panel -->
        <div class="kiosk-card summary-panel" style="margin-top: 1.5rem;">
          <h3>Order Summary</h3>

          <div class="summary-row">
            <span>File Name:</span>
            <strong>{{ kiosk.fileName || 'Document.pdf' }}</strong>
          </div>
          <div class="summary-row">
            <span>Page Count:</span>
            <strong>{{ kiosk.pages }} page(s)</strong>
          </div>
          <div class="summary-row">
            <span>Print Mode:</span>
            <strong>{{ kiosk.isDuplex ? 'Back-to-Back (Duplex)' : 'Single-Sided' }}</strong>
          </div>
          <div class="summary-row">
            <span>Color Mode:</span>
            <strong>{{ kiosk.isColor ? 'Color' : 'B&W' }}</strong>
          </div>
          <div class="summary-row">
            <span>Copies:</span>
            <strong>{{ kiosk.copies }}</strong>
          </div>

          <hr class="divider" />

          <div class="total-row">
            <span>Total Required:</span>
            <span class="total-price">{{ kiosk.currencySymbol }}{{ kiosk.calculatedCost.toFixed(2) }}</span>
          </div>

          <button class="kiosk-btn kiosk-btn-primary proceed-btn" @click="proceedToPayment">
            Proceed to Payment →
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

const kiosk = useKioskStore()
const router = useRouter()

const previewUrl = ref<string>('')

onMounted(() => {
  kiosk.fetchPricingAndSettings()
  if (kiosk.file) {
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

const openFullPreview = () => {
  if (previewUrl.value) {
    window.open(previewUrl.value, '_blank')
  }
}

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
.preview-container {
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
  gap: 2rem;
}
.document-viewer-panel {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 520px;
}
.viewer-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.25rem;
}
.viewer-header h3 {
  font-size: 1.4rem;
  color: var(--accent);
}
.document-render-box {
  flex: 1;
  background: #0f172a;
  border: 2px dashed var(--border);
  border-radius: var(--radius-md);
  overflow: hidden;
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 420px;
  position: relative;
}
.doc-frame {
  width: 100%;
  height: 100%;
  min-height: 440px;
  border: none;
  background: white;
}
.doc-img {
  max-width: 100%;
  max-height: 440px;
  object-fit: contain;
}
.doc-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.75rem;
  padding: 2rem;
  text-align: center;
}
.doc-icon {
  font-size: 4rem;
}
.preview-note {
  color: var(--text-muted);
  font-size: 0.9rem;
}
.preview-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 1rem;
}
.options-panel h3, .summary-panel h3 {
  font-size: 1.5rem;
  margin-bottom: 1.5rem;
  color: var(--accent);
}
.option-group {
  margin-bottom: 1.75rem;
}
.option-group label {
  display: block;
  font-size: 1.1rem;
  margin-bottom: 0.75rem;
  color: var(--text-muted);
}
.toggle-buttons {
  display: flex;
  gap: 1rem;
}
.sub-rate {
  display: block;
  font-size: 0.85rem;
  font-weight: 500;
  opacity: 0.9;
}
.counter-control {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}
.count-btn {
  width: 50px;
  height: 50px;
  border-radius: var(--radius-md);
  background: var(--bg-input);
  border: 1px solid var(--border);
  color: white;
  font-size: 1.5rem;
  cursor: pointer;
}
.count-val {
  font-size: 1.8rem;
  font-weight: 700;
}
.summary-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 1rem;
  font-size: 1.1rem;
}
.divider {
  border: none;
  border-top: 1px solid var(--border);
  margin: 1.5rem 0;
}
.total-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  font-size: 1.3rem;
}
.total-price {
  font-size: 2.5rem;
  font-weight: 800;
  color: var(--success);
}
.proceed-btn {
  width: 100%;
}

@media (max-width: 800px) {
  .grid-layout {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }
  .toggle-buttons {
    flex-direction: column;
  }
  .toggle-buttons .kiosk-btn {
    width: 100%;
    justify-content: center;
  }
}
</style>
