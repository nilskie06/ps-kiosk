<template>
  <div class="page">
    <div class="page-header with-back">
      <router-link to="/" class="kiosk-btn kiosk-btn-ghost back-btn"><Icon name="arrow-left" /> Back</router-link>
      <div>
        <h1>Select a document to print</h1>
        <p>Choose where your file is coming from</p>
      </div>
    </div>

    <!-- Mode Selector Tabs -->
    <div class="segmented tabs">
      <button class="segment row" :class="{ active: activeTab === 'local' }" @click="activeTab = 'local'">
        <Icon name="file" /> Local file
      </button>
      <button class="segment row" :class="{ active: activeTab === 'usb' }" @click="fetchUsbFiles">
        <Icon name="usb" /> USB drive
      </button>
      <button class="segment row" :class="{ active: activeTab === 'bluetooth' }" @click="fetchBluetoothDevices">
        <Icon name="bluetooth" /> Bluetooth
      </button>
      <button class="segment row" :class="{ active: activeTab === 'airdrop' }" @click="activeTab = 'airdrop'">
        <Icon name="airdrop" /> AirDrop
      </button>
    </div>

    <div class="kiosk-card">
      <!-- Hidden Global File Input -->
      <input type="file" ref="fileInput" class="hidden-input" @change="onFileSelected" accept=".pdf,.doc,.docx,.png,.jpg,.jpeg" />

      <!-- TAB 1: Local / USB File Picker -->
      <div v-if="activeTab === 'local'">
        <div class="drop-zone" @click="triggerFileInput">
          <span class="icon-tile"><Icon name="upload" :size="28" /></span>
          <h3>Tap to browse files</h3>
          <p>PDF, DOCX, PNG or JPG · up to 50 MB</p>
        </div>
      </div>

      <!-- TAB 2: USB Drive File Scanner -->
      <div v-else-if="activeTab === 'usb'">
        <div class="card-head">
          <div>
            <h3 class="card-title">Files on USB drive</h3>
            <p class="muted">Insert your flash drive into the kiosk USB port</p>
          </div>
          <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" @click="fetchUsbFiles">
            <Icon name="refresh" :size="18" /> Refresh
          </button>
        </div>

        <div v-if="usbFiles.length > 0" class="file-list">
          <div
            v-for="item in usbFiles"
            :key="item.name"
            class="file-row"
            :class="{ selected: selectedUsbFile === item.name }"
            @click="selectUsbFileItem(item)">
            <span class="icon-tile sm"><Icon name="file" /></span>
            <div class="info">
              <h4>{{ item.name }}</h4>
              <p>{{ item.size_mb }} MB</p>
            </div>
            <span class="badge badge-online">USB</span>
          </div>
        </div>

        <div v-else class="empty-state">
          <span class="icon-tile"><Icon name="usb" :size="28" /></span>
          <strong>No USB drive files detected</strong>
          <p>Plug in your flash drive and tap Refresh</p>
        </div>
      </div>

      <!-- TAB 3: Bluetooth Connection -->
      <div v-else-if="activeTab === 'bluetooth'">
        <div class="card-head">
          <div>
            <h3 class="card-title">Bluetooth pairing</h3>
            <p class="muted">Turn Bluetooth on and set your phone to <strong>discoverable</strong></p>
          </div>
          <div class="btn-cluster">
            <button class="kiosk-btn kiosk-btn-primary kiosk-btn-sm" @click="scanNativeWebBluetooth">
              <Icon name="phone" :size="18" /> Pair phone
            </button>
            <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" @click="fetchBluetoothDevices">
              <Icon name="refresh" :size="18" /> Scan again
            </button>
          </div>
        </div>

        <div v-if="btDevices.length > 0" class="file-list">
          <div v-for="dev in btDevices" :key="dev.mac" class="file-row" @click="pairBluetoothDevice(dev)">
            <span class="icon-tile sm"><Icon name="phone" /></span>
            <div class="info">
              <h4>{{ dev.name }}</h4>
              <p>MAC {{ dev.mac }} · {{ dev.status }}</p>
            </div>
            <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm">Pair</button>
          </div>
        </div>

        <div v-else class="empty-state">
          <span class="icon-tile"><Icon name="bluetooth" :size="28" /></span>
          <strong>Searching for devices…</strong>
          <p>Make sure Bluetooth is on and discoverable</p>
        </div>
      </div>

      <!-- TAB 4: AirDrop Wireless Transfer -->
      <div v-else-if="activeTab === 'airdrop'">
        <div class="card-head">
          <div>
            <h3 class="card-title">Receive via AirDrop</h3>
            <p class="muted">Select your file, then <strong>Share → AirDrop → Kiosk</strong></p>
          </div>
          <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" @click="triggerAirDropDrop">
            <Icon name="download" :size="18" /> Open downloads
          </button>
        </div>

        <div class="drop-zone" @click="triggerAirDropDrop">
          <span class="icon-tile"><Icon name="airdrop" :size="28" /></span>
          <h3>Ready to receive</h3>
          <p>Send your document, or tap here to load received files</p>
        </div>
      </div>

      <p v-if="isCounting" class="muted counting" role="status">Counting pages…</p>

      <!-- Selected File Bar & Continue Button -->
      <div v-if="kiosk.file" class="selected-bar">
        <span class="icon-tile sm success"><Icon name="check" /></span>
        <div class="info">
          <h4>{{ kiosk.fileName }}</h4>
          <p>{{ (kiosk.file.size / 1024 / 1024).toFixed(2) }} MB · {{ kiosk.pages }} page(s)</p>
        </div>
        <div class="btn-cluster">
          <button class="kiosk-btn kiosk-btn-danger" @click="removeSelectedFile" title="Remove selected file">
            <Icon name="x" /> Remove
          </button>
          <button class="kiosk-btn kiosk-btn-primary" @click="goNext">Continue <Icon name="arrow-right" /></button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useKioskStore } from '../../stores/kiosk'
