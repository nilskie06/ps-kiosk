import { defineStore } from 'pinia'
import api from '../services/api'

export const useKioskStore = defineStore('kiosk', {
  state: () => ({
    serviceType: '' as 'print' | 'scan' | 'photocopy' | '',
    file: null as File | null,
    fileName: '',
    pages: 1,
    isColor: false,
    isDuplex: false, // Back-to-Back toggle
    copies: 1,
    calculatedCost: 0.0,
    currentBalance: 0.0,
    transactionCode: '',
    paperSize: 'A4',
    jobStatus: 'idle' as 'idle' | 'processing' | 'completed' | 'error',
    // Dynamic Pricing & Currency populated directly from database table
    currencySymbol: '₱',
    currencyCode: 'PHP',
    rates: {} as Record<string, number>
  }),
  getters: {
    bwRate: (state) => state.rates.print_bw ?? 0,
    bwDuplexRate: (state) => state.rates.print_bw_duplex ?? 0,
    colorRate: (state) => state.rates.print_color ?? 0,
    colorDuplexRate: (state) => state.rates.print_color_duplex ?? 0,
    scanRate: (state) => state.rates.scan ?? 0,
    scanIdDuplexRate: (state) => state.rates.scan_id_duplex ?? 0,
    photocopyBwRate: (state) => state.rates.photocopy_bw ?? 0,
    photocopyBwDuplexRate: (state) => state.rates.photocopy_bw_duplex ?? 0,
    photocopyColorRate: (state) => state.rates.photocopy_color ?? 0,
    photocopyColorDuplexRate: (state) => state.rates.photocopy_color_duplex ?? 0,
    minPrintRate: (state) => {
      const printRates = [state.rates.print_bw, state.rates.print_bw_duplex].filter(v => typeof v === 'number' && v > 0)
      return printRates.length > 0 ? Math.min(...printRates) : 0
    }
  },
  actions: {
    async fetchPricingAndSettings() {
      try {
        const [pricingRes, settingsRes] = await Promise.all([
          api.get('/pricing'),
          api.get('/settings')
        ])

        // Populate state rates directly from database pricing table rows
        if (pricingRes.data && Array.isArray(pricingRes.data)) {
          pricingRes.data.forEach((item: any) => {
            this.rates[item.service_type] = item.price_per_page
            if (item.currency) {
              this.currencyCode = item.currency
            }
          })
        }

        if (settingsRes.data && Array.isArray(settingsRes.data)) {
          const symSetting = settingsRes.data.find((s: any) => s.key === 'currency_symbol')
          if (symSetting && symSetting.value) {
            this.currencySymbol = symSetting.value
          }
        }
      } catch (err) {
        console.error('Failed to load dynamic pricing from database API', err)
      }
      this.calculateTotalCost()
    },
    resetWorkflow() {
      this.serviceType = ''
      this.file = null
      this.fileName = ''
      this.pages = 1
      this.isColor = false
      this.isDuplex = false
      this.copies = 1
      this.calculatedCost = 0.0
      this.jobStatus = 'idle'
      this.transactionCode = ''
    },
    async setService(type: 'print' | 'scan' | 'photocopy') {
      this.resetWorkflow()
      this.serviceType = type
      await this.fetchPricingAndSettings()
      this.calculateTotalCost()
    },
    setFile(file: File, estimatedPages: number = 1) {
      this.file = file
      this.fileName = file.name
      this.pages = estimatedPages
      this.calculateTotalCost()
    },
    // Makes a finished scan the document to be printed
    async useScannedPage(scanId: string) {
      const res = await api.get(`/scanner/page/${scanId}`, { responseType: 'blob' })
      this.setFile(new File([res.data], `${scanId}.png`, { type: 'image/png' }), 1)
    },
    clearFile() {
      this.file = null
      this.fileName = ''
      this.pages = 1
      this.calculatedCost = 0.0
    },
    calculateTotalCost() {
      if (this.serviceType === 'print') {
        const rate = this.isColor
          ? (this.isDuplex ? this.rates.print_color_duplex : this.rates.print_color)
          : (this.isDuplex ? this.rates.print_bw_duplex : this.rates.print_bw)
        const sheets = this.isDuplex ? Math.ceil(this.pages / 2) : this.pages
        this.calculatedCost = parseFloat((sheets * this.copies * (rate ?? 0)).toFixed(2))
      } else if (this.serviceType === 'photocopy') {
        const rate = this.isColor
          ? (this.isDuplex ? this.rates.photocopy_color_duplex : this.rates.photocopy_color)
          : (this.isDuplex ? this.rates.photocopy_bw_duplex : this.rates.photocopy_bw)
        const sheets = this.isDuplex ? Math.ceil(this.pages / 2) : this.pages
        this.calculatedCost = parseFloat((sheets * this.copies * (rate ?? 0)).toFixed(2))
      } else if (this.serviceType === 'scan') {
        const rate = this.rates.scan ?? 0
        this.calculatedCost = parseFloat((this.pages * rate).toFixed(2))
      }
    },
    async fetchPaymentStatus() {
      try {
        const res = await api.get('/payment/status')
        this.currentBalance = res.data.current_balance
      } catch (err) {
        console.error('Failed to fetch payment status', err)
      }
    },
    async insertMockCoin(amount: number) {
      try {
        const formData = new FormData()
        formData.append('coin_value', amount.toString())
        const res = await api.post('/payment/insert-coin', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        })
        this.currentBalance = res.data.current_balance
      } catch (err) {
        console.error('Failed to insert coin', err)
      }
    },
    async refundBalance() {
      try {
        await api.post('/payment/refund')
        this.currentBalance = 0.0
      } catch (err) {
        console.error('Failed to refund balance', err)
      }
    }
  }
})
