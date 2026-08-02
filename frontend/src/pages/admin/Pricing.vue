<template>
  <div class="pricing-container">
    <h2>🏷️ Service Pricing Configuration</h2>

    <!-- Global Currency Control Card -->
    <div class="kiosk-card currency-card">
      <div class="currency-header">
        <div>
          <h3>System Currency Setting</h3>
          <p class="sub">Select or type the currency code and symbol for kiosk pricing display</p>
        </div>
        <div class="currency-controls">
          <select v-model="selectedCurrency" @change="onPresetChange">
            <option value="PHP|₱">₱ PHP (Philippine Peso)</option>
            <option value="USD|$">$ USD (US Dollar)</option>
            <option value="EUR|€">€ EUR (Euro)</option>
            <option value="JPY|¥">¥ JPY (Japanese Yen)</option>
            <option value="GBP|£">£ GBP (British Pound)</option>
          </select>
          <button class="kiosk-btn kiosk-btn-primary apply-btn" @click="applyGlobalCurrency">
            Apply Currency to All →
          </button>
        </div>
      </div>
    </div>

    <!-- Pricing Rates Table -->
    <div class="kiosk-card">
      <table class="data-table">
        <thead>
          <tr>
            <th>Service Type</th>
            <th>Paper Size</th>
            <th>Price Per Page</th>
            <th>Currency Code</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in prices" :key="item.id">
            <td>
              <strong>{{ formatServiceType(item.service_type) }}</strong>
              <span class="raw-type">({{ item.service_type }})</span>
            </td>
            <td>{{ item.paper_size }}</td>
            <td>
              <div class="price-input-wrapper">
                <span class="currency-symbol">{{ getSymbol(item.currency) }}</span>
                <input type="number" step="0.25" v-model.number="item.price_per_page" style="width: 120px" />
              </div>
            </td>
            <td>
              <input type="text" v-model="item.currency" style="width: 100px; text-transform: uppercase;" />
            </td>
            <td>
              <button class="kiosk-btn kiosk-btn-primary save-btn" @click="savePrice(item)">
                💾 Save
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../../services/api'

const prices = ref<any[]>([])
const selectedCurrency = ref('PHP|₱')

const formatServiceType = (st: string) => {
  if (st === 'print_bw') return '🖨️ Print B&W (Single Sided)'
  if (st === 'print_bw_duplex') return '📄 Print B&W (Back-to-Back Duplex)'
  if (st === 'print_color') return '🎨 Print Color (Single Sided)'
  if (st === 'print_color_duplex') return '🌈 Print Color (Back-to-Back Duplex)'
  if (st === 'scan') return '📠 Standard Document Scan'
  if (st === 'scan_id_duplex') return '🪪 ID Card 2-in-1 Back-to-Back Scan'
  if (st === 'photocopy_bw') return '📋 Photocopy B&W (Single Sided)'
  if (st === 'photocopy_bw_duplex') return '📑 Photocopy B&W (Back-to-Back Duplex)'
  if (st === 'photocopy_color') return '🎨 Photocopy Color (Single Sided)'
  if (st === 'photocopy_color_duplex') return '🌈 Photocopy Color (Back-to-Back Duplex)'
  return st
}

const getSymbol = (curr: string) => {
  if (curr === 'PHP') return '₱'
  if (curr === 'USD') return '$'
  if (curr === 'EUR') return '€'
  if (curr === 'JPY') return '¥'
  if (curr === 'GBP') return '£'
  return curr
}

const loadPrices = async () => {
  try {
    const res = await api.get('/pricing')
    prices.value = res.data
  } catch (err) {
    console.error('Failed to load prices', err)
  }
}

const onPresetChange = () => {
  const [code, symbol] = selectedCurrency.value.split('|')
  prices.value.forEach(item => {
    item.currency = code
  })
}

import { showSuccess, showError } from '../../utils/swal'

const applyGlobalCurrency = async () => {
  const [code, symbol] = selectedCurrency.value.split('|')
  try {
    await api.post('/pricing/global-currency', {
      currency: code,
      symbol: symbol
    })
    await loadPrices()
    showSuccess('Currency Updated', `System currency updated to ${code} (${symbol})`)
  } catch (err) {
    console.error('Failed to update global currency', err)
    showError('Update Failed', 'Failed to update global currency settings')
  }
}

const savePrice = async (item: any) => {
  try {
    if (item.id) {
      await api.put(`/pricing/${item.id}`, item)
    } else {
      await api.post('/pricing', item)
    }
    await loadPrices()
    showSuccess('Price Saved', 'Price entry saved successfully!')
  } catch (err) {
    console.error('Failed to save price', err)
    showError('Save Failed', 'Failed to save price entry')
  }
}

onMounted(loadPrices)
</script>

<style scoped>
.pricing-container {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}
.currency-card {
  padding: 1.5rem 2rem;
}
.currency-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1.5rem;
  flex-wrap: wrap;
}
.currency-header h3 {
  font-size: 1.3rem;
  color: var(--accent);
}
.sub {
  color: var(--text-muted);
  font-size: 0.95rem;
}
.currency-controls {
  display: flex;
  gap: 1rem;
  align-items: center;
}
.currency-controls select {
  width: 220px;
}
.apply-btn {
  padding: 0.75rem 1.25rem;
  font-size: 1rem;
}
.data-table {
  width: 100%;
  border-collapse: collapse;
}
.data-table th, .data-table td {
  padding: 1.2rem;
  text-align: left;
  border-bottom: 1px solid var(--border);
}
.price-input-wrapper {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
.currency-symbol {
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--accent);
}
.save-btn {
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
}
</style>
