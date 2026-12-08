<template>
  <div class="page home">
    <div class="hero">
      <span class="eyebrow">Self-Service Station</span>
      <h1>What would you like to do today?</h1>
      <p>Choose a service to get started</p>
    </div>

    <div class="service-grid">
      <!-- Print Service Card -->
      <div class="service-card" @click="selectService('print')">
        <span class="icon-tile lg"><Icon name="printer" :size="32" /></span>
        <h2>Print</h2>
        <p>Print files from a USB drive or send them from your device</p>
        <div class="price">
          <span>From</span>
          <strong>{{ kiosk.currencySymbol }}{{ kiosk.minPrintRate.toFixed(2) }}</strong>
          <span>/ page</span>
        </div>
        <button class="kiosk-btn kiosk-btn-primary btn-block">
          Start printing <Icon name="arrow-right" />
        </button>
      </div>

      <!-- Scan Service Card -->
      <div class="service-card" @click="selectService('scan')">
        <span class="icon-tile lg"><Icon name="scan" :size="32" /></span>
        <h2>Scan</h2>
        <p>Turn paper documents into PDF and download them by QR code</p>
        <div class="price">
          <strong>{{ kiosk.currencySymbol }}{{ kiosk.scanRate.toFixed(2) }}</strong>
          <span>/ page</span>
        </div>
        <button class="kiosk-btn kiosk-btn-primary btn-block">
          Start scanning <Icon name="arrow-right" />
        </button>
      </div>

      <!-- Photocopy Service Card -->
      <div class="service-card" @click="selectService('photocopy')">
        <span class="icon-tile lg"><Icon name="copy" :size="32" /></span>
        <h2>Photocopy</h2>
        <p>Duplicate documents instantly, including 2-in-1 ID card copies</p>
        <div class="price">
          <span>From</span>
          <strong>{{ kiosk.currencySymbol }}{{ kiosk.photocopyBwRate.toFixed(2) }}</strong>
          <span>/ page</span>
        </div>
        <button class="kiosk-btn kiosk-btn-primary btn-block">
          Start copying <Icon name="arrow-right" />
        </button>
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

onMounted(() => {
  kiosk.fetchPricingAndSettings()
})

const selectService = async (type: 'print' | 'scan' | 'photocopy') => {
  await kiosk.setService(type)
  if (type === 'print') {
    router.push('/upload')
  } else if (type === 'scan') {
    router.push('/scan')
  } else {
    router.push('/photocopy')
  }
}
</script>

<style scoped>
.home {
  flex: 1;
  justify-content: center;
  gap: 2.75rem;
}
.hero { text-align: center; }
.eyebrow {
  display: inline-block;
  padding: 0.3rem 0.9rem;
  margin-bottom: 1rem;
  border: 1px solid var(--primary-border);
  border-radius: 99px;
  background: var(--surface);
  color: var(--primary-text);
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}
.hero h1 { font-size: clamp(1.8rem, 4vw, 2.75rem); font-weight: 800; }
.hero p { margin-top: 0.5rem; font-size: 1.15rem; color: var(--text-muted); }

.service-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1.5rem;
}
.service-card {
  display: flex;
  flex-direction: column;
  padding: 2rem;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 1.5rem;
  box-shadow: var(--shadow-md);
  cursor: pointer;
  transition: transform var(--transition), box-shadow var(--transition), border-color var(--transition);
}
@media (hover: hover) {
  .service-card:hover {
    transform: translateY(-4px);
    border-color: var(--primary-border);
    box-shadow: var(--shadow-lg);
  }
  .service-card:hover .icon-tile { background: var(--primary); color: var(--on-primary); }
}
.service-card:active { transform: scale(0.99); }
.icon-tile.lg {
  width: 68px;
  height: 68px;
  margin-bottom: 1.5rem;
  transition: background var(--transition), color var(--transition);
}
.service-card h2 { font-size: 1.6rem; margin-bottom: 0.4rem; }
.service-card p { color: var(--text-muted); }
.price {
  display: flex;
  align-items: baseline;
  gap: 0.35rem;
  margin: auto 0 1.25rem;
  padding-top: 1.5rem;
  color: var(--text-muted);
  font-size: 0.9rem;
}
.price strong { color: var(--text-main); font-size: 1.75rem; font-variant-numeric: tabular-nums; }

@media (max-width: 920px) {
  .home { gap: 1.75rem; }
  .service-grid { grid-template-columns: minmax(0, 1fr); gap: 1rem; }
  .service-card {
    display: grid;
    grid-template-columns: auto minmax(0, 1fr) 13rem;
    grid-template-areas:
      'icon title price'
      'icon desc  action';
    align-items: center;
    column-gap: 1.25rem;
    row-gap: 0.35rem;
    padding: 1.5rem;
  }
  .icon-tile.lg { grid-area: icon; align-self: start; margin: 0; }
  .service-card h2 { grid-area: title; margin: 0; }
  .service-card p { grid-area: desc; align-self: start; }
  .price { grid-area: price; justify-content: flex-end; margin: 0; padding: 0; }
  .service-card .kiosk-btn { grid-area: action; }
}
@media (max-width: 600px) {
  .home { justify-content: flex-start; gap: 1.25rem; }
  .eyebrow { margin-bottom: 0.6rem; }
  .hero h1 { font-size: 1.5rem; }
  .hero p { font-size: 1rem; }
  .service-card {
    grid-template-columns: auto minmax(0, 1fr);
    grid-template-areas:
      'icon   title'
      'icon   price'
      'desc   desc'
      'action action';
    column-gap: 1rem;
    row-gap: 0.15rem;
    padding: 1.25rem;
  }
  .icon-tile.lg { width: 60px; height: 60px; align-self: center; }
  .service-card h2 { align-self: end; font-size: 1.35rem; }
  .service-card p { margin: 0.6rem 0 0.85rem; font-size: 0.95rem; }
  .price { justify-content: flex-start; align-self: start; }
  .price strong { font-size: 1.3rem; }
}
</style>
