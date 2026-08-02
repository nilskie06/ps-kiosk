<template>
  <div class="machine-container">
    <h2>🖥️ Hardware Status & Diagnostics</h2>
    
    <!-- Overall Operational Status -->
    <div class="kiosk-card status-card">
      <h3>System Overview</h3>
      <div class="status-row">
        <span>Kiosk Overall Operational Status:</span>
        <span class="badge badge-online">● Online & Operational</span>
      </div>
      <div class="status-row">
        <span>Active Printer Model:</span>
        <span class="val highlight">{{ activePrinterName }}</span>
      </div>
      <div class="status-row">
        <span>Scanner Connection (SANE):</span>
        <span class="val">Connected (Mock SANE Flatbed)</span>
      </div>
      <div class="status-row">
        <span>Coin Acceptor Interface:</span>
        <span class="val">Active (Serial / Pulse Interface)</span>
      </div>
    </div>

    <!-- Available Printer Hardware Selector Card -->
    <div class="kiosk-card printer-selector-card">
      <div class="card-header">
        <div>
          <h3>📡 Select Kiosk Printer (Wireless & Local)</h3>
          <p class="sub">Choose or add a Wireless Wi-Fi printer (AirPrint / IPP) or USB printer</p>
        </div>
        <div class="header-btns">
          <button class="kiosk-btn kiosk-btn-secondary" @click="showAddForm = !showAddForm">
            {{ showAddForm ? 'Close Add Form' : '➕ Add Wireless Printer' }}
          </button>
          <button class="kiosk-btn kiosk-btn-secondary refresh-btn" @click="loadPrinters">
            🔄 Refresh
          </button>
        </div>
      </div>

      <!-- Add Custom Wireless Printer Form -->
      <div class="add-network-box" v-if="showAddForm">
        <h4>📶 Connect New Wireless / Wi-Fi Printer</h4>
        <div class="form-grid">
          <div class="form-group">
            <label>Printer Name / Model</label>
            <input type="text" v-model="netPrinterName" placeholder="e.g. Epson EcoTank L3250" />
          </div>
          <div class="form-group">
            <label>IP Address / Hostname</label>
            <input type="text" v-model="netIpAddress" placeholder="e.g. 192.168.1.120" />
          </div>
          <div class="form-group">
            <label>Wireless Protocol</label>
            <select v-model="netProtocol">
              <option value="IPP (AirPrint)">IPP / AirPrint (Standard Wi-Fi Wireless)</option>
              <option value="Bluetooth (RFCOMM / SDP)">Bluetooth (RFCOMM / SDP Wireless Connection)</option>
              <option value="USB Cable (CUPS Direct)">USB Direct Cable Connection</option>
              <option value="Socket / JetDirect">Socket / HP JetDirect (Port 9100)</option>
              <option value="LPD / LPR">LPD / LPR Remote Queue</option>
            </select>
          </div>
          <div class="form-group btn-group">
            <button class="kiosk-btn kiosk-btn-primary add-submit-btn" @click="addWirelessPrinter">
              Add Wireless Printer →
            </button>
          </div>
        </div>
      </div>

      <!-- Printers List -->
      <div class="printer-list">
        <div 
          v-for="printer in printers" 
          :key="printer.id" 
          class="printer-item"
          :class="{ selected: selectedPrinterId === printer.id }"
          @click="selectedPrinterId = printer.id">
          
          <div class="printer-radio">
            <input 
              type="radio" 
              :id="printer.id" 
              name="printer_selection" 
              :value="printer.id" 
              v-model="selectedPrinterId" />
          </div>

          <div class="printer-details">
            <div class="title-row">
              <h4>{{ printer.name }}</h4>
              <span class="type-tag">{{ printer.type }}</span>
            </div>
            <div class="meta-row">
              <span>IP / Port: <strong>{{ printer.ip_address || 'Local (USB)' }}</strong></span>
              <span>Protocol: <strong>{{ printer.protocol || 'CUPS' }}</strong></span>
            </div>
          </div>

          <div class="printer-status">
            <span class="badge badge-online" v-if="printer.status === 'ready'">● Connected</span>
            <span class="badge badge-error" v-else>Offline</span>
            <span class="active-tag" v-if="activePrinterId === printer.id">Active Kiosk Printer</span>
          </div>
        </div>
      </div>

      <div class="action-footer">
        <button 
          class="kiosk-btn kiosk-btn-secondary test-print-btn"
          @click="testActivePrinter">
          🖨️ Send Test Print Page
        </button>
        <button 
          class="kiosk-btn kiosk-btn-primary save-printer-btn"
          :disabled="selectedPrinterId === activePrinterId || isSaving"
          @click="savePrinterSelection">
          {{ isSaving ? 'Saving Selection...' : 'Set Selected Printer as Active Kiosk Printer →' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import api from '../../services/api'

interface Printer {
  id: string
  name: string
  type: string
  ip_address?: string
  protocol?: string
  status: string
  is_default: boolean
}

const printers = ref<Printer[]>([])
const activePrinterId = ref('')
const selectedPrinterId = ref('')
const isSaving = ref(false)

const showAddForm = ref(false)
const netPrinterName = ref('')
const netIpAddress = ref('')
const netProtocol = ref('IPP (AirPrint)')

const activePrinterName = computed(() => {
  const found = printers.value.find(p => p.id === activePrinterId.value)
  return found ? found.name : 'Loading printer...'
})

const loadPrinters = async () => {
  try {
    const res = await api.get('/printer/available')
    printers.value = res.data.printers
    activePrinterId.value = res.data.active_printer_id
    selectedPrinterId.value = res.data.active_printer_id
  } catch (err) {
    console.error('Failed to fetch available printers', err)
  }
}

import { showSuccess, showError, showWarning } from '../../utils/swal'

const addWirelessPrinter = async () => {
  if (!netPrinterName.value || !netIpAddress.value) {
    showWarning('Missing Information', 'Please enter a Printer Name and IP Address')
    return
  }
  try {
    const res = await api.post('/printer/add-network', {
      name: netPrinterName.value,
      ip_address: netIpAddress.value,
      protocol: netProtocol.value,
      printer_type: 'Wireless Wi-Fi'
    })
    showSuccess('Printer Added', res.data.message || 'Wireless printer added successfully!')
    netPrinterName.value = ''
    netIpAddress.value = ''
    showAddForm.value = false
    await loadPrinters()
  } catch (err: any) {
    console.error('Failed to add wireless printer', err)
    showError('Connection Failed', err.response?.data?.detail || 'Failed to add network printer')
  }
}

const testActivePrinter = async () => {
  try {
    const res = await api.post('/printer/test')
    showSuccess('Test Print Dispatched', res.data.message || 'Test print page sent successfully!')
  } catch (err: any) {
    console.error('Failed to execute printer self-test', err)
    showError('Self-Test Failed', err.response?.data?.detail || 'Printer self-test failed')
  }
}

const savePrinterSelection = async () => {
  if (!selectedPrinterId.value) return
  isSaving.value = true
  try {
    const res = await api.post('/printer/select', {
      printer_id: selectedPrinterId.value
    })
    activePrinterId.value = selectedPrinterId.value
    showSuccess('Printer Selected', res.data.message || 'Active printer updated successfully!')
  } catch (err: any) {
    console.error('Failed to update printer selection', err)
    showError('Selection Error', err.response?.data?.detail || 'Failed to change printer hardware selection')
  } finally {
    isSaving.value = false
  }
}

onMounted(loadPrinters)
</script>

<style scoped>
.machine-container {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}
.status-card h3 {
  font-size: 1.4rem;
  color: var(--accent);
  margin-bottom: 0.5rem;
}
.status-card {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}
.status-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 1rem;
  border-bottom: 1px solid var(--border);
  font-size: 1.1rem;
}
.highlight {
  font-weight: 700;
  color: var(--accent);
}
.printer-selector-card {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
}
.header-btns {
  display: flex;
  gap: 1rem;
}
.card-header h3 {
  font-size: 1.4rem;
  color: var(--accent);
}
.sub {
  color: var(--text-muted);
  font-size: 0.95rem;
}
.refresh-btn {
  padding: 0.65rem 1.25rem;
  font-size: 0.95rem;
}
.add-network-box {
  background: rgba(30, 41, 59, 0.9);
  border: 1px solid var(--accent);
  border-radius: var(--radius-md);
  padding: 1.5rem;
  margin-bottom: 1rem;
}
.add-network-box h4 {
  font-size: 1.2rem;
  color: var(--accent);
  margin-bottom: 1rem;
}
.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 1.25rem;
  align-items: flex-end;
}
.form-group label {
  display: block;
  font-size: 0.95rem;
  color: var(--text-muted);
  margin-bottom: 0.5rem;
}
.add-submit-btn {
  padding: 1rem;
  font-size: 1rem;
  width: 100%;
}
.printer-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
.printer-item {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding: 1.25rem;
  background: var(--bg-input);
  border: 2px solid var(--border);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.2s;
}
.printer-item:hover {
  border-color: var(--accent);
}
.printer-item.selected {
  border-color: var(--primary);
  background: rgba(37, 99, 235, 0.15);
}
.printer-radio input {
  width: 22px;
  height: 22px;
  cursor: pointer;
}
.printer-details {
  flex: 1;
}
.title-row {
  display: flex;
  align-items: center;
  gap: 1rem;
}
.title-row h4 {
  font-size: 1.2rem;
  font-weight: 700;
}
.type-tag {
  background: rgba(6, 182, 212, 0.2);
  color: var(--accent);
  padding: 0.2rem 0.6rem;
  border-radius: 0.25rem;
  font-size: 0.85rem;
  font-weight: 600;
}
.meta-row {
  display: flex;
  gap: 2rem;
  color: var(--text-muted);
  font-size: 0.95rem;
  margin-top: 0.35rem;
}
.printer-status {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 0.5rem;
}
.active-tag {
  background: var(--success);
  color: #fff;
  font-size: 0.8rem;
  font-weight: 700;
  padding: 0.25rem 0.6rem;
  border-radius: 1rem;
}
.action-footer {
  margin-top: 1rem;
  display: flex;
  justify-content: flex-end;
}
.save-printer-btn {
  padding: 1rem 2rem;
  font-size: 1.1rem;
}
</style>
