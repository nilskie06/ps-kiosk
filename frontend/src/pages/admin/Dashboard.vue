<template>
  <div class="dashboard-container">
    <div class="header">
      <h1>📊 Kiosk Admin Dashboard</h1>
      <p>Overview of revenue, activity, hardware telemetry, and status</p>
    </div>

    <!-- Metric Cards -->
    <div class="metrics-grid">
      <div class="metric-card kiosk-card">
        <span class="icon">💰</span>
        <div class="info">
          <h3>Total Revenue</h3>
          <p class="val">₱{{ stats.total_revenue.toFixed(2) }}</p>
        </div>
      </div>

      <div class="metric-card kiosk-card">
        <span class="icon">📜</span>
        <div class="info">
          <h3>Transactions</h3>
          <p class="val">{{ stats.total_transactions }}</p>
        </div>
      </div>

      <div class="metric-card kiosk-card">
        <span class="icon">🖨️</span>
        <div class="info">
          <h3>Print Jobs</h3>
          <p class="val">{{ stats.print_jobs_count }}</p>
        </div>
      </div>

      <div class="metric-card kiosk-card">
        <span class="icon">📠</span>
        <div class="info">
          <h3>Scan Jobs</h3>
          <p class="val">{{ stats.scan_jobs_count }}</p>
        </div>
      </div>
    </div>

    <!-- Hardware Gauges -->
    <div class="hardware-grid">
      <div class="kiosk-card gauge-card">
        <h3>📄 Paper Level</h3>
        <div class="progress-bar-bg">
          <div class="progress-fill" :style="{ width: stats.paper_level + '%' }"></div>
        </div>
        <p>{{ stats.paper_level }}% remaining</p>
      </div>

      <div class="kiosk-card gauge-card">
        <h3>💧 Ink Level</h3>
        <div class="progress-bar-bg">
          <div class="progress-fill ink" :style="{ width: stats.ink_level + '%' }"></div>
        </div>
        <p>{{ stats.ink_level }}% remaining</p>
      </div>

      <div class="kiosk-card gauge-card">
        <h3>🪙 Coin Box</h3>
        <p class="coin-val">{{ stats.coin_count }} Coins</p>
        <p class="sub">Capacity: 1,000 max</p>
      </div>
    </div>

    <!-- Raspberry Pi Telemetry Section -->
    <div class="telemetry-section">
      <h3 class="section-title">🍓 Raspberry Pi System Telemetry</h3>
      <div class="telemetry-grid">
        <div class="kiosk-card telemetry-card">
          <span class="t-icon">🌡️</span>
          <div class="t-info">
            <h4>CPU Temperature</h4>
            <p class="t-val" :class="{ warning: stats.cpu_temp > 65 }">{{ stats.cpu_temp }} °C</p>
          </div>
        </div>

        <div class="kiosk-card telemetry-card">
          <span class="t-icon">⚡</span>
          <div class="t-info">
            <h4>RAM Usage</h4>
            <p class="t-val">{{ stats.ram_usage }} %</p>
          </div>
        </div>

        <div class="kiosk-card telemetry-card">
          <span class="t-icon">💾</span>
          <div class="t-info">
            <h4>Storage Disk Usage</h4>
            <p class="t-val">{{ stats.storage_usage }} %</p>
          </div>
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
.dashboard-container {
  display: flex;
  flex-direction: column;
  gap: 2.5rem;
}
.header h1 {
  font-size: 2.2rem;
  margin-bottom: 0.25rem;
}
.header p {
  color: var(--text-muted);
}
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 1.5rem;
}
.metric-card {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding: 1.5rem;
}
.metric-card .icon {
  font-size: 2.5rem;
}
.metric-card .info h3 {
  font-size: 0.95rem;
  color: var(--text-muted);
}
.metric-card .info .val {
  font-size: 1.8rem;
  font-weight: 800;
  color: var(--accent);
}
.hardware-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1.5rem;
}
.gauge-card h3 {
  font-size: 1.2rem;
  margin-bottom: 1rem;
}
.progress-bar-bg {
  width: 100%;
  height: 16px;
  background: var(--bg-input);
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 0.75rem;
}
.progress-fill {
  height: 100%;
  background: var(--success);
}
.progress-fill.ink {
  background: var(--accent);
}
.coin-val {
  font-size: 2rem;
  font-weight: 800;
  color: var(--warning);
}
.sub {
  color: var(--text-muted);
  font-size: 0.9rem;
}
.section-title {
  font-size: 1.4rem;
  color: var(--accent);
  margin-bottom: 1rem;
}
.telemetry-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 1.5rem;
}
.telemetry-card {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  padding: 1.25rem 1.5rem;
}
.t-icon {
  font-size: 2.2rem;
}
.t-info h4 {
  font-size: 0.95rem;
  color: var(--text-muted);
}
.t-val {
  font-size: 1.6rem;
  font-weight: 800;
  color: var(--text-main);
}
.t-val.warning {
  color: var(--danger);
}
</style>
