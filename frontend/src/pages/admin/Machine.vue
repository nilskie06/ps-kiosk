<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1>Machine status</h1>
        <p>Hardware connections and printer selection</p>
      </div>
    </div>

    <!-- Overall Operational Status -->
    <div class="kiosk-card">
      <h3 class="card-title">System overview</h3>
      <div class="detail-list">
        <div class="detail-row">
          <span>Operational status</span>
          <span class="badge badge-online">Online</span>
        </div>
        <div class="detail-row">
          <span>Active printer</span>
          <strong>{{ activePrinterName }}</strong>
        </div>
        <div class="detail-row">
          <span>Scanner (SANE)</span>
          <strong>Connected (Mock SANE Flatbed)</strong>
        </div>
        <div class="detail-row">
          <span>Coin acceptor</span>
          <strong>Active (Serial / Pulse Interface)</strong>
        </div>
      </div>
    </div>

    <!-- Available Printer Hardware Selector Card -->
    <div class="kiosk-card">
      <div class="card-head">
        <div>
          <h3 class="card-title">Kiosk printer</h3>
          <p class="muted">Choose or add a Wi-Fi (AirPrint / IPP) or USB printer</p>
        </div>
        <div class="btns">
          <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" @click="showAddForm = !showAddForm">
            <Icon :name="showAddForm ? 'x' : 'plus'" :size="18" />
            {{ showAddForm ? 'Close form' : 'Add wireless printer' }}
          </button>
          <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" @click="loadPrinters">
            <Icon name="refresh" :size="18" /> Refresh
          </button>
        </div>
      </div>

      <!-- Add Custom Wireless Printer Form -->
      <div class="add-box" v-if="showAddForm">
        <div class="field">
          <label>Printer name / model</label>
          <input type="text" v-model="netPrinterName" placeholder="e.g. Epson EcoTank L3250" />
        </div>
        <div class="field">
          <label>IP address / hostname</label>
          <input type="text" v-model="netIpAddress" placeholder="e.g. 192.168.1.120" />
        </div>
        <div class="field">
          <label>Protocol</label>
          <select v-model="netProtocol">
            <option value="IPP (AirPrint)">IPP / AirPrint (Standard Wi-Fi Wireless)</option>
            <option value="Bluetooth (RFCOMM / SDP)">Bluetooth (RFCOMM / SDP Wireless Connection)</option>
            <option value="USB Cable (CUPS Direct)">USB Direct Cable Connection</option>
            <option value="Socket / JetDirect">Socket / HP JetDirect (Port 9100)</option>
            <option value="LPD / LPR">LPD / LPR Remote Queue</option>
          </select>
        </div>
        <button class="kiosk-btn kiosk-btn-primary" @click="addWirelessPrinter">Add printer</button>
      </div>

      <!-- Printers List -->
      <div class="printers">
        <div
          v-for="printer in printers"
          :key="printer.id"
          class="printer"
          :class="{ selected: selectedPrinterId === printer.id }"
          @click="selectedPrinterId = printer.id">
          <input type="radio" :id="printer.id" name="printer_selection" :value="printer.id" v-model="selectedPrinterId" />

          <div class="details">
            <div class="title">
              <h4>{{ printer.name }}</h4>
              <span class="type">{{ printer.type }}</span>
            </div>
            <p class="muted">{{ printer.ip_address || 'Local (USB)' }} · {{ printer.protocol || 'CUPS' }}</p>
          </div>

          <div class="status">
            <span class="type" v-if="activePrinterId === printer.id">Active</span>
            <span class="badge badge-online" v-if="printer.status === 'ready'">Connected</span>
            <span class="badge badge-error" v-else>Offline</span>
          </div>
        </div>
      </div>

      <div class="footer">
        <button class="kiosk-btn kiosk-btn-secondary" @click="testActivePrinter">
          <Icon name="printer" /> Send test page
        </button>
        <button
          class="kiosk-btn kiosk-btn-primary"
          :disabled="selectedPrinterId === activePrinterId || isSaving"
          @click="savePrinterSelection">
          {{ isSaving ? 'Saving…' : 'Set as active printer' }}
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
.card-head .card-title { margin-bottom: 0.15rem; }
.btns { display: flex; flex-wrap: wrap; gap: 0.6rem; }
.add-box {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  align-items: end;
  gap: 1rem;
  margin-bottom: 1.25rem;
  padding: 1.25rem;
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
}
.printers { display: flex; flex-direction: column; gap: 0.6rem; }
.printer {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
  padding: 1rem 1.25rem;
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: border-color var(--transition), background var(--transition);
}
.printer:hover { border-color: var(--primary-border); }
.printer.selected { border-color: var(--primary); background: var(--primary-soft); }
.details { flex: 1; min-width: 200px; }
.title { display: flex; align-items: center; flex-wrap: wrap; gap: 0.6rem; }
.title h4 { font-size: 1.02rem; }
.type {
  padding: 0.1rem 0.55rem;
  border: 1px solid var(--primary-border);
  border-radius: 99px;
  background: var(--surface);
  color: var(--primary);
  font-size: 0.75rem;
  font-weight: 700;
}
.status { display: flex; align-items: center; gap: 0.6rem; }
.footer { display: flex; justify-content: flex-end; flex-wrap: wrap; gap: 0.75rem; margin-top: 1.5rem; }
@media (max-width: 640px) {
  .btns, .btns .kiosk-btn, .footer .kiosk-btn { width: 100%; }
  .add-box { grid-template-columns: minmax(0, 1fr); padding: 1rem; }
  .printer { padding: 0.9rem; gap: 0.75rem; }
  .details { min-width: 0; flex-basis: 70%; }
}
</style>
