<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Pricing</h1>
        <p>Set the price per page for each service</p>
      </div>
    </div>

    <!-- Global Currency Control Card -->
    <div class="kiosk-card currency">
      <div>
        <h3 class="card-title">System currency</h3>
        <p class="muted">Applied to all prices shown on the kiosk</p>
      </div>
      <div class="controls">
        <select v-model="selectedCurrency" @change="onPresetChange">
          <option value="PHP|₱">₱ PHP (Philippine Peso)</option>
          <option value="USD|$">$ USD (US Dollar)</option>
          <option value="EUR|€">€ EUR (Euro)</option>
          <option value="JPY|¥">¥ JPY (Japanese Yen)</option>
          <option value="GBP|£">£ GBP (British Pound)</option>
        </select>
        <button class="kiosk-btn kiosk-btn-primary" @click="applyGlobalCurrency">Apply to all</button>
      </div>
    </div>

    <!-- Pricing Rates Table -->
    <div class="kiosk-card table-card">
      <table class="data-table">
        <thead>
          <tr>
            <th>Service</th>
            <th>Paper size</th>
            <th>Price per page</th>
            <th>Currency</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in prices" :key="item.id">
            <td data-label="Service" class="wide">
              <strong>{{ formatServiceType(item.service_type) }}</strong>
              <div class="muted raw">{{ item.service_type }}</div>
            </td>
            <td data-label="Paper size">{{ item.paper_size }}</td>
            <td data-label="Price per page">
              <div class="price">
                <span>{{ getSymbol(item.currency) }}</span>
                <input type="number" step="0.25" v-model.number="item.price_per_page" />
              </div>
            </td>
            <td data-label="Currency"><input type="text" v-model="item.currency" class="code" /></td>
            <td data-label="" class="wide">
              <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" @click="savePrice(item)">Save</button>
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
  if (st === 'print_bw') return 'Print B&W (Single Sided)'
  if (st === 'print_bw_duplex') return 'Print B&W (Back-to-Back Duplex)'
  if (st === 'print_color') return 'Print Color (Single Sided)'
  if (st === 'print_color_duplex') return 'Print Color (Back-to-Back Duplex)'
  if (st === 'scan') return 'Standard Document Scan'
  if (st === 'scan_id_duplex') return 'ID Card 2-in-1 Back-to-Back Scan'
  if (st === 'photocopy_bw') return 'Photocopy B&W (Single Sided)'
  if (st === 'photocopy_bw_duplex') return 'Photocopy B&W (Back-to-Back Duplex)'
  if (st === 'photocopy_color') return 'Photocopy Color (Single Sided)'
  if (st === 'photocopy_color_duplex') return 'Photocopy Color (Back-to-Back Duplex)'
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
.currency { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1rem; }
.currency .card-title { margin-bottom: 0.15rem; }
.controls { display: flex; flex-wrap: wrap; gap: 0.75rem; }
.controls select { width: 250px; }
.raw { font-size: 0.8rem; }
.price { display: flex; align-items: center; gap: 0.5rem; font-weight: 700; }
.price input { width: 110px; min-height: 44px; }
.code { width: 90px; min-height: 44px; text-transform: uppercase; }
@media (max-width: 1200px) {
  .price input { width: 90px; }
  .code { width: 76px; }
}
@media (max-width: 700px) {
  .data-table td .kiosk-btn { width: 100%; margin-top: 0.35rem; }
}
@media (max-width: 640px) {
  .controls, .controls select, .controls .kiosk-btn { width: 100%; }
}
</style>
