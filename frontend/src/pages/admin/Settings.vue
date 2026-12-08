<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Settings</h1>
        <p>System configuration values</p>
      </div>
    </div>

    <div class="kiosk-card">
      <div class="setting" v-for="item in settings" :key="item.key">
        <div>
          <h4>{{ item.key }}</h4>
          <p class="muted">{{ item.description }}</p>
        </div>
        <div class="control">
          <input type="text" v-model="item.value" />
          <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" @click="saveSetting(item)">Save</button>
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
.setting {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
  padding: 1rem 0;
  border-bottom: 1px solid var(--border);
}
.setting:first-child { padding-top: 0; }
.setting:last-child { padding-bottom: 0; border-bottom: none; }
.control { display: flex; align-items: center; gap: 0.75rem; }
.control input { width: 260px; max-width: 100%; min-height: 44px; }
@media (max-width: 640px) {
  .setting > div { width: 100%; }
  .control input { flex: 1; width: auto; min-width: 0; }
  .setting h4 { overflow-wrap: anywhere; }
}
</style>
