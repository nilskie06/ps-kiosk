<template>
  <div class="home-container">
    <div class="hero-header">
      <h1>Welcome to the Self-Service Station</h1>
      <p>Select a service below to get started</p>
    </div>

    <div class="service-grid">
      <!-- Print Service Card -->
      <div class="service-card" @click="selectService('print')">
        <div class="service-icon">🖨️</div>
        <h2>Print Document</h2>
        <p>Print files from USB drive or upload online</p>
        <span class="price-tag">From {{ kiosk.currencySymbol }}{{ kiosk.minPrintRate.toFixed(2) }} / page</span>
        <button class="kiosk-btn kiosk-btn-primary">Start Printing →</button>
      </div>

      <!-- Scan Service Card -->
      <div class="service-card" @click="selectService('scan')">
        <div class="service-icon">📠</div>
        <h2>Scan Document</h2>
        <p>Scan physical documents to PDF or Mobile QR</p>
        <span class="price-tag">{{ kiosk.currencySymbol }}{{ kiosk.scanRate.toFixed(2) }} / page</span>
        <button class="kiosk-btn kiosk-btn-primary">Start Scanning →</button>
      </div>

      <!-- Photocopy Service Card -->
      <div class="service-card" @click="selectService('photocopy')">
        <div class="service-icon">📋</div>
        <h2>Photocopy / Duplication</h2>
        <p>Instant hardcopy duplication & ID copying</p>
        <span class="price-tag">From {{ kiosk.currencySymbol }}{{ kiosk.photocopyBwRate.toFixed(2) }} / page</span>
        <button class="kiosk-btn kiosk-btn-primary">Start Photocopy →</button>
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
.home-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3rem;
  padding-top: 2rem;
}
.hero-header {
  text-align: center;
}
.hero-header h1 {
  font-size: 3rem;
  font-weight: 800;
  margin-bottom: 0.5rem;
  background: linear-gradient(135deg, #fff, var(--text-muted));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.hero-header p {
  font-size: 1.3rem;
  color: var(--text-muted);
}
.service-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 2rem;
  width: 100%;
}
.service-card {
  background: var(--bg-card);
  border: 2px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 2.5rem 1.5rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  cursor: pointer;
  transition: all 0.25s ease-in-out;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.4);
}
.service-card:hover, .service-card:active {
  transform: translateY(-8px);
  border-color: var(--accent);
}
.service-icon {
  font-size: 4rem;
  margin-bottom: 1.25rem;
}
.service-card h2 {
  font-size: 1.8rem;
  margin-bottom: 0.75rem;
}
.service-card p {
  color: var(--text-muted);
  font-size: 1.05rem;
  margin-bottom: 1.25rem;
}
.price-tag {
  background: rgba(37, 99, 235, 0.15);
  color: var(--accent);
  padding: 0.45rem 1.1rem;
  border-radius: 2rem;
  font-weight: 700;
  font-size: 1rem;
  margin-bottom: 1.75rem;
}
.service-card .kiosk-btn {
  width: 100%;
}
</style>
