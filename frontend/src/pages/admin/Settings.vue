<template>
  <div class="settings-container">
    <h2>🔧 System Settings</h2>

    <div class="kiosk-card">
      <div class="setting-item" v-for="item in settings" :key="item.key">
        <div class="info">
          <h4>{{ item.key }}</h4>
          <p>{{ item.description }}</p>
        </div>
        <div class="control">
          <input type="text" v-model="item.value" style="width: 250px;" />
          <button class="kiosk-btn kiosk-btn-primary save-btn" @click="saveSetting(item)">Save</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../../services/api'

const settings = ref<any[]>([])

const loadSettings = async () => {
  try {
    const res = await api.get('/settings')
    settings.value = res.data
  } catch (err) {
    console.error('Failed to load settings', err)
  }
}

import { showSuccess, showError } from '../../utils/swal'

const saveSetting = async (item: any) => {
  try {
    await api.put(`/settings/${item.key}`, item)
    showSuccess('Setting Saved', `Updated configuration for ${item.key}`)
  } catch (err) {
    console.error('Failed to save setting', err)
    showError('Save Failed', 'Failed to update system setting')
  }
}

onMounted(loadSettings)
</script>

<style scoped>
.settings-container {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}
.setting-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.25rem 0;
  border-bottom: 1px solid var(--border);
}
.info h4 {
  font-size: 1.1rem;
}
.info p {
  color: var(--text-muted);
  font-size: 0.9rem;
}
.control {
  display: flex;
  gap: 1rem;
  align-items: center;
}
.save-btn {
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
}
</style>
