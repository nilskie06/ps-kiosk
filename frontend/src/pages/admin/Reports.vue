<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Reports</h1>
        <p>Sales summary, volume breakdown and CSV export</p>
      </div>
      <a :href="`/api/reports/export/csv?range_type=${activeRange}`" download class="kiosk-btn kiosk-btn-primary">
        <Icon name="download" /> Export CSV
      </a>
    </div>

    <!-- Range Selector Tabs -->
    <div class="segmented fit">
      <button
        v-for="r in ranges"
        :key="r.id"
        class="segment row"
        :class="{ active: activeRange === r.id }"
        @click="changeRange(r.id)">
        {{ r.label }}
      </button>
    </div>

    <!-- Summary Metrics Grid -->
    <div class="stat-grid">
      <div class="kiosk-card stat">
        <span class="icon-tile sm"><Icon name="wallet" /></span>
        <div>
          <p class="stat-label">Sales revenue</p>
          <p class="stat-value">{{ currencySymbol }}{{ summary.total_revenue.toFixed(2) }}</p>
        </div>
      </div>
      <div class="kiosk-card stat">
        <span class="icon-tile sm"><Icon name="receipt" /></span>
        <div>
          <p class="stat-label">Transactions</p>
          <p class="stat-value">{{ summary.total_transactions }}</p>
        </div>
      </div>
      <div class="kiosk-card stat">
        <span class="icon-tile sm"><Icon name="printer" /></span>
        <div>
          <p class="stat-label">Printed pages</p>
          <p class="stat-value">{{ summary.print_pages }}</p>
        </div>
      </div>
      <div class="kiosk-card stat">
        <span class="icon-tile sm"><Icon name="scan" /></span>
        <div>
          <p class="stat-label">Scanned pages</p>
          <p class="stat-value">{{ summary.scan_pages }}</p>
        </div>
      </div>
      <div class="kiosk-card stat">
        <span class="icon-tile sm"><Icon name="chart" /></span>
        <div>
          <p class="stat-label">Average transaction</p>
          <p class="stat-value">{{ currencySymbol }}{{ summary.avg_transaction_value.toFixed(2) }}</p>
        </div>
      </div>
    </div>

    <!-- Detailed Analytics Breakdown Card -->
    <div class="kiosk-card">
      <h3 class="card-title">Report details</h3>
      <div class="detail-list">
        <div class="detail-row">
          <span>Period start</span>
          <strong>{{ new Date(summary.start_date).toLocaleString() }}</strong>
        </div>
        <div class="detail-row">
          <span>Generated</span>
          <strong>{{ new Date().toLocaleString() }}</strong>
        </div>
        <div class="detail-row">
          <span>Operating mode</span>
          <span class="badge badge-online">Kiosk self-service</span>
        </div>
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
