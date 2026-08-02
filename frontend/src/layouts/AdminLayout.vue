<template>
  <div class="admin-shell">
    <!-- Sidebar Navigation -->
    <aside class="admin-sidebar" v-if="auth.isAuthenticated">
      <div class="sidebar-header">
        <h3>⚙️ Admin Kiosk</h3>
        <p class="role">Role: {{ auth.role }}</p>
      </div>

      <nav class="nav-menu">
        <router-link to="/admin/dashboard" class="nav-item">📊 Dashboard</router-link>
        <router-link to="/admin/machine" class="nav-item">🖥️ Machine Status</router-link>
        <router-link to="/admin/pricing" class="nav-item">🏷️ Pricing</router-link>
        <router-link to="/admin/transactions" class="nav-item">📜 Transactions</router-link>
        <router-link to="/admin/logs" class="nav-item">📋 System Logs</router-link>
        <router-link to="/admin/users" class="nav-item">👥 User Accounts</router-link>
        <router-link to="/admin/reports" class="nav-item">📈 Reports</router-link>
        <router-link to="/admin/settings" class="nav-item">🔧 System Settings</router-link>
      </nav>

      <div class="sidebar-footer">
        <button class="kiosk-btn kiosk-btn-secondary logout-btn" @click="handleLogout">
          🚪 Logout
        </button>
        <router-link to="/" class="kiosk-mode-btn">📱 Return to Kiosk UI</router-link>
      </div>
    </aside>

    <!-- Main Admin Content Area -->
    <main class="admin-content" :class="{ 'full-width': !auth.isAuthenticated }">
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'

const auth = useAuthStore()
const router = useRouter()

const handleLogout = () => {
  auth.logout()
  router.push('/admin/login')
}
</script>

<style scoped>
.admin-shell {
  display: flex;
  min-height: 100vh;
}
.admin-sidebar {
  width: 280px;
  background-color: var(--bg-card);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  padding: 1.5rem;
}
.sidebar-header h3 {
  font-size: 1.3rem;
  color: var(--accent);
}
.sidebar-header .role {
  font-size: 0.85rem;
  color: var(--text-muted);
  margin-top: 0.25rem;
}
.nav-menu {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-top: 2rem;
  flex: 1;
}
.nav-item {
  padding: 0.85rem 1.25rem;
  color: var(--text-main);
  text-decoration: none;
  border-radius: var(--radius-md);
  font-weight: 500;
  transition: background 0.2s;
}
.nav-item.router-link-active, .nav-item:hover {
  background-color: var(--primary);
  color: #fff;
}
.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-top: auto;
}
.logout-btn {
  padding: 0.75rem;
  font-size: 1rem;
  width: 100%;
}
.kiosk-mode-btn {
  text-align: center;
  color: var(--text-muted);
  font-size: 0.85rem;
  text-decoration: underline;
}
.admin-content {
  flex: 1;
  padding: 2.5rem;
  background-color: var(--bg-dark);
}
.admin-content.full-width {
  width: 100%;
}
</style>
