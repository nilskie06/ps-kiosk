<template>
  <div class="admin-shell">
    <!-- Top bar (phones and portrait tablets) -->
    <header class="topbar" v-if="auth.isAuthenticated">
      <button class="menu-btn" aria-label="Open menu" aria-controls="admin-menu" :aria-expanded="menuOpen" @click="menuOpen = true">
        <Icon name="list" :size="24" />
      </button>
      <strong>Kiosk Admin</strong>
    </header>
    <div class="backdrop" v-if="menuOpen" @click="menuOpen = false"></div>

    <!-- Sidebar Navigation -->
    <aside id="admin-menu" class="sidebar" :class="{ open: menuOpen }" v-if="auth.isAuthenticated">
      <div class="brand">
        <span class="mark"><Icon name="printer" /></span>
        <div>
          <h3>Kiosk Admin</h3>
          <p>{{ auth.role }}</p>
        </div>
      </div>

      <nav class="nav">
        <router-link to="/admin/dashboard" class="nav-item"><Icon name="dashboard" /> Dashboard</router-link>
        <router-link to="/admin/machine" class="nav-item"><Icon name="monitor" /> Machine status</router-link>
        <router-link to="/admin/pricing" class="nav-item"><Icon name="tag" /> Pricing</router-link>
        <router-link to="/admin/transactions" class="nav-item"><Icon name="receipt" /> Transactions</router-link>
        <router-link to="/admin/logs" class="nav-item"><Icon name="list" /> System logs</router-link>
        <router-link to="/admin/users" class="nav-item"><Icon name="users" /> User accounts</router-link>
        <router-link to="/admin/reports" class="nav-item"><Icon name="chart" /> Reports</router-link>
        <router-link to="/admin/settings" class="nav-item"><Icon name="settings" /> Settings</router-link>
      </nav>

      <div class="foot">
        <router-link to="/" class="nav-item"><Icon name="arrow-left" /> Return to kiosk</router-link>
        <button class="nav-item" @click="handleLogout"><Icon name="logout" /> Log out</button>
      </div>
    </aside>

    <!-- Main Admin Content Area -->
    <main class="content">
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
import { useAuthStore } from '../stores/auth'
import { useRouter, useRoute } from 'vue-router'
import { ref, watch, onMounted, onUnmounted } from 'vue'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const menuOpen = ref(false)
watch(() => route.path, () => { menuOpen.value = false })

const closeOnEscape = (e: KeyboardEvent) => { if (e.key === 'Escape') menuOpen.value = false }
onMounted(() => window.addEventListener('keydown', closeOnEscape))
onUnmounted(() => window.removeEventListener('keydown', closeOnEscape))

const handleLogout = () => {
  auth.logout()
  router.push('/admin/login')
}
</script>

<style scoped>
.admin-shell { display: flex; min-height: 100vh; min-height: 100dvh; }
.topbar, .backdrop { display: none; }
.sidebar {
  position: sticky;
  top: 0;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  width: 256px;
  height: 100vh;
  height: 100dvh;
  flex-shrink: 0;
  padding: 1.25rem 0.9rem;
  overflow-y: auto;
  background: var(--surface);
  border-right: 1px solid var(--border);
}
.brand { display: flex; align-items: center; gap: 0.75rem; padding: 0 0.5rem; }
.brand h3 { font-size: 1.05rem; }
.brand p { font-size: 0.8rem; color: var(--text-muted); text-transform: capitalize; }
.mark {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  background: var(--primary);
  color: #fff;
}
.nav { display: flex; flex-direction: column; gap: 0.2rem; flex: 1; }
.foot { display: flex; flex-direction: column; gap: 0.2rem; padding-top: 0.75rem; border-top: 1px solid var(--border); }
.nav-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  width: 100%;
  min-height: 44px;
  padding: 0.6rem 0.75rem;
  border: none;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--text-body);
  font: 600 0.93rem var(--font-family);
  text-align: left;
  text-decoration: none;
  white-space: nowrap;
  cursor: pointer;
  transition: background var(--transition), color var(--transition);
}
.nav-item:hover { background: var(--surface-2); color: var(--text-main); }
.nav .nav-item.router-link-active { background: var(--primary-soft); color: var(--primary); }
.content { flex: 1; min-width: 0; padding: 2rem 2.25rem; }

@media (max-width: 1200px) {
  .content { padding: 1.5rem 1.25rem; }
}
@media (max-width: 1023px) {
  .admin-shell { flex-direction: column; }
  .topbar {
    position: sticky;
    top: 0;
    z-index: 20;
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.5rem 0.75rem;
    padding-top: calc(0.5rem + env(safe-area-inset-top));
    background: var(--surface);
    border-bottom: 1px solid var(--border);
  }
  .menu-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 48px;
    height: 48px;
    border: 1px solid var(--border-strong);
    border-radius: var(--radius-md);
    background: var(--surface);
    color: var(--text-main);
    cursor: pointer;
  }
  .backdrop { display: block; position: fixed; inset: 0; z-index: 30; background: rgba(16, 24, 40, 0.45); }
  .sidebar {
    position: fixed;
    top: 0;
    left: 0;
    z-index: 40;
    width: min(280px, 85vw);
    padding-top: calc(1.25rem + env(safe-area-inset-top));
    padding-bottom: calc(1.25rem + env(safe-area-inset-bottom));
    visibility: hidden;
    transform: translateX(-100%);
    transition: transform var(--transition), visibility var(--transition);
  }
  .sidebar.open { visibility: visible; transform: none; box-shadow: var(--shadow-lg); }
  .nav { flex: 1 0 auto; }
  .nav-item { min-height: 48px; }
}
</style>
