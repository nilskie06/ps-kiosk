import { createRouter, createWebHistory } from 'vue-router'
import CustomerLayout from '../layouts/CustomerLayout.vue'
import AdminLayout from '../layouts/AdminLayout.vue'

// Customer Pages
import Home from '../pages/customer/Home.vue'
import Print from '../pages/customer/Print.vue'
import Scan from '../pages/customer/Scan.vue'
import Upload from '../pages/customer/Upload.vue'
import Preview from '../pages/customer/Preview.vue'
import Payment from '../pages/customer/Payment.vue'
import Printing from '../pages/customer/Printing.vue'
import Success from '../pages/customer/Success.vue'
import DownloadQR from '../pages/customer/DownloadQR.vue'
import Photocopy from '../pages/customer/Photocopy.vue'

// Admin Pages
import AdminLogin from '../pages/admin/Login.vue'
import Dashboard from '../pages/admin/Dashboard.vue'
import Reports from '../pages/admin/Reports.vue'
import Users from '../pages/admin/Users.vue'
import Pricing from '../pages/admin/Pricing.vue'
import Transactions from '../pages/admin/Transactions.vue'
import Settings from '../pages/admin/Settings.vue'
import Machine from '../pages/admin/Machine.vue'
import Logs from '../pages/admin/Logs.vue'

const routes = [
  {
    path: '/',
    component: CustomerLayout,
    children: [
      { path: '', name: 'Home', component: Home },
      { path: 'print', name: 'Print', component: Print },
      { path: 'scan', name: 'Scan', component: Scan },
      { path: 'photocopy', name: 'Photocopy', component: Photocopy },
      { path: 'upload', name: 'Upload', component: Upload },
      { path: 'preview', name: 'Preview', component: Preview },
      { path: 'payment', name: 'Payment', component: Payment },
      { path: 'printing', name: 'Printing', component: Printing },
      { path: 'success', name: 'Success', component: Success },
      { path: 'download-qr', name: 'DownloadQR', component: DownloadQR }
    ]
  },
  {
    path: '/admin',
    component: AdminLayout,
    children: [
      { path: 'login', name: 'AdminLogin', component: AdminLogin },
      { path: 'dashboard', name: 'AdminDashboard', component: Dashboard },
      { path: 'reports', name: 'AdminReports', component: Reports },
      { path: 'users', name: 'AdminUsers', component: Users },
      { path: 'pricing', name: 'AdminPricing', component: Pricing },
      { path: 'transactions', name: 'AdminTransactions', component: Transactions },
      { path: 'settings', name: 'AdminSettings', component: Settings },
      { path: 'machine', name: 'AdminMachine', component: Machine },
      { path: 'logs', name: 'AdminLogs', component: Logs }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
