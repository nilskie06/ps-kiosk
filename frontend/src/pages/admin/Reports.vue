<template>
  <div class="reports-container">
    <div class="header">
      <div>
        <h2>📈 Revenue & Transaction Analytics Reports</h2>
        <p>Comprehensive sales summary, volume breakdowns, and CSV data export</p>
      </div>

      <div class="actions">
        <a 
          :href="`/api/reports/export/csv?range_type=${activeRange}`" 
          download 
          class="kiosk-btn kiosk-btn-primary export-btn">
          📥 Export CSV Report
        </a>
      </div>
    </div>

    <!-- Range Selector Tabs -->
    <div class="range-tabs">
      <button 
        v-for="r in ranges" 
        :key="r.id" 
        class="tab-btn" 
        :class="{ active: activeRange === r.id }"
        @click="changeRange(r.id)">
        {{ r.label }}
      </button>
    </div>

    <!-- Summary Metrics Grid -->
    <div class="metrics-grid">
      <div class="kiosk-card metric-card">
        <span class="m-icon">💰</span>
        <div class="m-info">
          <h3>Total Sales Revenue</h3>
          <p class="m-val">{{ currencySymbol }}{{ summary.total_revenue.toFixed(2) }}</p>
        </div>
      </div>

      <div class="kiosk-card metric-card">
        <span class="m-icon">📜</span>
        <div class="m-info">
          <h3>Total Transactions</h3>
          <p class="m-val">{{ summary.total_transactions }}</p>
        </div>
      </div>

      <div class="kiosk-card metric-card">
        <span class="m-icon">🖨️</span>
        <div class="m-info">
          <h3>Printed Pages</h3>
          <p class="m-val">{{ summary.print_pages }}</p>
        </div>
      </div>

      <div class="kiosk-card metric-card">
        <span class="m-icon">📠</span>
        <div class="m-info">
          <h3>Scanned Pages</h3>
          <p class="m-val">{{ summary.scan_pages }}</p>
        </div>
      </div>

      <div class="kiosk-card metric-card">
        <span class="m-icon">📊</span>
        <div class="m-info">
          <h3>Avg Transaction Value</h3>
          <p class="m-val">{{ currencySymbol }}{{ summary.avg_transaction_value.toFixed(2) }}</p>
        </div>
      </div>
    </div>

    <!-- Detailed Analytics Breakdown Card -->
    <div class="kiosk-card breakdown-card">
      <h3>Report Summary Details ({{ activeRange.toUpperCase() }})</h3>
      <div class="detail-row">
        <span>Reporting Period Start:</span>
        <strong>{{ new Date(summary.start_date).toLocaleString() }}</strong>
      </div>
      <div class="detail-row">
        <span>Report Generation Timestamp:</span>
        <strong>{{ new Date().toLocaleString() }}</strong>
      </div>
      <div class="detail-row">
        <span>Kiosk Operational Mode:</span>
        <span class="badge badge-online">● Kiosk Self-Service</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../../services/api'
import { useKioskStore } from '../../stores/kiosk'

const kiosk = useKioskStore()
const currencySymbol = ref('₱')

const activeRange = ref<'daily' | 'weekly' | 'monthly' | 'yearly'>('daily')
const ranges = [
  { id: 'daily', label: 'Daily (Last 24h)' },
  { id: 'weekly', label: 'Weekly (7 Days)' },
  { id: 'monthly', label: 'Monthly (30 Days)' },
  { id: 'yearly', label: 'Yearly (365 Days)' }
]

const summary = ref({
  total_revenue: 0.0,
  total_transactions: 0,
  print_pages: 0,
  scan_pages: 0,
  avg_transaction_value: 0.0,
  start_date: new Date().toISOString()
})

const changeRange = (rId: string) => {
  activeRange.value = rId as any
  loadReportSummary()
}

const loadReportSummary = async () => {
  try {
    const res = await api.get(`/reports/summary?range_type=${activeRange.value}`)
    summary.value = res.data
  } catch (err) {
    console.error('Failed to load report summary', err)
  }
}

onMounted(async () => {
  await kiosk.fetchPricingAndSettings()
  currencySymbol.value = kiosk.currencySymbol
  await loadReportSummary()
})
</script>

<style scoped>
.reports-container {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
}
.header h2 {
  font-size: 2rem;
}
.header p {
  color: var(--text-muted);
}
.export-btn {
  padding: 0.85rem 1.75rem;
  font-size: 1.05rem;
  text-decoration: none;
}
.range-tabs {
  display: flex;
  gap: 0.75rem;
  background: var(--bg-card);
  padding: 0.5rem;
  border-radius: var(--radius-md);
  border: 1px solid var(--border);
  width: fit-content;
}
.tab-btn {
  padding: 0.75rem 1.25rem;
  font-size: 1rem;
  font-weight: 600;
  border: none;
  background: transparent;
  color: var(--text-muted);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.2s;
}
.tab-btn.active {
  background: var(--primary);
  color: #fff;
}
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 1.5rem;
}
.metric-card {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  padding: 1.5rem;
}
.m-icon {
  font-size: 2.5rem;
}
.m-info h3 {
  font-size: 0.9rem;
  color: var(--text-muted);
}
.m-val {
  font-size: 1.7rem;
  font-weight: 800;
  color: var(--accent);
}
.breakdown-card {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}
.breakdown-card h3 {
  font-size: 1.3rem;
  color: var(--accent);
  margin-bottom: 0.5rem;
}
.detail-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 1rem;
  border-bottom: 1px solid var(--border);
  font-size: 1.1rem;
}
</style>
