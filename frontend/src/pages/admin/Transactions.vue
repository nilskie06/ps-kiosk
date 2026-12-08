<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Transactions</h1>
        <p>History of every job processed by the kiosk</p>
      </div>
    </div>

    <div class="kiosk-card table-card">
      <table class="data-table">
        <thead>
          <tr>
            <th>Code</th>
            <th>Service</th>
            <th>Pages</th>
            <th>Amount (₱)</th>
            <th>Payment</th>
            <th>Job</th>
            <th>Timestamp</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="tx in transactions" :key="tx.id">
            <td data-label="Code"><strong class="code">{{ tx.transaction_code }}</strong></td>
            <td data-label="Service">{{ tx.service_type }}</td>
            <td data-label="Pages">{{ tx.pages }}</td>
            <td data-label="Amount">₱{{ tx.amount.toFixed(2) }}</td>
            <td data-label="Payment"><span class="badge badge-online cap">{{ tx.payment_status }}</span></td>
            <td data-label="Job"><span class="badge badge-online cap">{{ tx.job_status }}</span></td>
            <td data-label="Time">{{ new Date(tx.created_at).toLocaleString() }}</td>
          </tr>
          <tr v-if="transactions.length === 0">
            <td colspan="7" class="empty-cell">No transactions recorded yet.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../../services/api'

const transactions = ref<any[]>([])

onMounted(async () => {
  try {
    const res = await api.get('/transactions')
    transactions.value = res.data
  } catch (err) {
    console.error('Failed to load transactions', err)
  }
})
</script>

<style scoped>
.code { white-space: nowrap; }
</style>
