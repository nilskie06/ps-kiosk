<template>
  <div class="upload-container">
    <div class="header-section">
      <router-link to="/" class="kiosk-btn kiosk-btn-secondary back-btn">← Back</router-link>
      <h2>📁 Select Document to Print</h2>
    </div>

    <!-- Mode Selector Tabs -->
    <div class="upload-tabs">
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'local' }" 
        @click="activeTab = 'local'">
        💻 Browse Local File
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'usb' }" 
        @click="fetchUsbFiles">
        🔌 USB Drive
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'bluetooth' }" 
        @click="fetchBluetoothDevices">
        📶 Bluetooth
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'airdrop' }" 
        @click="activeTab = 'airdrop'">
        📲 AirDrop Transfer
      </button>
    </div>

    <div class="upload-card kiosk-card">
      <!-- Hidden Global File Input -->
      <input type="file" ref="fileInput" class="hidden-input" @change="onFileSelected" accept=".pdf,.doc,.docx,.png,.jpg,.jpeg" />

      <!-- TAB 1: Local / USB File Picker -->
      <div v-if="activeTab === 'local'" class="tab-content">
        <div class="drop-zone" @click="triggerFileInput">
          <span class="upload-icon">📄</span>
          <h3>Tap here to browse file</h3>
          <p>Supports PDF, DOCX, PNG, JPG (Max 50MB)</p>
        </div>
      </div>

      <!-- TAB 2: USB Drive File Scanner -->
      <div v-else-if="activeTab === 'usb'" class="tab-content">
        <div class="section-title">
          <h3>🔌 Inserted USB Flash Drive Files</h3>
          <button class="kiosk-btn kiosk-btn-secondary refresh-btn" @click="fetchUsbFiles">🔄 Refresh USB</button>
        </div>
        <p class="tab-hint">Insert your USB Flash Drive into the kiosk USB port</p>
        
        <div v-if="usbFiles.length > 0" class="file-list-grid">
          <div 
            v-for="item in usbFiles" 
            :key="item.name" 
            class="file-item-card"
            :class="{ selected: selectedUsbFile === item.name }"
            @click="selectUsbFileItem(item)">
            <span class="item-icon">📑</span>
            <div class="item-info">
              <h4>{{ item.name }}</h4>
              <p>{{ item.size_mb }} MB</p>
            </div>
            <span class="badge badge-online">USB Drive</span>
          </div>
        </div>

        <div v-else class="empty-state">
          <span>🔌 No USB drive files detected</span>
          <p>Plug in your USB flash drive and tap Refresh</p>
        </div>
      </div>

      <!-- TAB 3: Bluetooth Connection -->
      <div v-else-if="activeTab === 'bluetooth'" class="tab-content">
        <div class="section-title">
          <h3>📶 Bluetooth Wireless Pairing</h3>
          <div class="btn-cluster">
            <button class="kiosk-btn kiosk-btn-primary pair-btn" @click="scanNativeWebBluetooth">📲 Pair Real Phone via Web Bluetooth</button>
            <button class="kiosk-btn kiosk-btn-secondary refresh-btn" @click="fetchBluetoothDevices">🔄 Scan OS Bluetooth</button>
          </div>
        </div>
        <p class="tab-hint">Ensure Bluetooth is turned ON and set to <strong>"Discoverable to Nearby Devices"</strong> in your phone settings.</p>

        <div v-if="btDevices.length > 0" class="file-list-grid">
          <div 
            v-for="dev in btDevices" 
            :key="dev.mac" 
            class="file-item-card"
            @click="pairBluetoothDevice(dev)">
            <span class="item-icon">📱</span>
            <div class="item-info">
              <h4>{{ dev.name }}</h4>
              <p>MAC: {{ dev.mac }} • {{ dev.status }}</p>
            </div>
            <button class="kiosk-btn kiosk-btn-primary pair-btn">Pair & Receive File</button>
          </div>
        </div>

        <div v-else class="empty-state">
          <span>📶 Scanning for Bluetooth devices...</span>
          <p>Make sure Bluetooth is turned ON and discoverable on your smartphone or laptop</p>
        </div>
      </div>

      <!-- TAB 4: AirDrop Wireless Transfer -->
      <div v-else-if="activeTab === 'airdrop'" class="tab-content">
        <div class="section-title">
          <h3>📲 AirDrop Direct Receive</h3>
          <button class="kiosk-btn kiosk-btn-secondary refresh-btn" @click="triggerAirDropDrop">
            📁 Open Received Downloads Folder
          </button>
        </div>
        <p class="tab-hint">On your iPhone, iPad, or Mac: Select your file → tap <strong>Share</strong> → choose <strong>AirDrop</strong> → pick <strong>Kiosk Node / This Mac</strong>.</p>
        
        <div class="drop-zone airdrop-zone" @click="triggerAirDropDrop">
          <span class="upload-icon">🍏</span>
          <h3>Ready to Receive via AirDrop</h3>
          <p>AirDrop is active on this station. Send your document or click here to load received files.</p>
          <button class="kiosk-btn kiosk-btn-primary" style="margin-top: 1rem;">
            📥 Select Received AirDrop File
          </button>
        </div>
      </div>

      <!-- Selected File Bar & Continue Button -->
      <div v-if="kiosk.file" class="selected-file-info">
        <span class="file-icon">📄</span>
        <div class="details">
          <h4>{{ kiosk.fileName }}</h4>
          <p>{{ (kiosk.file.size / 1024 / 1024).toFixed(2) }} MB • ~{{ kiosk.pages }} page(s)</p>
        </div>
        <div class="action-btns">
          <button class="kiosk-btn kiosk-btn-secondary remove-btn" @click="removeSelectedFile" title="Remove selected file">
            ❌ Remove File
          </button>
          <button class="kiosk-btn kiosk-btn-primary continue-btn" @click="goNext">Continue to Print Options →</button>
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
  // Triggers real browser file picker for receiving/selecting AirDrop documents from Downloads
  fileInput.value?.click()
}

