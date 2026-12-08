<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Dashboard</h1>
        <p>Revenue, activity and hardware status at a glance</p>
      </div>
    </div>

    <!-- Metric Cards -->
    <div class="stat-grid">
      <div class="kiosk-card stat">
        <span class="icon-tile sm"><Icon name="wallet" /></span>
        <div>
          <p class="stat-label">Total revenue</p>
          <p class="stat-value">₱{{ stats.total_revenue.toFixed(2) }}</p>
        </div>
      </div>
      <div class="kiosk-card stat">
        <span class="icon-tile sm"><Icon name="receipt" /></span>
        <div>
          <p class="stat-label">Transactions</p>
          <p class="stat-value">{{ stats.total_transactions }}</p>
        </div>
      </div>
      <div class="kiosk-card stat">
        <span class="icon-tile sm"><Icon name="printer" /></span>
        <div>
          <p class="stat-label">Print jobs</p>
          <p class="stat-value">{{ stats.print_jobs_count }}</p>
        </div>
      </div>
      <div class="kiosk-card stat">
        <span class="icon-tile sm"><Icon name="scan" /></span>
        <div>
          <p class="stat-label">Scan jobs</p>
          <p class="stat-value">{{ stats.scan_jobs_count }}</p>
        </div>
      </div>
    </div>

    <!-- Hardware Gauges -->
    <h3 class="section">Supplies</h3>
    <div class="gauges">
      <div class="kiosk-card">
        <div class="card-head"><h3 class="card-title">Paper level</h3><strong>{{ stats.paper_level }}%</strong></div>
        <div class="meter success"><span :style="{ width: stats.paper_level + '%' }"></span></div>
      </div>
      <div class="kiosk-card">
        <div class="card-head"><h3 class="card-title">Ink level</h3><strong>{{ stats.ink_level }}%</strong></div>
        <div class="meter"><span :style="{ width: stats.ink_level + '%' }"></span></div>
      </div>
      <div class="kiosk-card">
        <div class="card-head"><h3 class="card-title">Coin box</h3><strong>{{ stats.coin_count }} coins</strong></div>
        <p class="muted">Capacity: 1,000 coins</p>
      </div>
    </div>

    <!-- Raspberry Pi Telemetry Section -->
    <h3 class="section">Raspberry Pi telemetry</h3>
    <div class="stat-grid">
      <div class="kiosk-card stat">
        <span class="icon-tile sm" :class="{ warning: stats.cpu_temp > 65 }"><Icon name="thermometer" /></span>
        <div>
          <p class="stat-label">CPU temperature</p>
          <p class="stat-value" :class="{ hot: stats.cpu_temp > 65 }">{{ stats.cpu_temp }} °C</p>
        </div>
      </div>
      <div class="kiosk-card stat">
        <span class="icon-tile sm"><Icon name="cpu" /></span>
        <div>
          <p class="stat-label">RAM usage</p>
          <p class="stat-value">{{ stats.ram_usage }}%</p>
        </div>
      </div>
      <div class="kiosk-card stat">
        <span class="icon-tile sm"><Icon name="disk" /></span>
        <div>
          <p class="stat-label">Storage usage</p>
          <p class="stat-value">{{ stats.storage_usage }}%</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../../services/api'

const stats = ref({
  total_revenue: 0,
  total_transactions: 0,
  print_jobs_count: 0,
  scan_jobs_count: 0,
  paper_level: 100,
  ink_level: 100,
  coin_count: 0,
  cpu_temp: 42.5,
  ram_usage: 35.0,
  storage_usage: 28.0
})

onMounted(async () => {
  try {
    const res = await api.get('/dashboard/stats')
    stats.value = res.data
  } catch (err) {
    console.error('Failed to load stats', err)
  }
})
</script>

<style scoped>
.section { font-size: 1.05rem; margin-bottom: -0.5rem; }
.gauges { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 1rem; }
.hot { color: var(--danger); }
</style>