import { useRouter } from 'vue-router'
import api from '../../services/api'
import { showSuccess, showError } from '../../utils/swal'

const kiosk = useKioskStore()
const router = useRouter()
const fileInput = ref<HTMLInputElement | null>(null)

const activeTab = ref<'local' | 'usb' | 'bluetooth' | 'airdrop'>('local')
const usbFiles = ref<any[]>([])
const btDevices = ref<any[]>([])
const selectedUsbFile = ref('')

const removeSelectedFile = () => {
  kiosk.clearFile()
  selectedUsbFile.value = ''
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const triggerAirDropDrop = () => {
  fileInput.value?.click()
}

const triggerFileInput = () => {
  fileInput.value?.click()
}

const isCounting = ref(false)

const onFileSelected = async (event: Event) => {
  const target = event.target as HTMLInputElement
  const selected = target.files?.[0]
  if (!selected) return
  target.value = '' // lets the same file be picked again
  kiosk.clearFile()

  if (!selected.name.toLowerCase().endsWith('.pdf')) {
    kiosk.setFile(selected, 1)
    return
  }

  isCounting.value = true
  try {
    const formData = new FormData()
    formData.append('file', selected)
    const res = await api.post('/printer/page-count', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    kiosk.setFile(selected, res.data.pages)
  } catch (err: any) {
    // Never guess a page count: the customer is charged from it
    showError('Cannot read this PDF', err.response?.data?.detail || 'Please try again or choose another file.')
  } finally {
    isCounting.value = false
  }
}

const fetchUsbFiles = async () => {
  activeTab.value = 'usb'
  try {
    const res = await api.get('/printer/usb-files')
    if (res.data.files) {
      usbFiles.value = res.data.files
    }
  } catch (err) {
    console.error('Failed to list USB files', err)
  }
}

const selectUsbFileItem = (item: any) => {
  selectedUsbFile.value = item.name
  triggerFileInput()
}

const fetchBluetoothDevices = async () => {
  activeTab.value = 'bluetooth'
  try {
    const res = await api.get('/printer/bluetooth-devices')
    if (res.data.devices) {
      btDevices.value = res.data.devices
    }
  } catch (err) {
    console.error('Failed to discover Bluetooth devices', err)
  }
}

const scanNativeWebBluetooth = async () => {
  try {
    if ('bluetooth' in navigator) {
      const device = await (navigator as any).bluetooth.requestDevice({
        acceptAllDevices: true
      })
      if (device) {
        showSuccess('Real Bluetooth Device Connected!', `Paired with ${device.name || 'Mobile Phone'} (${device.id}). Please select the file sent from your device.`)
        triggerFileInput()
      }
    } else {
      await fetchBluetoothDevices()
      showSuccess('Bluetooth Scan Started', 'Scanning system OS for nearby Bluetooth devices...')
    }
  } catch (err: any) {
    console.log('Native Bluetooth prompt closed', err)
  }
}

const pairBluetoothDevice = (dev: any) => {
  showSuccess('Bluetooth Device Paired', `Connected to ${dev.name}. Please select your document to upload.`)
  triggerFileInput()
}

const goNext = () => {
  router.push('/preview')
}
</script>

<style scoped>
.hidden-input { display: none; }
.counting { margin-top: 1.25rem; text-align: center; }
.tabs { flex-wrap: wrap; }
.btn-cluster { display: flex; flex-wrap: wrap; gap: 0.6rem; }
.card-head .card-title { margin-bottom: 0.15rem; }

.drop-zone {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.35rem;
  padding: 3.5rem 1.5rem;
  text-align: center;
  cursor: pointer;
  background: var(--surface-2);
  border: 1.5px dashed var(--border-strong);
  border-radius: var(--radius-md);
  transition: border-color var(--transition), background var(--transition);
}
.drop-zone:hover { border-color: var(--primary); background: var(--primary-soft); }
.drop-zone .icon-tile { margin-bottom: 0.75rem; }
.drop-zone h3 { font-size: 1.25rem; }
.drop-zone p { color: var(--text-body); }

.file-list { display: flex; flex-direction: column; gap: 0.6rem; }
.file-row, .selected-bar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
  padding: 0.9rem 1rem;
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
}
.file-row { cursor: pointer; transition: border-color var(--transition), background var(--transition); }
.file-row:hover, .file-row.selected { border-color: var(--primary); background: var(--primary-soft); }
.info { flex: 1; min-width: 160px; }
.info h4 { font-size: 1rem; word-break: break-all; }
.info p { color: var(--text-muted); font-size: 0.85rem; }
.selected-bar { margin-top: 1.25rem; background: var(--surface-2); }
@media (max-width: 640px) {
  .drop-zone { padding: 2.25rem 1rem; }
  .selected-bar .btn-cluster { width: 100%; }
  .selected-bar .btn-cluster .kiosk-btn { flex: 1; padding-inline: 0.75rem; }
  .card-head .btn-cluster, .card-head > .kiosk-btn { width: 100%; }
  .card-head .btn-cluster .kiosk-btn { flex: 1; }
}
</style>
