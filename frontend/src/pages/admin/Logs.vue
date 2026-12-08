<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>System logs</h1>
        <p>Audit trail of hardware, startup, transactions and diagnostics</p>
      </div>
      <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" @click="loadLogs">
        <Icon name="refresh" :size="18" /> Refresh
      </button>
    </div>

    <div class="kiosk-card table-card">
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
            <td data-label="ID">#{{ log.id }}</td>
            <td data-label="Level"><span class="badge cap" :class="getBadgeClass(log.level)">{{ log.level.toLowerCase() }}</span></td>
            <td data-label="Module"><strong>{{ log.module || 'System' }}</strong></td>
            <td data-label="Message" class="wide">{{ log.message }}</td>
            <td data-label="Time">{{ new Date(log.timestamp).toLocaleString() }}</td>
          </tr>
          <tr v-if="logs.length === 0">
            <td colspan="5" class="empty-cell">No log records found.</td>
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