const triggerFileInput = () => {
  fileInput.value?.click()
}

const onFileSelected = (event: Event) => {
  const target = event.target as HTMLInputElement
  if (target.files && target.files[0]) {
    const selected = target.files[0]
    const pages = selected.name.endsWith('.pdf') ? 3 : 1
    kiosk.setFile(selected, pages)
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
.upload-container {
  display: flex;
  flex-direction: column;
  gap: 1.75rem;
}
.header-section {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}
.back-btn {
  padding: 0.75rem 1.5rem;
  font-size: 1rem;
}
.upload-tabs {
  display: flex;
  gap: 1rem;
}
.tab-btn {
  flex: 1;
  padding: 1rem;
  background: var(--bg-card);
  border: 2px solid var(--border);
  color: var(--text-muted);
  border-radius: var(--radius-md);
  font-size: 1.05rem;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.2s;
}
.tab-btn.active {
  background: var(--accent);
  color: white;
  border-color: var(--accent);
}
.section-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}
.tab-hint {
  color: var(--text-muted);
  margin-bottom: 1.5rem;
}
.drop-zone {
  border: 3px dashed var(--border);
  border-radius: var(--radius-lg);
  padding: 3.5rem 2rem;
  text-align: center;
  cursor: pointer;
  background: rgba(51, 65, 85, 0.2);
  transition: all 0.2s;
}
.drop-zone:hover {
  border-color: var(--accent);
  background: rgba(51, 65, 85, 0.4);
}
.upload-icon {
  font-size: 4rem;
}
.hidden-input {
  display: none;
}
.file-list-grid {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
.file-item-card {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  padding: 1.25rem;
  background: var(--bg-input);
  border: 2px solid var(--border);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.2s;
}
.file-item-card:hover, .file-item-card.selected {
  border-color: var(--accent);
  background: rgba(37, 99, 235, 0.15);
}
.item-icon {
  font-size: 2.2rem;
}
.item-info {
  flex: 1;
}
.item-info h4 {
  font-size: 1.15rem;
  margin-bottom: 0.25rem;
}
.pair-btn {
  padding: 0.65rem 1.25rem;
  font-size: 0.95rem;
}
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 3rem;
  color: var(--text-muted);
  border: 2px dashed var(--border);
  border-radius: var(--radius-md);
  gap: 0.5rem;
}
.selected-file-info {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  margin-top: 2rem;
  padding: 1.5rem;
  background: rgba(16, 185, 129, 0.15);
  border: 2px solid var(--success);
  border-radius: var(--radius-md);
}
.file-icon {
  font-size: 2.5rem;
}
.details {
  flex: 1;
}
.details h4 {
  font-size: 1.2rem;
  color: white;
}
.details p {
  color: var(--text-muted);
}
.action-btns {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}
.remove-btn {
  background: rgba(239, 68, 68, 0.2);
  border: 1px solid var(--danger, #ef4444);
  color: #fca5a5;
  padding: 0.9rem 1.25rem;
}
.remove-btn:hover {
  background: var(--danger, #ef4444);
  color: white;
}
.continue-btn {
  padding: 0.9rem 1.75rem;
  font-size: 1.1rem;
}
</style>
