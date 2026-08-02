<template>
  <div class="logs-container">
    <div class="header">
      <h2>📋 System Event & Hardware Logs</h2>
      <p>Audit trail of hardware status, system startup, transactions, and diagnostics</p>
    </div>

    <div class="kiosk-card">
      <div class="table-header-bar">
        <button class="kiosk-btn kiosk-btn-secondary refresh-btn" @click="loadLogs">
          🔄 Refresh Logs
        </button>
      </div>

      <table class="data-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Level</th>
            <th>Module</th>
            <th>Message</th>
            <th>Timestamp</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="log in logs" :key="log.id">
            <td>#{{ log.id }}</td>
            <td>
              <span class="badge" :class="getBadgeClass(log.level)">{{ log.level }}</span>
            </td>
            <td><strong>{{ log.module || 'System' }}</strong></td>
            <td>{{ log.message }}</td>
            <td>{{ new Date(log.timestamp).toLocaleString() }}</td>
          </tr>
          <tr v-if="logs.length === 0">
            <td colspan="5" style="text-align: center; color: var(--text-muted);">No log records found.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../../services/api'

interface LogEntry {
  id: number
  level: string
  module: string
  message: string
  timestamp: string
}

const logs = ref<LogEntry[]>([])

const getBadgeClass = (level: string) => {
  if (level === 'ERROR') return 'badge-error'
  if (level === 'WARNING') return 'badge-warning'
  return 'badge-online'
}

const loadLogs = async () => {
  try {
    const res = await api.get('/logs')
    logs.value = res.data
  } catch (err) {
    console.error('Failed to load logs', err)
  }
}

onMounted(loadLogs)
</script>

<style scoped>
.logs-container {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}
.header h2 {
  font-size: 2rem;
}
.header p {
  color: var(--text-muted);
}
.table-header-bar {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 1rem;
}
.refresh-btn {
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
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
