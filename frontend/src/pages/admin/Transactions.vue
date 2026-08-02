<template>
  <div class="transactions-container">
    <h2>📜 Transaction Audit Logs</h2>

    <div class="kiosk-card">
      <table class="data-table">
        <thead>
          <tr>
            <th>Code</th>
            <th>Service</th>
            <th>Pages</th>
            <th>Amount (₱)</th>
            <th>Payment Status</th>
            <th>Job Status</th>
            <th>Timestamp</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="tx in transactions" :key="tx.id">
            <td><strong>{{ tx.transaction_code }}</strong></td>
            <td>{{ tx.service_type }}</td>
            <td>{{ tx.pages }}</td>
            <td>₱{{ tx.amount.toFixed(2) }}</td>
            <td><span class="badge badge-online">{{ tx.payment_status }}</span></td>
            <td><span class="badge badge-online">{{ tx.job_status }}</span></td>
            <td>{{ new Date(tx.created_at).toLocaleString() }}</td>
          </tr>
          <tr v-if="transactions.length === 0">
            <td colspan="7" style="text-align: center; color: var(--text-muted);">No transactions recorded yet.</td>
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
.transactions-container {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}
.data-table {
  width: 100%;
  border-collapse: collapse;
}
.data-table th, .data-table td {
  padding: 1rem;
  text-align: left;
  border-bottom: 1px solid var(--border);
}
</style>
